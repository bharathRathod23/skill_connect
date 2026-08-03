# SkillConnect — AWS Deployment Guide

Complete step-by-step guide to deploy SkillConnect on AWS using:
- **RDS PostgreSQL** — managed database
- **ECR** — container registry
- **ECS Fargate** — serverless containers for the FastAPI backend
- **Secrets Manager** — secure environment variables
- **S3 + CloudFront** — static frontend hosting with CDN

Estimated time: ~2 hours for first-time setup.  
Estimated cost: ~$50–80/month (RDS db.t3.micro + Fargate 0.25 vCPU).

---

## Prerequisites

Install these tools on your Mac before starting:

```bash
# AWS CLI
brew install awscli

# Docker (must be running)
brew install --cask docker

# Flyway (for DB migrations)
brew install flyway
```

Configure AWS CLI with your credentials:

```bash
aws configure
# AWS Access Key ID: <your key>
# AWS Secret Access Key: <your secret>
# Default region: ap-south-1        ← Mumbai, recommended for India
# Default output format: json
```

Set a shell variable for your AWS account ID (used throughout this guide):

```bash
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
export AWS_REGION=ap-south-1
echo "Account: $AWS_ACCOUNT_ID  Region: $AWS_REGION"
```

---

## Step 1 — VPC & Networking (one-time)

Use the default VPC that AWS creates for every account. Verify it exists:

```bash
aws ec2 describe-vpcs --filters "Name=is-default,Values=true" \
  --query "Vpcs[0].VpcId" --output text
```

Save the VPC ID and subnet IDs — you'll need them later:

```bash
export VPC_ID=$(aws ec2 describe-vpcs --filters "Name=is-default,Values=true" \
  --query "Vpcs[0].VpcId" --output text)

export SUBNET_IDS=$(aws ec2 describe-subnets \
  --filters "Name=vpc-id,Values=$VPC_ID" \
  --query "Subnets[*].SubnetId" --output text | tr '\t' ',')

echo "VPC: $VPC_ID"
echo "Subnets: $SUBNET_IDS"
```

---

## Step 2 — RDS PostgreSQL

### 2a. Create a security group for RDS

```bash
export RDS_SG=$(aws ec2 create-security-group \
  --group-name skillconnect-rds-sg \
  --description "SkillConnect RDS" \
  --vpc-id $VPC_ID \
  --query GroupId --output text)

# Allow port 5432 from within the VPC
aws ec2 authorize-security-group-ingress \
  --group-id $RDS_SG \
  --protocol tcp --port 5432 \
  --cidr 10.0.0.0/8

echo "RDS SG: $RDS_SG"
```

### 2b. Create a DB subnet group

```bash
aws rds create-db-subnet-group \
  --db-subnet-group-name skillconnect-subnet-group \
  --db-subnet-group-description "SkillConnect subnets" \
  --subnet-ids $(echo $SUBNET_IDS | tr ',' ' ')
```

### 2c. Create the RDS instance

```bash
aws rds create-db-instance \
  --db-instance-identifier skillconnect-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 16.3 \
  --master-username skillconnect \
  --master-user-password "SkillConnect2024!" \
  --db-name skillconnect \
  --allocated-storage 20 \
  --db-subnet-group-name skillconnect-subnet-group \
  --vpc-security-group-ids $RDS_SG \
  --no-publicly-accessible \
  --backup-retention-period 7 \
  --no-multi-az
```

> Takes ~5 minutes to provision. Check status:
> ```bash
> aws rds describe-db-instances \
>   --db-instance-identifier skillconnect-db \
>   --query "DBInstances[0].DBInstanceStatus"
> ```

Once status is `available`, get the endpoint:

```bash
export DB_HOST=$(aws rds describe-db-instances \
  --db-instance-identifier skillconnect-db \
  --query "DBInstances[0].Endpoint.Address" --output text)

export DATABASE_URL="postgresql://skillconnect:SkillConnect2024!@${DB_HOST}:5432/skillconnect"
echo "DB URL: $DATABASE_URL"
```

