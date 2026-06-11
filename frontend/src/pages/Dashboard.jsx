import { useState, useEffect } from 'react'
import { Card, Button, Tag, Avatar, Descriptions, Divider, Typography, Space, Alert, Spin } from 'antd'
import {
  UserOutlined, SwapOutlined, LogoutOutlined,
  ShopOutlined, ShoppingCartOutlined, KeyOutlined, SafetyCertificateOutlined,
  SearchOutlined, CalendarOutlined,
} from '@ant-design/icons'
import { getUser, patchRole } from '../api'

const { Title, Text } = Typography

const ROLE_META = {
  seller: { color: 'gold',  label: 'Seller', icon: <ShopOutlined />,         bg: '#fffbeb', border: '#fde68a' },
  buyer:  { color: 'blue',  label: 'Buyer',  icon: <ShoppingCartOutlined />, bg: '#eff6ff', border: '#bfdbfe' },
}

function today() {
  return new Date().toLocaleDateString('en-IN', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })
}

export default function Dashboard({ userId, onLogout, onNavigate }) {
  const [user, setUser]       = useState(null)
  const [toggling, setToggling] = useState(false)
  const [error, setError]     = useState('')

  useEffect(() => {
    getUser(userId).then(setUser).catch(() => setError('Could not load your profile.'))
  }, [userId])

  async function handleToggle() {
    setError('')
    setToggling(true)
    try {
      const updated = await patchRole(userId, user.role === 'seller' ? 'buyer' : 'seller')
      setUser(updated)
    } catch (err) {
      setError(err.detail ?? 'Failed to switch role. Try again.')
    } finally {
      setToggling(false)
    }
  }

  if (!user) return (
    <div className="dash-layout" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      {error ? <Alert message={error} type="error" showIcon /> : <Spin size="large" />}
    </div>
  )

  const meta      = ROLE_META[user.role] ?? ROLE_META.buyer
  const otherRole = user.role === 'seller' ? 'Buyer' : 'Seller'
  const isSeller  = user.role === 'seller'

  return (
    <div className="dash-layout">
      {/* Header */}
      <div className="dash-header">
        <div className="dash-logo">Skill<span>Connect</span></div>
        <Space>
          <Tag color={meta.color} icon={meta.icon} style={{ fontSize: 13, padding: '2px 10px' }}>
            {meta.label}
          </Tag>
          <Button icon={<LogoutOutlined />} onClick={onLogout} size="small" type="text" danger>
            Sign out
          </Button>
        </Space>
      </div>

      <div className="dash-body">
        {/* Greeting */}
        <div className="dash-greeting">Welcome back 👋</div>
        <div className="dash-date">{today()}</div>

        {/* Quick navigation buttons */}
        <Space style={{ marginBottom: 28 }} size={12} wrap>
          {isSeller ? (
            <>
              <Button
                type="primary"
                size="large"
                icon={<ShopOutlined />}
                onClick={() => onNavigate?.('my-listings')}
                style={{ background: '#6d28d9', borderColor: '#6d28d9', borderRadius: 10, fontWeight: 600 }}
              >
                My Listings
              </Button>
              <Button
                size="large"
                icon={<CalendarOutlined />}
                onClick={() => onNavigate?.('my-bookings')}
                style={{ borderColor: '#6d28d9', color: '#6d28d9', borderRadius: 10, fontWeight: 600 }}
              >
                My Bookings
              </Button>
            </>
          ) : (
            <>
              <Button
                type="primary"
                size="large"
                icon={<SearchOutlined />}
                onClick={() => onNavigate?.('search')}
                style={{ background: '#6d28d9', borderColor: '#6d28d9', borderRadius: 10, fontWeight: 600 }}
              >
                Browse Skills
              </Button>
              <Button
                size="large"
                icon={<CalendarOutlined />}
                onClick={() => onNavigate?.('my-bookings')}
                style={{ borderColor: '#6d28d9', color: '#6d28d9', borderRadius: 10, fontWeight: 600 }}
              >
                My Bookings
              </Button>
            </>
          )}
        </Space>

        {/* Stats row */}
        <div className="stat-grid">
          <div className="stat-card">
            <div className="stat-label">Current Role</div>
            <div className="stat-value" style={{ color: isSeller ? '#92400e' : '#1e40af' }}>
              {meta.label}
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Auth Method</div>
            <div className="stat-value" style={{ fontSize: 15 }}>OTP</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Account Status</div>
            <div className="stat-value" style={{ color: '#059669', fontSize: 15 }}>Active</div>
          </div>
        </div>

        {/* Profile card */}
        <Card
          style={{ borderRadius: 14, border: '1px solid #e5e7eb', boxShadow: '0 1px 8px rgba(0,0,0,0.04)' }}
          styles={{ body: { padding: '28px 28px' } }}
        >
          <Space align="start" size={20} style={{ marginBottom: 24 }}>
            <Avatar
              size={56}
              style={{ background: 'linear-gradient(135deg, #6d28d9, #3730a3)', fontWeight: 700, fontSize: 22 }}
            >
              {isSeller ? 'S' : 'B'}
            </Avatar>
            <div>
              <Title level={5} style={{ margin: 0, color: '#111827' }}>Your Account</Title>
              <Text type="secondary" style={{ fontSize: 13 }}>SkillConnect marketplace profile</Text>
            </div>
          </Space>

          <Descriptions
            column={1}
            size="small"
            styles={{ label: { color: '#6b7280', width: 130 }, content: { color: '#111827', fontWeight: 500 } }}
          >
            <Descriptions.Item label={<><UserOutlined style={{ marginRight: 6 }} />User ID</>}>
              <Text copyable code style={{ fontSize: 12 }}>{user.user_id}</Text>
            </Descriptions.Item>
            <Descriptions.Item label={<><SafetyCertificateOutlined style={{ marginRight: 6 }} />Role</>}>
              <Tag color={meta.color} icon={meta.icon}>{meta.label}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label={<><KeyOutlined style={{ marginRight: 6 }} />Auth method</>}>
              Mobile OTP
            </Descriptions.Item>
          </Descriptions>

          <Divider style={{ margin: '20px 0' }} />

          {error && <Alert message={error} type="error" showIcon style={{ borderRadius: 8, marginBottom: 16 }} />}

          <Space direction="vertical" style={{ width: '100%' }} size={12}>
            <Button
              type="primary"
              ghost
              icon={<SwapOutlined />}
              size="large"
              block
              loading={toggling}
              onClick={handleToggle}
              style={{ borderColor: '#6d28d9', color: '#6d28d9', borderRadius: 10 }}
            >
              Switch to {otherRole}
            </Button>
            <Text type="secondary" style={{ fontSize: 12, textAlign: 'center', display: 'block' }}>
              Switching role changes your view — your account stays the same.
            </Text>
          </Space>
        </Card>
      </div>
    </div>
  )
}
