import { useState } from 'react'
import { Form, Input, Button, Typography, Alert } from 'antd'
import { MobileOutlined, ArrowRightOutlined } from '@ant-design/icons'
import { requestOtp } from '../api'

const { Title, Text } = Typography

export default function PhoneEntry({ onSent, notice = '' }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [form] = Form.useForm()

  async function onFinish({ number }) {
    setError('')
    setLoading(true)
    try {
      await requestOtp(`+91${number}`)
      onSent(`+91${number}`)
    } catch (err) {
      setError(err.detail ?? 'Could not send OTP. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-layout">
      <div className="brand-panel">
        <div className="brand-logo">Skill<span>Connect</span></div>
        <h1 className="brand-headline">India's marketplace for skilled professionals</h1>
        <p className="brand-sub">
          Connect with verified sellers and trusted buyers across 500+ skill categories.
        </p>
        <ul className="brand-features">
          <li><span className="feat-icon">🛡</span> Aadhaar-verified profiles</li>
          <li><span className="feat-icon">⚡</span> Instant OTP sign-up, no passwords</li>
          <li><span className="feat-icon">🤝</span> Buyer & seller in one account</li>
          <li><span className="feat-icon">📍</span> Hyperlocal service discovery</li>
        </ul>
      </div>

      <div className="form-panel">
        <div className="form-box">
          <Title level={3} className="form-title">Sign in</Title>
          <Text className="form-subtitle">Enter your mobile number to receive an OTP</Text>

          {notice && (
            <Alert
              message={notice}
              type="warning"
              showIcon
              style={{ borderRadius: 8, marginBottom: 16, marginTop: 8 }}
            />
          )}

          <Form form={form} layout="vertical" onFinish={onFinish} requiredMark={false}>
            <Form.Item
              name="number"
              label="Mobile number"
              rules={[
                { required: true, message: 'Please enter your mobile number' },
                { pattern: /^\d{10}$/, message: 'Enter a valid 10-digit number' },
              ]}
            >
              <Input
                prefix={<Text type="secondary" style={{ paddingRight: 4 }}>+91</Text>}
                addonBefore={<MobileOutlined />}
                placeholder="98765 43210"
                inputMode="numeric"
                maxLength={10}
                size="large"
                style={{ letterSpacing: 1 }}
              />
            </Form.Item>

            {error && (
              <Form.Item>
                <Alert message={error} type="error" showIcon style={{ borderRadius: 8 }} />
              </Form.Item>
            )}

            <Form.Item style={{ marginBottom: 0 }}>
              <Button
                type="primary"
                htmlType="submit"
                size="large"
                block
                loading={loading}
                icon={<ArrowRightOutlined />}
                iconPosition="end"
              >
                Get OTP
              </Button>
            </Form.Item>
          </Form>

          <Text type="secondary" style={{ display: 'block', textAlign: 'center', marginTop: 20, fontSize: 12 }}>
            By continuing, you agree to SkillConnect's Terms of Service and Privacy Policy.
          </Text>
        </div>
      </div>
    </div>
  )
}
