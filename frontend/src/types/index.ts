// ── Auth ─────────────────────────────────────────────
export type UserRole = 'seller' | 'buyer'

export interface Session {
  token: string | null
  userId: string | null
  role: UserRole | null
}

export interface User {
  user_id: string
  phone: string
  role: UserRole
  created_at: string
}

// ── Listings ─────────────────────────────────────────
export type Category =
  | 'cooking' | 'fitness' | 'beauty_salon' | 'music_dance'
  | 'academic_tutoring' | 'photography' | 'craft_hobby' | 'other'

export type LocationType = 'buyer_home' | 'seller_location' | 'online'

export interface Listing {
  listing_id: string
  seller_id: string
  title: string
  description?: string
  category: Category
  duration_minutes: number
  price_paise: number
  location_type: LocationType
  city?: string
  address?: string
  latitude?: number | null
  longitude?: number | null
  languages?: string[]
  status: 'active' | 'draft' | 'suspended'
  avg_rating?: number
  review_count?: number
  created_at?: string
}

export interface CreateListingPayload {
  seller_id: string
  title: string
  description?: string
  category: Category
  duration_minutes: number
  price_paise: number
  location_type: LocationType
  city: string
  address?: string
  latitude?: number | null
  longitude?: number | null
  languages?: string[]
}

// ── Bookings ─────────────────────────────────────────
export type BookingStatus =
  | 'pending_approval' | 'confirmed' | 'completed' | 'cancelled' | 'rejected'

export interface Booking {
  booking_id: string
  listing_id: string
  seller_id: string
  buyer_id: string
  status: BookingStatus
  slot_date: string
  slot_time: string
  duration_minutes: number
  price_paise: number
  session_location?: string
  address?: string
  latitude?: number | null
  longitude?: number | null
  notes?: string
  cancellation_reason?: string
  listing_title?: string
  listing_category?: Category
  buyer_phone?: string
  seller_phone?: string
}

// ── Payments ─────────────────────────────────────────
export interface Payment {
  payment_id: string
  booking_id: string
  buyer_id: string
  seller_id: string
  amount_paise: number
  method: string
  status: 'pending' | 'completed' | 'refunded' | 'failed'
}

// ── Chat ─────────────────────────────────────────────
export interface Message {
  message_id?: string
  booking_id: string
  sender_id: string
  text: string
  sent_at?: string
  is_system?: boolean
}

// ── Reviews ──────────────────────────────────────────
export interface Review {
  review_id: string
  booking_id: string
  listing_id: string
  reviewer_id: string
  reviewee_id: string
  rating: number
  text?: string
  created_at: string
}

// ── API Error ────────────────────────────────────────
export interface ApiError {
  status: number
  detail: string
}
