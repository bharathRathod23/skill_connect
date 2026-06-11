import React from 'react'

const SELLER_NAV = [
  { key: 'my-listings',    icon: '📋', label: 'My Listings' },
  { key: 'create-listing', icon: '➕', label: 'Create Listing' },
  { key: 'my-bookings',    icon: '📅', label: 'My Bookings' },
  { key: 'search',         icon: '🔍', label: 'Browse Skills' },
]

const BUYER_NAV = [
  { key: 'search',      icon: '🔍', label: 'Browse Skills' },
  { key: 'my-bookings', icon: '📅', label: 'My Bookings' },
]

export default function AppShell({ userId, userRole, activeScreen, onNavigate, onLogout, children }) {
  const navItems = userRole === 'seller' ? SELLER_NAV : BUYER_NAV
  const avatarChar = userId ? userId[0].toUpperCase() : 'U'

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-logo">
          Skill<span style={{ color: '#a78bfa' }}>Connect</span>
        </div>

        <nav className="sidebar-nav">
          {navItems.map(item => (
            <button
              key={item.key}
              className={'sidebar-item' + (activeScreen === item.key ? ' active' : '')}
              onClick={() => onNavigate && onNavigate(item.key)}
            >
              <span>{item.icon}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-user">
            <div className="sidebar-avatar">{avatarChar}</div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontSize: 13, fontWeight: 600, color: '#e2e8f0', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {userId ? userId.slice(0, 16) : 'User'}
              </div>
              <div style={{ fontSize: 11, color: '#94a3b8', textTransform: 'capitalize' }}>{userRole ?? 'buyer'}</div>
            </div>
          </div>
          <button className="sidebar-logout" onClick={onLogout} title="Logout">
            🚪
          </button>
        </div>
      </aside>

      <div className="main-content">
        {children}
      </div>
    </div>
  )
}