### 2d. Run Flyway migrations

```bash
cd backend

flyway \
  -url="jdbc:postgresql://${DB_HOST}:5432/skillconnect" \
  -user=skillconnect \
  -password="SkillConnect2024!" \
  -locations=filesystem:migrations \
  migrate
```

You should see `Successfully applied N migrations`.

---

## Step 3 — Secrets Manager

Store all sensitive config in Secrets Manager so nothing is hardcoded in your container.

```bash
# Database URL
aws secretsmanager create-secret \
  --name skillconnect/database-url \
  --secret-string "$DATABASE_URL"

# JWT secret (generate a strong random one)
JWT_SECRET=$(openssl rand -hex 32)
aws secretsmanager create-secret \
  --name skillconnect/jwt-secret \
  --secret-string "$JWT_SECRET"

# Admin API key
ADMIN_KEY=$(openssl rand -hex 16)
aws secretsmanager create-secret \
  --name skillconnect/admin-api-key \
  --secret-string "$ADMIN_KEY"
```

Note the ARNs — you'll reference them in the ECS task definition:

```bash
aws secretsmanager list-secrets \
  --query "SecretList[?starts_with(Name, 'skillconnect')].{Name:Name,ARN:ARN}" \
  --output table
```

---

## Step 4 — ECR (Container Registry)

### 4a. Create the repository

```bash
aws ecr create-repository \
  --repository-name skillconnect-api \
  --image-scanning-configuration scanOnPush=true

export ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/skillconnect-api"
echo "ECR URI: $ECR_URI"
```

### 4b. Build and push the backend image

```bash
cd backend

# Log in to ECR
aws ecr get-login-password --region $AWS_REGION | \
  docker login --username AWS --password-stdin \
  "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

# Build
docker build -t skillconnect-api .

# Tag and push
docker tag skillconnect-api:latest "${ECR_URI}:latest"
docker push "${ECR_URI}:latest"

echo "Image pushed: ${ECR_URI}:latest"
```

> **Note:** Every time you deploy a new version, re-run the build + push commands above, then force a new ECS deployment (Step 5f).

---

## Step 5 — ECS Fargate (Backend)

### 5a. Create an ECS cluster

```bash
aws ecs create-cluster \
  --cluster-name skillconnect \
  --capacity-providers FARGATE \
  --default-capacity-provider-strategy \
    capacityProvider=FARGATE,weight=1
```

### 5b. Create an IAM execution role

ECS needs permission to pull images from ECR and read secrets.

```bash
# Create role
aws iam create-role \
  --role-name skillconnect-ecs-execution-role \
  --assume-role-policy-document '{
    "Version":"2012-10-17",
    "Statement":[{
      "Effect":"Allow",
      "Principal":{"Service":"ecs-tasks.amazonaws.com"},
      "Action":"sts:AssumeRole"
    }]
  }'

# Attach managed policies
aws iam attach-role-policy \
  --role-name skillconnect-ecs-execution-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy

aws iam attach-role-policy \
  --role-name skillconnect-ecs-execution-role \
  --policy-arn arn:aws:iam::aws:policy/SecretsManagerReadWrite
```

### 5c. Create a CloudWatch log group

```bash
aws logs create-log-group --log-group-name /ecs/skillconnect-api
```

### 5d. Register the task definition

Save this as `task-definition.json` in your `backend/` folder (replace placeholders):

