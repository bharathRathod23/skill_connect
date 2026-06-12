import { useEffect, useState } from 'react'
import { ConfigProvider } from 'antd'
import { clearSession, getSession } from './api'
import './App.css'

import PhoneEntry     from './pages/PhoneEntry'
import OtpVerify      from './pages/OtpVerify'
import Dashboard      from './pages/Dashboard'
import SearchPage     from './pages/SearchPage'
import ListingDetail  from './pages/ListingDetail'
import CreateListing  from './pages/CreateListing'
import MyListings     from './pages/MyListings'
import MyBookings     from './pages/MyBookings'
import ChatPage       from './pages/ChatPage'
import ReviewPage     from './pages/ReviewPage'

const theme = {
  token: {
    colorPrimary:      '#6d28d9',
    colorPrimaryHover: '#7c3aed',
    borderRadius:      10,
    fontFamily:        "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    fontSize:          14,
  },
}

export default function App() {
  // Restore a persisted session (JWT in localStorage) on page load.
  const saved = getSession()
  const hasSession = Boolean(saved.token && saved.userId)

  const [screen,          setScreen]          = useState(
    hasSession ? (saved.role === 'seller' ? 'my-listings' : 'search') : 'phone'
  )
  const [phone,           setPhone]           = useState('')
  const [userId,          setUserId]          = useState(hasSession ? saved.userId : null)
  const [userRole,        setUserRole]        = useState(hasSession ? saved.role : null)
  const [selectedListing, setSelectedListing] = useState(null)
  const [selectedBooking, setSelectedBooking] = useState(null)
  const [sessionNotice,   setSessionNotice]   = useState('')

  function handleVerified(uid, role) {
    setSessionNotice('')
    setUserId(uid)
    setUserRole(role)
    setScreen(role === 'seller' ? 'my-listings' : 'search')
  }

  function handleLogout(notice = '') {
    clearSession()
    setSessionNotice(typeof notice === 'string' ? notice : '')
    setPhone('')
    setUserId(null)
    setUserRole(null)
    setSelectedListing(null)
    setSelectedBooking(null)
    setScreen('phone')
  }

  // The API layer fires this when a request returns 401 (expired/invalid
  // session) — drop back to the login screen and explain why.
  useEffect(() => {
    const onUnauthorized = () =>
      handleLogout('Your session has expired. Please sign in again.')
    window.addEventListener('sc:unauthorized', onUnauthorized)
    return () => window.removeEventListener('sc:unauthorized', onUnauthorized)
  }, [])

  function handleViewListing(listing) {
    setSelectedListing(listing)
    setScreen('listing-detail')
  }

  function handleOpenChat(booking) {
    setSelectedBooking(booking)
    setScreen('chat')
  }

  const sharedProps = {
    userId,
    userRole,
    onNavigate: setScreen,
    onLogout:   handleLogout,
  }

  return (
    <ConfigProvider theme={theme}>

      {screen === 'phone' && (
        <PhoneEntry notice={sessionNotice} onSent={p => { setPhone(p); setScreen('otp') }} />
      )}

      {screen === 'otp' && (
        <OtpVerify
          phone={phone}
          onVerified={(uid, role) => handleVerified(uid, role)}
          onBack={() => setScreen('phone')}
        />
      )}

      {screen === 'dashboard' && (
        <Dashboard
          {...sharedProps}
        />
      )}

      {screen === 'search' && (
        <SearchPage
          {...sharedProps}
          onViewListing={handleViewListing}
        />
      )}

      {screen === 'listing-detail' && (
        <ListingDetail
          {...sharedProps}
          listing={selectedListing}
          onBack={() => setScreen('search')}
        />
      )}

      {screen === 'my-listings' && (
        <MyListings
          {...sharedProps}
          onCreateNew={() => setScreen('create-listing')}
          onViewListing={handleViewListing}
        />
      )}

      {screen === 'create-listing' && (
        <CreateListing
          {...sharedProps}
          onCreated={() => setScreen('my-listings')}
          onBack={() => setScreen('my-listings')}
        />
      )}

      {screen === 'my-bookings' && (
        <MyBookings
          {...sharedProps}
          onOpenChat={handleOpenChat}
        />
      )}

      {screen === 'chat' && (
        <ChatPage
          {...sharedProps}
          booking={selectedBooking}
          onBack={() => setScreen('my-bookings')}
        />
      )}

      {screen === 'review' && (
        <ReviewPage
          {...sharedProps}
          booking={selectedBooking}
          onBack={() => setScreen('my-bookings')}
        />
      )}

    </ConfigProvider>
  )
}
