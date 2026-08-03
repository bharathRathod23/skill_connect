import { useState, useEffect } from 'react'
import { message as antMessage } from 'antd'
import AppShell from '../components/AppShell'
import { getUserBookings, respondToBooking, initiatePayment, confirmPayment } from '../api'
import { formatDuration } from '../utils/duration'

const CAT_EMOJI = {
  cooking: '🍳', fitness: '💪', beauty_salon: '💅', music_dance: '🎵',
  academic_tutoring: '📚', photography: '📷', craft_hobby: '🎨', other: '✨',
}

const STATUS_LABEL = {
  pending_approval: 'Pending',
  confirmed:        'Confirmed',
  completed:        'Completed',
  cancelled:        'Cancelled',
  rejected:         'Rejected',
}

const STATUS_CSS = {
  pending_approval: 'pending',
  confirmed:        'confirmed',
  completed:        'completed',
  cancelled:        'cancelled',
  rejected:         'cancelled',
}

const TABS = [
  { key: 'all',              label: 'All' },
  { key: 'pending_approval', label: 'Pending' },
  { key: 'confirmed',        label: 'Confirmed' },
  { key: 'completed',        label: 'Completed' },
  { key: 'cancelled',        label: 'Cancelled' },
]

function DetailRow({ label, children }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', gap: 16, padding: '10px 0', borderBottom: '1px solid #f3f4f6' }}>
      <span style={{ fontSize: 13, color: '#6b7280', flexShrink: 0 }}>{label}</span>
      <span style={{ fontSize: 14, color: '#111827', fontWeight: 600, textAlign: 'right', wordBreak: 'break-all' }}>{children}</span>
    </div>
  )
}