```json
{
  "family": "skillconnect-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::YOUR_ACCOUNT_ID:role/skillconnect-ecs-execution-role",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "YOUR_ACCOUNT_ID.dkr.ecr.ap-south-1.amazonaws.com/skillconnect-api:latest",
      "portMappings": [
        { "containerPort": 8000, "protocol": "tcp" }
      ],
      "environment": [
        { "name": "SKILLCONNECT_SMS_BACKEND", "value": "fake" }
      ],
      "secrets": [
        {
          "name": "SKILLCONNECT_DATABASE_URL",
          "valueFrom": "arn:aws:secretsmanager:ap-south-1:YOUR_ACCOUNT_ID:secret:skillconnect/database-url"
        },
        {
          "name": "SKILLCONNECT_JWT_SECRET",
          "valueFrom": "arn:aws:secretsmanager:ap-south-1:YOUR_ACCOUNT_ID:secret:skillconnect/jwt-secret"
        },
        {
          "name": "SKILLCONNECT_ADMIN_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:ap-south-1:YOUR_ACCOUNT_ID:secret:skillconnect/admin-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/skillconnect-api",
          "awslogs-region": "ap-south-1",
          "awslogs-stream-prefix": "api"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8000/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 15
      }
    }
  ]
}
```

Register it:

```bash
# Fill in your account ID first
sed -i '' "s/YOUR_ACCOUNT_ID/$AWS_ACCOUNT_ID/g" backend/task-definition.json

aws ecs register-task-definition \
  --cli-input-json file://backend/task-definition.json
```

### 5e. Create an Application Load Balancer

```bash
# Security group for ALB (allows public HTTP/HTTPS)
export ALB_SG=$(aws ec2 create-security-group \
  --group-name skillconnect-alb-sg \
  --description "SkillConnect ALB" \
  --vpc-id $VPC_ID \
  --query GroupId --output text)

aws ec2 authorize-security-group-ingress \
  --group-id $ALB_SG --protocol tcp --port 80 --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress \
  --group-id $ALB_SG --protocol tcp --port 443 --cidr 0.0.0.0/0

# Security group for ECS tasks (allow from ALB only)
export ECS_SG=$(aws ec2 create-security-group \
  --group-name skillconnect-ecs-sg \
  --description "SkillConnect ECS tasks" \
  --vpc-id $VPC_ID \
  --query GroupId --output text)

aws ec2 authorize-security-group-ingress \
  --group-id $ECS_SG --protocol tcp --port 8000 \
  --source-group $ALB_SG

# Allow ECS tasks to reach RDS
aws ec2 authorize-security-group-ingress \
  --group-id $RDS_SG --protocol tcp --port 5432 \
  --source-group $ECS_SG

# Create the ALB
export ALB_ARN=$(aws elbv2 create-load-balancer \
  --name skillconnect-alb \
  --subnets $(echo $SUBNET_IDS | tr ',' ' ') \
  --security-groups $ALB_SG \
  --query "LoadBalancers[0].LoadBalancerArn" --output text)

# Create target group
export TG_ARN=$(aws elbv2 create-target-group \
  --name skillconnect-api-tg \
  --protocol HTTP --port 8000 \
  --vpc-id $VPC_ID \
  --target-type ip \
  --health-check-path /health \
  --health-check-interval-seconds 30 \
  --query "TargetGroups[0].TargetGroupArn" --output text)

# Create listener (HTTP on port 80)
aws elbv2 create-listener \
  --load-balancer-arn $ALB_ARN \
  --protocol HTTP --port 80 \
  --default-actions Type=forward,TargetGroupArn=$TG_ARN

# Get the ALB DNS name
export ALB_DNS=$(aws elbv2 describe-load-balancers \
  --load-balancer-arns $ALB_ARN \
  --query "LoadBalancers[0].DNSName" --output text)

echo "ALB DNS: $ALB_DNS"
```

### 5f. Create the ECS service

```bash
aws ecs create-service \
  --cluster skillconnect \
  --service-name skillconnect-api \
  --task-definition skillconnect-api \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={
    subnets=[$(echo $SUBNET_IDS)],
    securityGroups=[$ECS_SG],
    assignPublicIp=ENABLED
  }" \
  --load-balancers "targetGroupArn=$TG_ARN,containerName=api,containerPort=8000" \
  --health-check-grace-period-seconds 30
```

Verify the service is running:

