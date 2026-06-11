const BASE = '/api/v1'

async function request(method, path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw { status: res.status, detail: data.detail ?? JSON.stringify(data) }
  return data
}

// ── Auth ──────────────────────────────────────────────────────────────────────
export const requestOtp = (phone) =>
  request('POST', '/auth/otp/request', { phone })

export const verifyOtp = (phone, otp, role) =>
  request('POST', '/auth/otp/verify', { phone, otp, role })

export const getUser = (userId) =>
  request('GET', `/users/${userId}`)

export const patchRole = (userId, role) =>
  request('PATCH', `/users/${userId}/role`, { role })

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
  fetch(`${BASE}/listings/${listingId}`, { method: 'DELETE' })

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
export const initiatePayment = (bookingId, method) =>
  request('POST', `/payments/initiate`, { booking_id: bookingId, method })

export const confirmPayment = (paymentId) =>
  request('POST', `/payments/${paymentId}/confirm`)

export const requestRefund = (bookingId) =>
  request('POST', `/payments/refund`, { booking_id: bookingId })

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
