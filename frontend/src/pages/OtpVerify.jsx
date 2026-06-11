import { useState, useRef, useEffect } from 'react'
import { Button, Typography, Alert } from 'antd'
import { ArrowLeftOutlined, CheckCircleFilled, LockOutlined } from '@ant-design/icons'
import { verifyOtp } from '../api'

const { Title, Text } = Typography

export default function OtpVerify({ phone, onVerified, onBack }) {
  const [digits, setDigits] = useState(['', '', '', '', '', ''])
  const [role, setRole] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [countdown, setCountdown] = useState(30)
  const refs = useRef([])

  useEffect(() => {
    if (countdown === 0) return
    const t = setTimeout(() => setCountdown(c => c - 1), 1000)
    return () => clearTimeout(t)
  }, [countdown])

  function handleDigit(i, val) {
    const clean = val.replace(/\D/g, '').slice(-1)
    const next = [...digits]
    next[i] = clean
    setDigits(next)
    if (clean && i < 5) refs.current[i + 1]?.focus()
  }

  function handleKeyDown(i, e) {
    if (e.key === 'Backspace') {
      if (digits[i]) {
        const next = [...digits]; next[i] = ''; setDigits(next)
      } else if (i > 0) {
        refs.current[i - 1]?.focus()
      }
    }
  }

  function handlePaste(e) {
    e.preventDefault()
    const v = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6)
    if (v.length === 6) {
      setDigits(v.split(''))
      refs.current[5]?.focus()
    }
  }

  async function handleSubmit() {
    setError('')
    const otp = digits.join('')
    if (otp.length < 6) { setError('Please enter the complete 6-digit OTP.'); return }
    if (!role) { setError('Please select your role to continue.'); return }
    setLoading(true)
    try {
      const data = await verifyOtp(phone, otp, role)
      onVerified(data.user_id, role)
    } catch (err) {
      setError(err.detail ?? 'Incorrect OTP. Please try again.')
      setDigits(['', '', '', '', '', ''])
      refs.current[0]?.focus()
    } finally {
      setLoading(false)
    }
  }

  const otpFilled = digits.every(d => d !== '')

  return (
    <div className="auth-layout">
      {/* Brand panel */}
      <div className="brand-panel">
        <div className="brand-logo">Skill<span>Connect</span></div>
        <h1 className="brand-headline">Almost there!</h1>
        <p className="brand-sub">
          Verify your number and choose how you'd like to use SkillConnect.
          You can switch roles anytime from your dashboard.
        </p>
        <ul className="brand-features">
          <li><span className="feat-icon">🛠</span> <strong>Sellers</strong> — offer your skills and get hired</li>
          <li><span className="feat-icon">🛒</span> <strong>Buyers</strong> — find verified professionals near you</li>
          <li><span className="feat-icon">🔄</span> Switch roles anytime from your profile</li>
        </ul>
      </div>

      {/* Form panel */}
      <div className="form-panel">
        <div className="form-box">

          {/* Back */}
          <button className="otp-back-btn" onClick={onBack}>
            <ArrowLeftOutlined style={{ fontSize: 13 }} /> Change number
          </button>

          {/* Icon + heading */}
          <div className="otp-icon-wrap">
            <LockOutlined style={{ fontSize: 24, color: '#6d28d9' }} />
          </div>
          <Title level={3} className="form-title" style={{ marginBottom: 4 }}>Enter OTP</Title>
          <Text type="secondary" style={{ display: 'block', marginBottom: 28, fontSize: 14 }}>
            Sent to <strong style={{ color: '#111827' }}>{phone}</strong>
          </Text>

          {/* Sandbox hint */}
          <div className="sandbox-hint" style={{ marginBottom: 24 }}>
            <LockOutlined />
            Sandbox — OTP is always <strong style={{ marginLeft: 4, letterSpacing: 2 }}>654321</strong>
          </div>

          {/* OTP boxes */}
          <div className="otp-row" onPaste={handlePaste}>
            {digits.map((d, i) => (
              <input
                key={i}
                ref={el => refs.current[i] = el}
                className={`otp-cell ${d ? 'otp-cell--filled' : ''}`}
                type="text"
                inputMode="numeric"
                maxLength={1}
                value={d}
                onChange={e => handleDigit(i, e.target.value)}
                onKeyDown={e => handleKeyDown(i, e)}
                autoFocus={i === 0}
              />
            ))}
          </div>

          {/* Resend */}
          <div style={{ textAlign: 'right', marginTop: -16, marginBottom: 24 }}>
            {countdown > 0
              ? <Text type="secondary" style={{ fontSize: 13 }}>Resend in {countdown}s</Text>
              : <button className="resend-btn" onClick={() => setCountdown(30)}>Resend OTP</button>
            }
          </div>

          {/* Role heading */}
          <Text strong style={{ display: 'block', marginBottom: 12, fontSize: 14, color: '#374151' }}>
            I want to
          </Text>

          {/* Role cards */}
          <div className="role-grid" style={{ marginBottom: 24 }}>
            {[
              { key: 'seller', icon: '🛠', title: 'Sell Services', desc: 'I offer skills professionally' },
              { key: 'buyer',  icon: '🛒', title: 'Hire Talent',   desc: 'I need skilled professionals' },
            ].map(r => (
              <div
                key={r.key}
                className={`role-card ${role === r.key ? 'active' : ''}`}
                onClick={() => setRole(r.key)}
                style={{ position: 'relative' }}
              >
                {role === r.key && (
                  <CheckCircleFilled
                    style={{ position: 'absolute', top: 10, right: 10, color: '#6d28d9', fontSize: 16 }}
                  />
                )}
                <span className="role-icon">{r.icon}</span>
                <div className="role-name">{r.title}</div>
                <div className="role-desc">{r.desc}</div>
              </div>
            ))}
          </div>

          {error && (
            <Alert message={error} type="error" showIcon style={{ borderRadius: 8, marginBottom: 16 }} />
          )}

          <Button
            type="primary"
            size="large"
            block
            loading={loading}
            disabled={!otpFilled || !role}
            onClick={handleSubmit}
            style={{ height: 46, fontSize: 15, fontWeight: 600 }}
          >
            Verify & Continue
          </Button>

        </div>
      </div>
    </div>
  )
}