```bash
aws ecs describe-services \
  --cluster skillconnect \
  --services skillconnect-api \
  --query "services[0].{Status:status,Running:runningCount,Desired:desiredCount}"
```

Test the API:

```bash
curl http://$ALB_DNS/health
# Expected: {"status":"ok"}
```

---

## Step 6 — S3 + CloudFront (Frontend)

### 6a. Create an S3 bucket

```bash
export BUCKET_NAME="skillconnect-web-${AWS_ACCOUNT_ID}"

aws s3api create-bucket \
  --bucket $BUCKET_NAME \
  --region $AWS_REGION \
  --create-bucket-configuration LocationConstraint=$AWS_REGION

# Block all public access (CloudFront will handle it)
aws s3api put-public-access-block \
  --bucket $BUCKET_NAME \
  --public-access-block-configuration \
    "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
```

### 6b. Create a CloudFront distribution

```bash
# Get the S3 regional domain
export S3_DOMAIN="${BUCKET_NAME}.s3.${AWS_REGION}.amazonaws.com"

# Create Origin Access Control
export OAC_ID=$(aws cloudfront create-origin-access-control \
  --origin-access-control-config '{
    "Name": "skillconnect-oac",
    "Description": "OAC for SkillConnect",
    "SigningProtocol": "sigv4",
    "SigningBehavior": "always",
    "OriginAccessControlOriginType": "s3"
  }' \
  --query "OriginAccessControl.Id" --output text)

# Create the distribution
export CF_ID=$(aws cloudfront create-distribution \
  --distribution-config "{
    \"CallerReference\": \"skillconnect-$(date +%s)\",
    \"DefaultRootObject\": \"index.html\",
    \"Origins\": {
      \"Quantity\": 1,
      \"Items\": [{
        \"Id\": \"s3-skillconnect\",
        \"DomainName\": \"${S3_DOMAIN}\",
        \"OriginAccessControlId\": \"${OAC_ID}\",
        \"S3OriginConfig\": {\"OriginAccessIdentity\": \"\"}
      }]
    },
    \"DefaultCacheBehavior\": {
      \"TargetOriginId\": \"s3-skillconnect\",
      \"ViewerProtocolPolicy\": \"redirect-to-https\",
      \"CachePolicyId\": \"658327ea-f89d-4fab-a63d-7e88639e58f6\",
      \"Compress\": true,
      \"AllowedMethods\": {
        \"Quantity\": 2,
        \"Items\": [\"GET\", \"HEAD\"]
      }
    },
    \"CustomErrorResponses\": {
      \"Quantity\": 1,
      \"Items\": [{
        \"ErrorCode\": 403,
        \"ResponsePagePath\": \"/index.html\",
        \"ResponseCode\": \"200\",
        \"ErrorCachingMinTTL\": 0
      }]
    },
    \"Comment\": \"SkillConnect Web\",
    \"Enabled\": true,
    \"PriceClass\": \"PriceClass_100\"
  }" \
  --query "Distribution.Id" --output text)

export CF_DOMAIN=$(aws cloudfront get-distribution \
  --id $CF_ID \
  --query "Distribution.DomainName" --output text)

echo "CloudFront domain: $CF_DOMAIN"
```

### 6c. Allow CloudFront to read from S3

```bash
aws s3api put-bucket-policy \
  --bucket $BUCKET_NAME \
  --policy "{
    \"Version\": \"2012-10-17\",
    \"Statement\": [{
      \"Effect\": \"Allow\",
      \"Principal\": {
        \"Service\": \"cloudfront.amazonaws.com\"
      },
      \"Action\": \"s3:GetObject\",
      \"Resource\": \"arn:aws:s3:::${BUCKET_NAME}/*\",
      \"Condition\": {
        \"StringEquals\": {
          \"AWS:SourceArn\": \"arn:aws:cloudfront::${AWS_ACCOUNT_ID}:distribution/${CF_ID}\"
        }
      }
    }]
  }"
```

### 6d. Build and deploy the frontend

