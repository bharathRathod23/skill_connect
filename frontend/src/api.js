const BASE = '/api/v1'
const CLIENT_VERSION = 'web-0.4.4' // bump when auth/session behavior changes

// Diagnostic state for session-storage triage (module-scoped: survives
// SPA navigation, resets on page reload).
let sessionDiag = 'none'

// In-memory session — the PRIMARY source of truth while the tab lives.
// localStorage is best-effort persistence across reloads; some browsers
// (privacy modes, corporate endpoint-security policies) silently block or
// wipe it, which must not break the session mid-use.
let memSession = { token: null, userId: null, role: null }

// ── Session management ────────────────────────────────────────────────────────
// The session JWT returned by /auth/otp/verify is stored in localStorage and
// attached to every request. A 401 clears the session and notifies the app.

const TOKEN_KEY = 'sc_session_token'
const USER_KEY = 'sc_user_id'
const ROLE_KEY = 'sc_user_role'

function safeGet(key) {
  try { return localStorage.getItem(key) } catch { return null }
}

export const getSession = () => ({
  token: memSession.token ?? safeGet(TOKEN_KEY),
  userId: memSession.userId ?? safeGet(USER_KEY),
  role: memSession.role ?? safeGet(ROLE_KEY),
})

function setSession({ token, userId, role }) {
  memSession = { token, userId, role: role ?? memSession.role }
  try {
    localStorage.setItem(TOKEN_KEY, token)
    localStorage.setItem(USER_KEY, userId)
    if (role) localStorage.setItem(ROLE_KEY, role)
    // read-back check: catches browsers/extensions that silently drop writes
    sessionDiag = localStorage.getItem(TOKEN_KEY) === token ? 'stored-ok' : 'readback-mismatch'
  } catch (e) {
    sessionDiag = `store-threw:${e.name}`
  }
}

export function clearSession() {
  memSession = { token: null, userId: null, role: null }
  try {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
    localStorage.removeItem(ROLE_KEY)
  } catch { /* storage blocked — memory already cleared */ }
}

async function request(method, path, body) {
  // memory first (immune to storage-blocking browsers), storage as fallback
  const token = memSession.token ?? safeGet(TOKEN_KEY)
  const readDiag = memSession.token
    ? 'tok-mem'
    : token ? 'tok-storage' : 'tok-absent'
  const headers = {
    'Content-Type': 'application/json',
    'X-Client-Version': CLIENT_VERSION,
    'X-Client-Diag': `${sessionDiag}|${readDiag}`,
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
    // Some corporate proxies/extensions strip Authorization while letting
    // custom headers through — send the token both ways; the backend
    // accepts either.
    headers['X-Session-Token'] = token
  }

  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })

  if (res.status === 401 && !path.startsWith('/auth/')) {
    // Session expired or invalid — drop it and send the app back to login.
    clearSession()
    window.dispatchEvent(new CustomEvent('sc:unauthorized'))
  }

  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const fallback = `Request failed (HTTP ${res.status}). Please try again.`
    let detail = data.detail ?? fallback
    if (typeof detail !== 'string') {
      // FastAPI validation errors are arrays of {loc, msg, ...}
      detail = Array.isArray(detail)
        ? detail.map(d => d.msg ?? JSON.stringify(d)).join('; ')
        : fallback
    }
    throw { status: res.status, detail }
  }
  return data
}

// ── Auth ──────────────────────────────────────────────────────────────────────
export const requestOtp = (phone) =>
  request('POST', '/auth/otp/request', { phone })

export const verifyOtp = async (phone, otp, role) => {
  const data = await request('POST', '/auth/otp/verify', { phone, otp, role })
  setSession({ token: data.session_token, userId: data.user_id, role: data.role })
  return data
}

export const getUser = (userId) =>
  request('GET', `/users/${userId}`)

export const patchRole = async (userId, role) => {
  const data = await request('PATCH', `/users/${userId}/role`, { role })
  memSession.role = data.role
  try { localStorage.setItem(ROLE_KEY, data.role) } catch { /* storage blocked */ }
  return data
}

// ── Listings ──────────────────────────────────────────────────────────────────
export const getCategories = () =>
  request('GET', '/listings/categories')

export const searchListings = (params = {}) => {
  const qs = new URLSearchParams(
    Object.fromEntries(Object.entries(params).filter(([, v]) => v !== undefined && v !== '' && v !== null))
  ).toString()
  return request('GET', `/listings/search${qs ? '?' + qs : ''}`)
}

export const getListing = (listingId) =>
  request('GET', `/listings/${listingId}`)

export const getSellerListings = (sellerId) =>
  request('GET', `/listings/seller/${sellerId}`)

export const createListing = (body) =>
  request('POST', '/listings', body)

export const updateListing = (listingId, body) =>
  request('PATCH', `/listings/${listingId}`, body)

export const deleteListing = (listingId) =>
  request('DELETE', `/listings/${listingId}`)

export const addListingPhoto = (listingId, url) =>
  request('POST', `/listings/${listingId}/photos`, { url })

// ── Booking ───────────────────────────────────────────────────────────────────
export const getAvailability = (sellerId) =>
  request('GET', `/availability/${sellerId}`)

export const setAvailability = (sellerId, slots) =>
  request('PUT', `/availability/${sellerId}`, { slots })

export const createBooking = (body) =>
  request('POST', '/bookings', body)

export const getBooking = (bookingId) =>
  request('GET', `/bookings/${bookingId}`)

export const getUserBookings = (userId) =>
  request('GET', `/bookings/user/${userId}`)

export const respondToBooking = (bookingId, action) =>
  request('POST', `/bookings/${bookingId}/respond`, { action })

export const cancelBooking = (bookingId, cancelledBy) =>
  request('POST', `/bookings/${bookingId}/cancel`, { cancelled_by: cancelledBy })

// ── Payments ──────────────────────────────────────────────────────────────────
export const initiatePayment = (booking, method) =>
  request('POST', `/payments/initiate`, {
    booking_id: booking.booking_id,
    buyer_id: booking.buyer_id,
    seller_id: booking.seller_id,
    amount_paise: booking.price_paise,
    method,
  })

export const confirmPayment = (paymentId) =>
  request('POST', `/payments/${paymentId}/confirm`)

export const requestRefund = (paymentId) =>
  request('POST', `/payments/refund`, { payment_id: paymentId })

export const getPaymentByBooking = (bookingId) =>
  request('GET', `/payments/booking/${bookingId}`)

// ── Chat ──────────────────────────────────────────────────────────────────────
export const getMessages = (bookingId) =>
  request('GET', `/chat/${bookingId}`)

export const sendMessage = (bookingId, senderId, text) =>
  request('POST', `/chat/${bookingId}/messages`, { sender_id: senderId, text })

// ── Reviews ───────────────────────────────────────────────────────────────────
export const submitReview = (body) =>
  request('POST', '/reviews', body)

export const getListingReviews = (listingId) =>
  request('GET', `/reviews/listing/${listingId}`)

// ── Trust & Safety ────────────────────────────────────────────────────────────
export const reportUser = (body) =>
  request('POST', '/reports', body)

export const submitDispute = (body) =>
  request('POST', '/disputes', body)
