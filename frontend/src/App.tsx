import React, { useEffect, lazy, Suspense } from 'react'
import { Routes, Route, Navigate, useNavigate } from 'react-router-dom'
import { useAppDispatch, useAppSelector } from './store'
import { clearSession } from './store/slices/authSlice'

const PhoneEntry    = lazy(() => import('./pages/PhoneEntry'))
const OtpVerify     = lazy(() => import('./pages/OtpVerify'))
const Dashboard     = lazy(() => import('./pages/Dashboard'))
const SearchPage    = lazy(() => import('./pages/SearchPage'))
const ListingDetail = lazy(() => import('./pages/ListingDetail'))
const CreateListing = lazy(() => import('./pages/CreateListing'))
const MyListings    = lazy(() => import('./pages/MyListings'))
const MyBookings    = lazy(() => import('./pages/MyBookings'))
const ChatPage      = lazy(() => import('./pages/ChatPage'))
const ReviewPage    = lazy(() => import('./pages/ReviewPage'))

function PageLoader() {
  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="flex flex-col items-center gap-4">
        <div className="w-10 h-10 border-4 border-brand-200 border-t-brand-700 rounded-full animate-spin" />
        <p className="text-sm text-gray-500 font-medium">Loading…</p>
      </div>
    </div>
  )
}

function RequireAuth({ children }: { children: React.ReactNode }) {
  const { token } = useAppSelector(s => s.auth)
  if (!token) return <Navigate to="/login" replace />
  return <>{children}</>
}

function RequireGuest({ children }: { children: React.ReactNode }) {
  const { token, role } = useAppSelector(s => s.auth)
  if (token) return <Navigate to={role === 'seller' ? '/my-listings' : '/search'} replace />
  return <>{children}</>
}

export default function App() {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()

  useEffect(() => {
    const handler = () => {
      dispatch(clearSession('Your session has expired. Please sign in again.'))
      navigate('/login', { replace: true })
    }
    window.addEventListener('sc:unauthorized', handler)
    return () => window.removeEventListener('sc:unauthorized', handler)
  }, [dispatch, navigate])

  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        {/* Auth */}
        <Route path="/login"  element={<RequireGuest><PhoneEntry /></RequireGuest>} />
        <Route path="/verify" element={<OtpVerify />} />

        {/* Authenticated */}
        <Route path="/dashboard"           element={<RequireAuth><Dashboard /></RequireAuth>} />
        <Route path="/search"              element={<RequireAuth><SearchPage /></RequireAuth>} />
        <Route path="/listings/:id"        element={<RequireAuth><ListingDetail /></RequireAuth>} />
        <Route path="/my-listings"         element={<RequireAuth><MyListings /></RequireAuth>} />
        <Route path="/my-listings/create"  element={<RequireAuth><CreateListing /></RequireAuth>} />
        <Route path="/my-bookings"         element={<RequireAuth><MyBookings /></RequireAuth>} />
        <Route path="/bookings/:id/chat"   element={<RequireAuth><ChatPage /></RequireAuth>} />
        <Route path="/bookings/:id/review" element={<RequireAuth><ReviewPage /></RequireAuth>} />

        {/* Default */}
        <Route path="/" element={<DefaultRedirect />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}

function DefaultRedirect() {
  const { token, role } = useAppSelector(s => s.auth)
  if (!token) return <Navigate to="/login" replace />
  return <Navigate to={role === 'seller' ? '/my-listings' : '/search'} replace />
}
