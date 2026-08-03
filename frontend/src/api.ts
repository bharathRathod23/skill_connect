import type {
  Listing, CreateListingPayload, Booking, Payment,
  Message, Review, User, UserRole,
} from './types'

const BASE = (import.meta.env.VITE_API_BASE as string | undefined) ?? '/api/v1'
const CLIENT_VERSION = 'web-1.0.0'

let sessionDiag = 'none'

// In-memory session — primary source of truth while tab lives
let memSession = { token: null as string | null, userId: null as string | null, role: null as string | null }

const TOKEN_KEY = 'sc_session_token'
const USER_KEY  = 'sc_user_id'
const ROLE_KEY  = 'sc_user_role'

function safeGet(key: string): string | null {
  try { return localStorage.getItem(key) } catch { return null }
}

export const getSession = () => ({
  token:  memSession.token  ?? safeGet(TOKEN_KEY),
  userId: memSession.userId ?? safeGet(USER_KEY),
  role:   memSession.role   ?? safeGet(ROLE_KEY),
})

export function setSessionMem(token: string, userId: string, role: UserRole) {
  memSession = { token, userId, role }
  try {
    localStorage.setItem(TOKEN_KEY, token)
    localStorage.setItem(USER_KEY,  userId)
    localStorage.setItem(ROLE_KEY,  role)
    sessionDiag = localStorage.getItem(TOKEN_KEY) === token ? 'stored-ok' : 'readback-mismatch'
  } catch (e: unknown) {
    sessionDiag = `store-threw:${(e as Error).name}`
  }
}

export function clearSessionMem() {
  memSession = { token: null, userId: null, role: null }
  try {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
    localStorage.removeItem(ROLE_KEY)
  } catch { /* storage blocked */ }
}

// ── Core request ──────────────────────────────────────────────────────────────
async function request<T = unknown>(method: string, path: string, body?: unknown): Promise<T> {
  const token   = memSession.token ?? safeGet(TOKEN_KEY)
  const readDiag = memSession.token ? 'tok-mem' : token ? 'tok-storage' : 'tok-absent'
  const headers: Record<string, string> = {
    'Content-Type':     'application/json',
    'X-Client-Version': CLIENT_VERSION,
    'X-Client-Diag':    `${sessionDiag}|${readDiag}`,
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
    headers['X-Session-Token'] = token
  }

  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })

  if (res.status === 401 && !path.startsWith('/auth/')) {
    clearSessionMem()
    window.dispatchEvent(new CustomEvent('sc:unauthorized'))
  }

  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const fallback = `Request failed (HTTP ${res.status}). Please try again.`
    let detail: string = (data as { detail?: unknown }).detail != null
      ? String((data as { detail: unknown }).detail)
      : fallback
    if (Array.isArray((data as { detail?: unknown[] }).detail)) {
      detail = ((data as { detail: Array<{ msg?: string }> }).detail)
        .map(d => d.msg ?? JSON.stringify(d)).join('; ')
    }
    throw { status: res.status, detail }
  }
  return data as T
}

// ── Auth ──────────────────────────────────────────────────────────────────────
export const requestOtp = (phone: string) =>
  request('POST', '/auth/otp/request', { phone })

export const verifyOtp = async (phone: string, otp: string, role: UserRole) => {
  const data = await request<{ session_token: string; user_id: string; role: UserRole }>(
    'POST', '/auth/otp/verify', { phone, otp, role }
  )
  setSessionMem(data.session_token, data.user_id, data.role)
  return data
}

export const getUser = (userId: string) =>
  request<User>('GET', `/users/${userId}`)

export const patchRole = async (userId: string, role: UserRole) => {
  const data = await request<User>('PATCH', `/users/${userId}/role`, { role })
  memSession.role = data.role
  try { localStorage.setItem(ROLE_KEY, data.role) } catch { /* storage blocked */ }
  return data
}

// ── Listings ──────────────────────────────────────────────────────────────────
export const searchListings = (params: Record<string, string | number | undefined> = {}) => {
  const qs = new URLSearchParams(
    Object.fromEntries(
      Object.entries(params)
        .filter(([, v]) => v !== undefined && v !== '' && v !== null)
        .map(([k, v]) => [k, String(v)])
    )
  ).toString()
  return request<Listing[]>('GET', `/listings/search${qs ? '?' + qs : ''}`)
}

export const getListing = (listingId: string) =>
  request<Listing>('GET', `/listings/${listingId}`)

export const getSellerListings = (sellerId: string) =>
  request<Listing[]>('GET', `/listings/seller/${sellerId}`)

export const createListing = (body: CreateListingPayload) =>
  request<Listing>('POST', '/listings', body)

export const updateListing = (listingId: string, body: Partial<Listing>) =>
  request<Listing>('PATCH', `/listings/${listingId}`, body)

export const deleteListing = (listingId: string) =>
  request('DELETE', `/listings/${listingId}`)

export const addListingPhoto = (listingId: string, url: string) =>
  request('POST', `/listings/${listingId}/photos`, { url })

// ── Availability & Bookings ───────────────────────────────────────────────────
export const getAvailability = (sellerId: string) =>
  request('GET', `/availability/${sellerId}`)

export const setAvailability = (sellerId: string, slots: unknown[]) =>
  request('PUT', `/availability/${sellerId}`, { slots })

export const createBooking = (body: unknown) =>
  request<Booking>('POST', '/bookings', body)

export const getBooking = (bookingId: string) =>
  request<Booking>('GET', `/bookings/${bookingId}`)

export const getUserBookings = (userId: string) =>
  request<Booking[]>('GET', `/bookings/user/${userId}`)

export const respondToBooking = (bookingId: string, action: 'approve' | 'decline') =>
  request('POST', `/bookings/${bookingId}/respond`, { action })

export const cancelBooking = (bookingId: string, cancelledBy: string) =>
  request('POST', `/bookings/${bookingId}/cancel`, { cancelled_by: cancelledBy })

// ── Payments ──────────────────────────────────────────────────────────────────
export const initiatePayment = (booking: Booking, method: string) =>
  request<Payment>('POST', '/payments/initiate', {
    booking_id:   booking.booking_id,
    buyer_id:     booking.buyer_id,
    seller_id:    booking.seller_id,
    amount_paise: booking.price_paise,
    method,
  })

export const confirmPayment = (paymentId: string) =>
  request<Payment>('POST', `/payments/${paymentId}/confirm`)

export const requestRefund = (paymentId: string) =>
  request('POST', '/payments/refund', { payment_id: paymentId })

export const getPaymentByBooking = (bookingId: string) =>
  request<Payment>('GET', `/payments/booking/${bookingId}`)

// ── Chat ──────────────────────────────────────────────────────────────────────
export const getMessages = (bookingId: string) =>
  request<Message[]>('GET', `/chat/${bookingId}`)

export const sendMessage = (bookingId: string, senderId: string, text: string) =>
  request<Message>('POST', `/chat/${bookingId}/messages`, { sender_id: senderId, text })

// ── Reviews ───────────────────────────────────────────────────────────────────
export const submitReview = (body: Omit<Review, 'review_id' | 'created_at'>) =>
  request<Review>('POST', '/reviews', body)

export const getListingReviews = (listingId: string) =>
  request<Review[]>('GET', `/reviews/listing/${listingId}`)

// ── Trust & Safety ────────────────────────────────────────────────────────────
export const reportUser   = (body: unknown) => request('POST', '/reports', body)
export const submitDispute = (body: unknown) => request('POST', '/disputes', body)
