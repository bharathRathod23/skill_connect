# SkillConnect API
FROM python:3.12-slim

WORKDIR /app

# Install dependencies first (cached layer), then the package itself.
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

EXPOSE 8000

# Liveness probe hits /health (also checks DB reachability when configured).
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health', timeout=4).status == 200 else 1)"

# Configuration comes from the environment — see .env.example:
#   SKILLCONNECT_DATABASE_URL, SKILLCONNECT_JWT_SECRET, RAZORPAY_*, etc.
CMD ["uvicorn", "skillconnect.app:app", "--host", "0.0.0.0", "--port", "8000"]