export default function MyBookings({ userId, userRole, onOpenChat, onNavigate, onLogout }) {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading]   = useState(true)
  const [tab, setTab]           = useState('all')
  const [acting, setActing]     = useState({})
  const [detail, setDetail]     = useState(null)  // booking shown in the detail card

  useEffect(() => {
    if (!userId) return
    load()
  }, [userId])

  async function load() {
    setLoading(true)
    try {
      const data = await getUserBookings(userId)
      setBookings(Array.isArray(data) ? data : data.bookings ?? [])
    } catch {
      setBookings([])
    } finally {
      setLoading(false)
    }
  }

  async function handleRespond(bookingId, action) {
    setActing(a => ({ ...a, [bookingId]: action }))
    try {
      await respondToBooking(bookingId, action)
      antMessage.success(`Booking ${action === 'approve' ? 'approved' : 'declined'}.`)
      load()
    } catch (e) {
      antMessage.error(e.detail ?? 'Action failed.')
    } finally {
      setActing(a => ({ ...a, [bookingId]: null }))
    }
  }

  async function handlePay(booking) {
    setActing(a => ({ ...a, [booking.booking_id]: 'pay' }))
    try {
      const payment = await initiatePayment(booking, 'upi')
      await confirmPayment(payment.payment_id ?? payment.id)
      antMessage.success('Payment successful!')
      load()
    } catch (e) {
      antMessage.error(e.detail ?? 'Payment failed.')
    } finally {
      setActing(a => ({ ...a, [booking.booking_id]: null }))
    }
  }

  const filtered = tab === 'all' ? bookings : bookings.filter(b => b.status === tab)

  // Two sides of the marketplace, shown as separate sections:
  // incoming = requests on listings you own; hires = sessions you booked.
  const incoming = filtered.filter(b => b.seller_id === userId)
  const hires    = filtered.filter(b => b.seller_id !== userId)

  const total     = bookings.length
  const confirmed = bookings.filter(b => b.status === 'confirmed').length
  const pending   = bookings.filter(b => b.status === 'pending_approval').length
  const completed = bookings.filter(b => b.status === 'completed').length

  return (
    <AppShell userId={userId} userRole={userRole} activeScreen="my-bookings" onNavigate={onNavigate} onLogout={onLogout}>
      <div className="page-header">
        <div>
          <div style={{ fontWeight: 700, fontSize: 20, color: '#111827' }}>My Bookings</div>
          <div style={{ fontSize: 13, color: '#6b7280', marginTop: 2 }}>Your upcoming and past sessions</div>
        </div>
      </div>

      <div className="page-body">
        {/* Stats */}
        <div className="stats-row">
          <div className="stat-tile">
            <div className="stat-tile-icon purple">📅</div>
            <div className="stat-tile-val">{total}</div>
            <div className="stat-tile-label">Total</div>
          </div>
          <div className="stat-tile">
            <div className="stat-tile-icon green">✅</div>
            <div className="stat-tile-val">{confirmed}</div>
            <div className="stat-tile-label">Confirmed</div>
          </div>
          <div className="stat-tile">
            <div className="stat-tile-icon amber">⏳</div>
            <div className="stat-tile-val">{pending}</div>
            <div className="stat-tile-label">Pending</div>
          </div>
          <div className="stat-tile">
            <div className="stat-tile-icon blue">🏁</div>
            <div className="stat-tile-val">{completed}</div>
            <div className="stat-tile-label">Completed</div>
          </div>
        </div>

        {/* Tabs */}
        <div style={{ display: 'flex', gap: 8, marginBottom: 24, flexWrap: 'wrap' }}>
          {TABS.map(t => (
            <button
              key={t.key}
              className={tab === t.key ? 'btn-primary' : 'btn-ghost'}
              style={{ fontSize: 13, padding: '6px 16px' }}
              onClick={() => setTab(t.key)}
            >
              {t.label}
            </button>
          ))}
        </div>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '80px 0', color: '#6b7280' }}>Loading…</div>
        ) : filtered.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">📅</div>
            <div className="empty-state-title">No bookings found</div>
            <div className="empty-state-desc">Your booking requests will appear here.</div>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 32, width: '100%' }}>
            {[
              { key: 'incoming', icon: '🛠', name: 'My Services', hint: 'Bookings on your listings — you’re the seller', items: incoming },
              { key: 'hires',    icon: '🛒', name: 'My Hires',          hint: 'Sessions you booked with other sellers',        items: hires },
            ].filter(s => s.items.length > 0).map(section => (
              <section key={section.key}>
                <div style={{ display: 'flex', alignItems: 'baseline', gap: 10, marginBottom: 12, flexWrap: 'wrap' }}>
                  <span style={{ fontSize: 16, fontWeight: 800, color: '#111827' }}>{section.icon} {section.name}</span>
                  <span style={{
                    fontSize: 12, fontWeight: 700, color: '#6d28d9', background: '#ede9fe',
                    borderRadius: 999, padding: '1px 9px',
                  }}>{section.items.length}</span>
                  <span style={{ fontSize: 12, color: '#9ca3af' }}>{section.hint}</span>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12, width: '100%' }}>
                  {section.items.map(booking => {
              const priceINR  = ((booking.price_paise ?? 0) / 100).toLocaleString('en-IN')
              const isActing  = acting[booking.booking_id]
              const statusCss = STATUS_CSS[booking.status] ?? 'pending'
              const loc       = booking.session_location?.replace(/_/g, ' ')
              // Per-booking relationship — a user can be seller on one
              // booking and buyer on another, regardless of current role.
              const mineAsSeller = booking.seller_id === userId
              return (
                <div key={booking.booking_id} onClick={() => setDetail(booking)} style={{
                  background: '#fff', border: '1px solid #e5e7eb', borderRadius: 16,
                  width: '100%', boxSizing: 'border-box', overflow: 'hidden',
                  boxShadow: '0 1px 4px rgba(0,0,0,0.04)',
                  transition: 'box-shadow 0.15s, border-color 0.15s',
                  cursor: 'pointer',
                }}
                  onMouseEnter={e => { e.currentTarget.style.boxShadow='0 4px 16px rgba(109,40,217,0.1)'; e.currentTarget.style.borderColor='#c4b5fd' }}
                  onMouseLeave={e => { e.currentTarget.style.boxShadow='0 1px 4px rgba(0,0,0,0.04)'; e.currentTarget.style.borderColor='#e5e7eb' }}
                >
                  {/* Top strip by status */}
                  <div style={{
                    height: 4, width: '100%',
                    background: statusCss === 'confirmed' ? '#10b981'
                              : statusCss === 'pending'   ? '#f59e0b'
                              : statusCss === 'completed' ? '#3b82f6'
                              : '#e5e7eb',
                  }} />

                  <div style={{ display: 'flex', alignItems: 'center', gap: 20, padding: '18px 24px' }}>
                    {/* Icon */}
                    <div style={{
                      width: 52, height: 52, borderRadius: 14, flexShrink: 0,
                      background: statusCss === 'confirmed' ? '#d1fae5'
                                : statusCss === 'pending'   ? '#fef3c7'
                                : statusCss === 'completed' ? '#dbeafe'
                                : '#f3f4f6',
                      display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 24,
                    }}>
                      {statusCss === 'confirmed' ? '✅' : statusCss === 'pending' ? '⏳' : statusCss === 'completed' ? '🏁' : '❌'}
                    </div>

                    {/* Body */}
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6, flexWrap: 'wrap' }}>
                        <span style={{ fontSize: 15, fontWeight: 700, color: '#111827' }}>
                          {CAT_EMOJI[booking.listing_category] ?? '✨'}{' '}
                          {booking.listing_title ?? (mineAsSeller ? 'Request for your listing' : 'Your booking')}
                        </span>
                        <span className={'booking-status ' + statusCss}>{STATUS_LABEL[booking.status] ?? booking.status}</span>
                        <span style={{
                          fontSize: 11, fontWeight: 600, padding: '2px 8px', borderRadius: 999,
                          background: mineAsSeller ? '#fffbeb' : '#eff6ff',
                          color: mineAsSeller ? '#b45309' : '#1d4ed8',
                          border: `1px solid ${mineAsSeller ? '#fde68a' : '#bfdbfe'}`,
                        }}>
                          {mineAsSeller ? "🛠 You're the seller" : '🛒 You booked'}
                        </span>
                      </div>
                      <div style={{ fontSize: 12, color: '#374151', marginBottom: 4 }}>
                        👤 <strong>{mineAsSeller ? 'Buyer' : 'Seller'}:</strong>{' '}
                        <span style={{ fontWeight: 600 }}>{(mineAsSeller ? booking.buyer_phone : booking.seller_phone) ?? '—'}</span>
                      </div>
                      <div style={{ display: 'flex', gap: 20, fontSize: 13, color: '#6b7280', flexWrap: 'wrap' }}>
                        <span>📅 {booking.slot_date}</span>
                        <span>⏰ {booking.slot_time?.slice(0, 5)}</span>
                        {loc && <span>📍 {loc}</span>}
                        <span style={{ color: '#6d28d9', fontWeight: 600 }}>💰 ₹{priceINR}</span>
                      </div>
                      <div style={{ marginTop: 4, fontSize: 11, color: '#d1d5db' }}>
                        ID: {booking.booking_id?.slice(0, 20)}…
                      </div>
                    </div>

                    {/* Actions (clicks here must not open the detail card) */}
                    <div onClick={e => e.stopPropagation()}
                      style={{ display: 'flex', gap: 8, flexShrink: 0, flexWrap: 'wrap', justifyContent: 'flex-end' }}>
                      {mineAsSeller && booking.status === 'pending_approval' && (
                        <>
                          <button className="btn-primary" style={{ fontSize: 13 }}
                            disabled={!!isActing} onClick={() => handleRespond(booking.booking_id, 'approve')}>
                            {isActing === 'approve' ? 'Approving…' : '✓ Approve'}
                          </button>
                          <button className="btn-ghost" style={{ fontSize: 13, color: '#ef4444', borderColor: '#fca5a5' }}
                            disabled={!!isActing} onClick={() => handleRespond(booking.booking_id, 'decline')}>
                            {isActing === 'decline' ? 'Declining…' : '✕ Decline'}
                          </button>
                        </>
                      )}
                      {booking.status === 'confirmed' && (
                        <button className="btn-outline" style={{ fontSize: 13 }} onClick={() => onOpenChat(booking)}>
                          💬 Chat
                        </button>
                      )}
                      {!mineAsSeller && booking.status === 'confirmed' && (
                        <button className="btn-ghost" style={{ fontSize: 13 }}
                          onClick={() => handlePay(booking)} disabled={isActing === 'pay'}>
                          {isActing === 'pay' ? 'Paying…' : '💳 Pay'}
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              )
                  })}
                </div>
              </section>
            ))}
          </div>
        )}
      </div>

      {/* Booking detail card */}
      {detail && (() => {
        const mineAsSeller = detail.seller_id === userId
        const counterpartLabel = mineAsSeller ? 'Booked by' : 'Seller'
        const counterpartPhone = mineAsSeller ? detail.buyer_phone : detail.seller_phone
        const isActing = acting[detail.booking_id]
        return (
          <div onClick={() => setDetail(null)} style={{
            position: 'fixed', inset: 0, background: 'rgba(17,24,39,0.55)',
            display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000, padding: 20,
          }}>
            <div onClick={e => e.stopPropagation()} style={{
              background: '#fff', borderRadius: 20, padding: '28px 32px',
              width: '100%', maxWidth: 480, boxShadow: '0 24px 64px rgba(0,0,0,0.25)',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 4 }}>
                <div style={{ fontSize: 19, fontWeight: 800, color: '#111827' }}>
                  {CAT_EMOJI[detail.listing_category] ?? '✨'} {detail.listing_title ?? 'Booking'}
                </div>
                <button onClick={() => setDetail(null)} style={{
                  border: 'none', background: '#f3f4f6', borderRadius: 8, width: 30, height: 30,
                  cursor: 'pointer', fontSize: 14, color: '#6b7280',
                }}>✕</button>
              </div>
              <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
                <span className={'booking-status ' + (STATUS_CSS[detail.status] ?? 'pending')}>
                  {STATUS_LABEL[detail.status] ?? detail.status}
                </span>
                <span style={{
                  fontSize: 11, fontWeight: 600, padding: '2px 8px', borderRadius: 999,
                  background: mineAsSeller ? '#fffbeb' : '#eff6ff',
                  color: mineAsSeller ? '#b45309' : '#1d4ed8',
                  border: `1px solid ${mineAsSeller ? '#fde68a' : '#bfdbfe'}`,
                  alignSelf: 'center',
                }}>
                  {mineAsSeller ? "🛠 You're the seller" : '🛒 You booked'}
                </span>
              </div>

              <DetailRow label={counterpartLabel}>📱 {counterpartPhone ?? 'Unknown'}</DetailRow>
              <DetailRow label="Date">{detail.slot_date}</DetailRow>
              <DetailRow label="Time">{detail.slot_time?.slice(0, 5)} · {formatDuration(detail.duration_minutes)}</DetailRow>
              <DetailRow label="Location">{detail.session_location?.replace(/_/g, ' ')}</DetailRow>
              {detail.address && (
                <DetailRow label="Address">
                  <a
                    href={`https://www.google.com/maps/dir/?api=1&destination=${detail.latitude != null ? `${detail.latitude},${detail.longitude}` : encodeURIComponent(detail.address)}`}
                    target="_blank" rel="noopener noreferrer"
                    title="Open directions in Google Maps"
                    style={{ color: '#6d28d9', textDecoration: 'none' }}
                  >
                    📍 {detail.address}
                    <span style={{
                      display: 'inline-block', marginLeft: 8, fontSize: 11, fontWeight: 700,
                      background: '#ede9fe', color: '#6d28d9', borderRadius: 999, padding: '2px 8px',
                      verticalAlign: 'middle',
                    }}>🧭 Navigate</span>
                  </a>
                </DetailRow>
              )}
              <DetailRow label="Price">₹{((detail.price_paise ?? 0) / 100).toLocaleString('en-IN')}</DetailRow>
              {detail.notes && <DetailRow label="Notes">“{detail.notes}”</DetailRow>}
              {detail.cancellation_reason && <DetailRow label="Cancellation reason">{detail.cancellation_reason}</DetailRow>}
              <DetailRow label="Booking ID">{detail.booking_id}</DetailRow>

              <div style={{ display: 'flex', gap: 8, marginTop: 20, justifyContent: 'flex-end', flexWrap: 'wrap' }}>
                {mineAsSeller && detail.status === 'pending_approval' && (
                  <>
                    <button className="btn-primary" style={{ fontSize: 13 }} disabled={!!isActing}
                      onClick={() => { handleRespond(detail.booking_id, 'approve'); setDetail(null) }}>
                      ✓ Approve
                    </button>
                    <button className="btn-ghost" style={{ fontSize: 13, color: '#ef4444', borderColor: '#fca5a5' }}
                      disabled={!!isActing}
                      onClick={() => { handleRespond(detail.booking_id, 'decline'); setDetail(null) }}>
                      ✕ Decline
                    </button>
                  </>
                )}
                {detail.status === 'confirmed' && (
                  <button className="btn-outline" style={{ fontSize: 13 }} onClick={() => onOpenChat(detail)}>
                    💬 Chat
                  </button>
                )}
                {!mineAsSeller && detail.status === 'confirmed' && (
                  <button className="btn-ghost" style={{ fontSize: 13 }} disabled={isActing === 'pay'}
                    onClick={() => { handlePay(detail); setDetail(null) }}>
                    💳 Pay
                  </button>
                )}
              </div>
            </div>
          </div>
        )
      })()}
    </AppShell>
  )
}
