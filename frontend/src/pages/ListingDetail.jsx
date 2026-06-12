import { useState, useEffect } from 'react'
import { message as antMessage } from 'antd'
import AppShell from '../components/AppShell'
import LocationPicker from '../components/LocationPicker'
import { getListingReviews, createBooking } from '../api'
import { formatDuration } from '../utils/duration'

const CAT_EMOJI  = { cooking:'🍳', fitness:'💪', beauty_salon:'💅', music_dance:'🎵', academic_tutoring:'📚', photography:'📷', craft_hobby:'🎨', other:'✨' }
const CAT_LABEL  = { cooking:'Cooking', fitness:'Fitness', beauty_salon:'Beauty & Salon', music_dance:'Music & Dance', academic_tutoring:'Academic Tutoring', photography:'Photography', craft_hobby:'Craft & Hobby', other:'Other' }

function Stars({ value }) {
  return (
    <span>
      {[1,2,3,4,5].map(n => (
        <span key={n} style={{ color: n <= Math.round(value) ? '#f59e0b' : '#d1d5db', fontSize: 16 }}>★</span>
      ))}
    </span>
  )
}

export default function ListingDetail({ listing, userId, onBack, onNavigate, onLogout, userRole }) {
  const [reviews, setReviews]         = useState([])
  const [loadingReviews, setLoadingReviews] = useState(true)
  const [modalOpen, setModalOpen]     = useState(false)
  const [submitting, setSubmitting]   = useState(false)
  const [bookingDone, setBookingDone] = useState(null)
  const [formErr, setFormErr]         = useState('')
  const [pickerOpen, setPickerOpen]   = useState(false)
  const [form, setForm]               = useState({
    slot_date: '', slot_time: '', session_location: 'buyer_home', notes: '', address: '', latitude: null, longitude: null,
  })

  useEffect(() => {
    if (!listing) return
    setLoadingReviews(true)
    getListingReviews(listing.listing_id)
      .then(data => setReviews(Array.isArray(data) ? data : data.reviews ?? []))
      .catch(() => setReviews([]))
      .finally(() => setLoadingReviews(false))
  }, [listing])

  if (!listing) return null

  const priceINR = ((listing.price_paise ?? 0) / 100).toLocaleString('en-IN')
  const emoji    = CAT_EMOJI[listing.category] ?? '✨'
  const catLabel = CAT_LABEL[listing.category] ?? listing.category
  const photos   = listing.photos ?? []

  async function handleBook() {
    if (!form.slot_date || !form.slot_time) {
      setFormErr('Please enter date and time.')
      return
    }
    if (form.session_location === 'buyer_home' && !form.address.trim()) {
      setFormErr('Please enter your address — the seller needs to know where to come.')
      return
    }
    setFormErr('')
    setSubmitting(true)
    try {
      const result = await createBooking({
        listing_id:       listing.listing_id,
        buyer_id:         userId,
        seller_id:        listing.seller_id,
        slot_date:        form.slot_date,
        slot_time:        form.slot_time + ':00',
        duration_minutes: listing.duration_minutes,
        price_paise:      listing.price_paise,
        session_location: form.session_location,
        instant:          false,
        notes:            form.notes,
        address:          form.address.trim(),
        latitude:         form.latitude,
        longitude:        form.longitude,
      })
      setBookingDone(result.booking_id ?? result.id ?? 'created')
      setModalOpen(false)
    } catch (e) {
      setFormErr(e.detail ?? 'Booking failed.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AppShell userId={userId} userRole={userRole} activeScreen="search" onNavigate={onNavigate} onLogout={onLogout}>
      <div className="page-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button className="btn-ghost" onClick={onBack}>← Back</button>
          <div style={{ fontWeight: 700, fontSize: 18, color: '#111827' }}>{listing.title}</div>
        </div>
      </div>

      <div className="page-body">
        {/* Hero — full width banner */}
        <div style={{
          background: 'linear-gradient(135deg, #ede9fe 0%, #ddd6fe 100%)',
          borderRadius: 20, padding: '48px 40px', marginBottom: 32,
          display: 'flex', alignItems: 'center', gap: 40,
        }}>
          <div style={{ fontSize: 100, lineHeight: 1, flexShrink: 0 }}>{emoji}</div>
          <div style={{ flex: 1 }}>
            <h1 style={{ fontSize: 28, fontWeight: 800, color: '#1a1049', margin: '0 0 10px' }}>{listing.title}</h1>
            <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 14 }}>
              <span className="cat-badge" style={{ fontSize: 13, padding: '5px 14px' }}>{catLabel}</span>
              {listing.status && <span className={'status-badge ' + listing.status} style={{ fontSize: 13, padding: '5px 14px' }}>{listing.status}</span>}
            </div>
            <div style={{ display: 'flex', gap: 24, flexWrap: 'wrap', fontSize: 14, color: '#5b21b6', fontWeight: 500 }}>
              {listing.city && <span>🏙 {listing.city}</span>}
              <span>⏱ {formatDuration(listing.duration_minutes)}</span>
              {listing.avg_rating > 0 && <span>⭐ {listing.avg_rating?.toFixed(1)} ({listing.review_count} reviews)</span>}
            </div>
          </div>
          <div style={{ textAlign: 'right', flexShrink: 0 }}>
            <div style={{ fontSize: 40, fontWeight: 800, color: '#6d28d9' }}>₹{priceINR}</div>
            <div style={{ fontSize: 13, color: '#7c3aed' }}>per session</div>
          </div>
        </div>

        {/* Two-column: content + sidebar */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: 28, alignItems: 'start' }}>
          {/* LEFT */}
          <div>
            <h2 style={{ fontSize: 18, fontWeight: 700, color: '#111827', marginBottom: 12 }}>About this session</h2>
            {listing.description && (
              <p style={{ color: '#4b5563', lineHeight: 1.7, marginBottom: 24 }}>{listing.description}</p>
            )}

            {/* Details */}
            <div style={{ marginBottom: 24 }}>
              {[
                ['⏱', 'Duration', formatDuration(listing.duration_minutes)],
                ['📍', 'Location type', listing.location_type?.replace(/_/g, ' ')],
                ['🏙', 'City', listing.city],
                ['🗣', 'Languages', Array.isArray(listing.languages) ? listing.languages.join(', ') : listing.languages],
              ].filter(([,, v]) => v).map(([icon, label, value]) => (
                <div key={label} style={{ display: 'flex', gap: 12, padding: '10px 0', borderBottom: '1px solid #f3f4f6' }}>
                  <span style={{ fontSize: 18 }}>{icon}</span>
                  <div>
                    <div style={{ fontSize: 12, color: '#9ca3af', marginBottom: 2 }}>{label}</div>
                    <div style={{ fontSize: 14, color: '#111827', fontWeight: 500 }}>{value}</div>
                  </div>
                </div>
              ))}
            </div>

            {/* Photos */}
            {photos.length > 0 && (
              <div style={{ marginBottom: 28 }}>
                <h3 style={{ fontSize: 15, fontWeight: 600, color: '#374151', marginBottom: 12 }}>Photos</h3>
                <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                  {photos.slice(0, 5).map((url, i) => (
                    <img key={i} src={url} alt={`photo-${i}`} style={{ width: 120, height: 80, objectFit: 'cover', borderRadius: 10 }} />
                  ))}
                </div>
              </div>
            )}

            {/* Reviews */}
            <h3 style={{ fontSize: 16, fontWeight: 700, color: '#111827', marginBottom: 14 }}>Reviews</h3>
            {loadingReviews ? (
              <div style={{ color: '#6b7280', fontSize: 14 }}>Loading reviews…</div>
            ) : reviews.length === 0 ? (
              <div style={{ color: '#9ca3af', fontSize: 14 }}>No reviews yet.</div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                {reviews.map((r, i) => (
                  <div key={i} style={{ background: '#fff', border: '1px solid #e5e7eb', borderRadius: 12, padding: '14px 18px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                      <div style={{ width: 28, height: 28, borderRadius: '50%', background: '#6d28d9', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 12, fontWeight: 700 }}>
                        {(r.reviewer_id ?? 'U')[0].toUpperCase()}
                      </div>
                      <Stars value={r.rating} />
                      <span style={{ fontSize: 12, color: '#9ca3af' }}>{(r.reviewer_id ?? '').slice(0, 12)}…</span>
                    </div>
                    {r.text && <p style={{ margin: 0, color: '#374151', fontSize: 14 }}>{r.text}</p>}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* RIGHT sticky card */}
          <div style={{ position: 'sticky', top: 20 }}>
            <div className="form-card" style={{ borderRadius: 16 }}>
              <div style={{ fontSize: 13, fontWeight: 700, color: '#6b7280', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 16 }}>Session Details</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 24 }}>
                {[
                  ['⏱', 'Duration', formatDuration(listing.duration_minutes)],
                  ['🏙', 'City', listing.city],
                  ['📍', 'Location', listing.location_type?.replace(/_/g, ' ')],
                  ['🗣', 'Languages', Array.isArray(listing.languages) ? listing.languages.join(', ') : listing.languages],
                ].filter(([,,v]) => v).map(([icon, label, value]) => (
                  <div key={label} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13, padding: '8px 0', borderBottom: '1px solid #f3f4f6' }}>
                    <span style={{ color: '#6b7280' }}>{icon} {label}</span>
                    <span style={{ fontWeight: 600, color: '#111827' }}>{value}</span>
                  </div>
                ))}
              </div>

              <div style={{ background: '#f5f3ff', borderRadius: 12, padding: '14px 16px', marginBottom: 20, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: 13, color: '#7c3aed', fontWeight: 600 }}>Total</span>
                <span style={{ fontSize: 24, fontWeight: 800, color: '#6d28d9' }}>₹{priceINR}</span>
              </div>

              {listing.avg_rating > 0 && (
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 16, fontSize: 13, color: '#4b5563' }}>
                  <Stars value={listing.avg_rating} />
                  <span>{listing.avg_rating?.toFixed(1)} · {listing.review_count ?? 0} reviews</span>
                </div>
              )}

              {bookingDone ? (
                <div className="success-card" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: 4 }}>
                  <span>✅ Booking sent!</span>
                  <span style={{ fontSize: 11, opacity: 0.75, wordBreak: 'break-all' }}>ID: {bookingDone}</span>
                </div>
              ) : (
                <button className="btn-primary" style={{ width: '100%', justifyContent: 'center', padding: '13px 20px', fontSize: 15 }} onClick={() => setModalOpen(true)}>
                  📅 Book This Session
                </button>
              )}
            </div>

            {/* Seller info card */}
            <div style={{ marginTop: 16, background: '#fff', border: '1px solid #e5e7eb', borderRadius: 14, padding: '16px 18px', display: 'flex', alignItems: 'center', gap: 12 }}>
              <div style={{ width: 40, height: 40, borderRadius: 10, background: 'linear-gradient(135deg, #6d28d9, #a78bfa)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 16, fontWeight: 700, color: '#fff', flexShrink: 0 }}>
                {(listing.seller_id ?? 'S')[0].toUpperCase()}
              </div>
              <div>
                <div style={{ fontSize: 12, color: '#9ca3af' }}>Offered by</div>
                <div style={{ fontSize: 13, fontWeight: 600, color: '#111827' }}>{listing.seller_id?.slice(0, 16)}…</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Booking Modal overlay */}
      {modalOpen && (
        <div style={{
          position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.5)', zIndex: 1000,
          display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 24,
        }}>
          <div style={{ background: '#fff', borderRadius: 20, padding: 32, width: '100%', maxWidth: 480, boxShadow: '0 20px 60px rgba(0,0,0,0.2)' }}>
            <h3 style={{ margin: '0 0 20px', fontSize: 18, fontWeight: 700, color: '#111827' }}>
              📅 Book — {listing.title}
            </h3>

            {formErr && <div style={{ background: '#fef2f2', border: '1px solid #fca5a5', color: '#dc2626', borderRadius: 10, padding: '10px 14px', marginBottom: 16, fontSize: 14 }}>{formErr}</div>}

            <div className="form-group">
              <label>Date</label>
              <input type="date" value={form.slot_date} onChange={e => setForm(f => ({ ...f, slot_date: e.target.value }))} />
            </div>
            <div className="form-group">
              <label>Time</label>
              <input type="time" value={form.slot_time} onChange={e => setForm(f => ({ ...f, slot_time: e.target.value }))} />
            </div>
            <div className="form-group">
              <label>Session Location</label>
              <select value={form.session_location} onChange={e => setForm(f => ({ ...f, session_location: e.target.value }))}>
                <option value="buyer_home">My Home</option>
                <option value="seller_location">Seller's Location</option>
                <option value="online">Online</option>
              </select>
            </div>
            {form.session_location === 'buyer_home' && (
              <div className="form-group">
                <label>Your Address *</label>
                <textarea rows={2} placeholder="Full address where the seller should come"
                  value={form.address} onChange={e => setForm(f => ({ ...f, address: e.target.value }))} />
                <div style={{ display: 'flex', gap: 8, marginTop: 8, flexWrap: 'wrap', alignItems: 'center' }}>
                  <button type="button" className="btn-ghost" style={{ fontSize: 12 }}
                    onClick={() => {
                      if (!navigator.geolocation) { setFormErr('Location is not supported by this browser.'); return }
                      navigator.geolocation.getCurrentPosition(
                        pos => setForm(f => ({ ...f, latitude: pos.coords.latitude, longitude: pos.coords.longitude })),
                        () => setFormErr('Could not read your location — please allow location access.'),
                      )
                    }}>
                    📍 Use my current location
                  </button>
                  <button type="button" className="btn-ghost" style={{ fontSize: 12 }} onClick={() => setPickerOpen(true)}>
                    🗺 Choose on map
                  </button>
                  {form.latitude != null && (
                    <span style={{ fontSize: 12, color: '#047857', fontWeight: 600 }}>
                      ✅ Pinned ({form.latitude.toFixed(4)}, {form.longitude.toFixed(4)})
                    </span>
                  )}
                </div>
              </div>
            )}
            {form.session_location === 'seller_location' && listing.address && (
              <div style={{
                background: '#f5f3ff', border: '1px solid #ddd6fe', borderRadius: 10,
                padding: '10px 14px', fontSize: 13, color: '#4c1d95', marginBottom: 16,
              }}>
                📍 Session at the seller's location: <strong>{listing.address}</strong>
                {' '}
                <a
                  href={`https://www.google.com/maps/dir/?api=1&destination=${listing.latitude != null ? `${listing.latitude},${listing.longitude}` : encodeURIComponent(listing.address)}`}
                  target="_blank" rel="noopener noreferrer"
                  style={{ color: '#6d28d9', fontWeight: 700, whiteSpace: 'nowrap' }}
                >
                  🧭 Navigate
                </a>
              </div>
            )}
            <div className="form-group">
              <label>Notes (optional)</label>
              <textarea rows={3} placeholder="Any special requests…" value={form.notes} onChange={e => setForm(f => ({ ...f, notes: e.target.value }))} />
            </div>

            <div style={{ display: 'flex', gap: 10, marginTop: 8 }}>
              <button className="btn-primary" style={{ flex: 1 }} onClick={handleBook} disabled={submitting}>
                {submitting ? 'Booking…' : 'Confirm Booking'}
              </button>
              <button className="btn-ghost" onClick={() => setModalOpen(false)} disabled={submitting}>Cancel</button>
            </div>
          </div>
        </div>
      )}
      <LocationPicker
        open={pickerOpen}
        initial={form.latitude != null ? { lat: form.latitude, lng: form.longitude } : null}
        onSelect={p => setForm(f => ({ ...f, latitude: p.lat, longitude: p.lng }))}
        onClose={() => setPickerOpen(false)}
      />
    </AppShell>
  )
}