The frontend needs to know the backend URL. Since ALB is on HTTP for now, set:

```bash
cd frontend

# Build with the ALB URL as the API base
VITE_API_BASE="http://${ALB_DNS}/api/v1" npm run build

# Sync to S3
aws s3 sync dist/ "s3://${BUCKET_NAME}" --delete \
  --cache-control "public,max-age=31536000,immutable" \
  --exclude "index.html"

# index.html — no cache (so new deployments take effect immediately)
aws s3 cp dist/index.html "s3://${BUCKET_NAME}/index.html" \
  --cache-control "no-cache,no-store,must-revalidate"

echo "Frontend live at: https://${CF_DOMAIN}"
```

> **Note:** Update `frontend/vite.config.js` so the proxy is only active in dev. In production the frontend calls the ALB directly.

---

## Step 7 — Verify Everything

```bash
# 1. Backend health check
curl http://$ALB_DNS/health

# 2. API docs
open "http://$ALB_DNS/docs"

# 3. Frontend
open "https://$CF_DOMAIN"
```

If the frontend can't reach the backend, ensure the ALB URL is correct in the build and that CORS is configured:

```bash
# Add the CloudFront domain to allowed origins
aws secretsmanager create-secret \
  --name skillconnect/cors-origins \
  --secret-string "https://${CF_DOMAIN}"
```

Then update your task definition to add:
```json
{ "name": "SKILLCONNECT_CORS_ORIGINS", "value": "https://YOUR_CF_DOMAIN.cloudfront.net" }
```

---

## Step 8 — Deploy Updates

Every time you push new backend code:

```bash
# Rebuild and push image
cd backend
docker build -t skillconnect-api .
docker tag skillconnect-api:latest "${ECR_URI}:latest"
docker push "${ECR_URI}:latest"

# Force ECS to pull the new image
aws ecs update-service \
  --cluster skillconnect \
  --service skillconnect-api \
  --force-new-deployment
```

Every time you push new frontend code:

```bash
cd frontend
npm run build
aws s3 sync dist/ "s3://${BUCKET_NAME}" --delete
aws cloudfront create-invalidation --distribution-id $CF_ID --paths "/*"
```

---

## Optional: Add HTTPS + Custom Domain

1. Register a domain in **Route 53** (or point your existing domain to Route 53)
2. Request a certificate in **ACM** (ap-south-1 for ALB, us-east-1 for CloudFront)
3. Add an HTTPS listener on the ALB (port 443) using the ACM cert
4. Add an alternate domain name to the CloudFront distribution
5. Create Route 53 A records pointing to both the ALB and CloudFront

---

## Cost Estimate (ap-south-1, light usage)

| Service | Config | ~Monthly Cost |
|---|---|---|
| RDS PostgreSQL | db.t3.micro, 20 GB | ~$15 |
| ECS Fargate | 0.25 vCPU, 512 MB, 1 task | ~$10 |
| ALB | 1 LCU baseline | ~$18 |
| S3 | < 1 GB | < $1 |
| CloudFront | < 1 TB transfer | ~$8 |
| **Total** | | **~$52/month** |

> Stop the Fargate service and pause the RDS instance when not in use to save costs during development.

---

## Troubleshooting

**ECS task keeps stopping**
```bash
aws ecs describe-tasks \
  --cluster skillconnect \
  --tasks $(aws ecs list-tasks --cluster skillconnect --query "taskArns[0]" --output text) \
  --query "tasks[0].{Status:lastStatus,StopReason:stoppedReason}"
```

**View backend logs**
```bash
aws logs tail /ecs/skillconnect-api --follow
```

**Can't connect to RDS**
- Check that the ECS security group is in the RDS security group's inbound rules on port 5432
- Verify `SKILLCONNECT_DATABASE_URL` secret has the correct host

**Frontend shows blank page**
- Check CloudFront has the `403 → /index.html` custom error response (for React Router)
- Verify the S3 bucket policy allows CloudFront OAC access
