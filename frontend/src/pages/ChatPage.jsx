import { useState, useEffect, useRef, useCallback } from 'react'
import AppShell from '../components/AppShell'
import { getMessages, sendMessage } from '../api'

const STATUS_COLOR = {
  confirmed: '#10b981', pending_approval: '#f59e0b',
  completed: '#3b82f6', cancelled: '#ef4444',
}

export default function ChatPage({ booking, userId, onBack, onNavigate, onLogout, userRole }) {
  const [messages, setMessages] = useState([])
  const [loading, setLoading]   = useState(true)
  const [text, setText]         = useState('')
  const [sending, setSending]   = useState(false)
  const bottomRef               = useRef(null)
  const pollRef                 = useRef(null)

  const bookingId = booking?.booking_id

  const loadMessages = useCallback(async () => {
    if (!bookingId) return
    try {
      const data = await getMessages(bookingId)
      setMessages(Array.isArray(data) ? data : data.messages ?? [])
    } catch { /* silent */ } finally {
      setLoading(false)
    }
  }, [bookingId])

  useEffect(() => {
    loadMessages()
    pollRef.current = setInterval(loadMessages, 5000)
    return () => clearInterval(pollRef.current)
  }, [loadMessages])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function handleSend() {
    const trimmed = text.trim()
    if (!trimmed || sending) return
    setSending(true)
    setText('')
    try {
      await sendMessage(bookingId, userId, trimmed)
      await loadMessages()
    } catch { setText(trimmed) }
    finally { setSending(false) }
  }

  if (!booking) return null

  const priceINR = ((booking.price_paise ?? 0) / 100).toLocaleString('en-IN')
  const statusColor = STATUS_COLOR[booking.status] ?? '#9ca3af'

  return (
    <AppShell userId={userId} userRole={userRole} activeScreen="my-bookings" onNavigate={onNavigate} onLogout={onLogout}>
      {/* Page header */}
      <div className="page-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <button className="btn-ghost" onClick={onBack} style={{ padding: '8px 14px' }}>← Back</button>
          <div style={{ width: 1, height: 24, background: '#e5e7eb' }} />
          <div>
            <div style={{ fontWeight: 700, fontSize: 16, color: '#111827' }}>Session Chat</div>
            <div style={{ fontSize: 12, color: '#9ca3af' }}>
              {booking.slot_date} · {booking.slot_time?.slice(0, 5)}
            </div>
          </div>
        </div>
        <div style={{
          padding: '5px 14px', borderRadius: 20, fontSize: 12, fontWeight: 700,
          background: statusColor + '20', color: statusColor, textTransform: 'capitalize',
        }}>
          {booking.status?.replace(/_/g, ' ')}
        </div>
      </div>

      {/* Full-width two-panel chat shell */}
      <div className="chat-shell">

        {/* LEFT: message thread */}
        <div className="chat-thread">
          <div className="chat-messages">
            {loading ? (
              <div style={{ textAlign: 'center', padding: '60px 0', color: '#9ca3af' }}>
                <div style={{ fontSize: 32, marginBottom: 8 }}>💬</div>
                Loading messages…
              </div>
            ) : messages.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '80px 0', color: '#9ca3af' }}>
                <div style={{ fontSize: 48, marginBottom: 12 }}>👋</div>
                <div style={{ fontSize: 16, fontWeight: 600, color: '#374151', marginBottom: 6 }}>No messages yet</div>
                <div style={{ fontSize: 14 }}>Start the conversation with your {userRole === 'seller' ? 'buyer' : 'seller'}!</div>
              </div>
            ) : (
              messages.map((msg, i) => {
                const isOwn    = msg.sender_id === userId
                const isSystem = msg.is_system || msg.sender_id === 'system'
                if (isSystem) return (
                  <div key={i} className="chat-bubble-wrap system">
                    <div className="chat-bubble system">{msg.text}</div>
                  </div>
                )
                return (
                  <div key={i} className={'chat-bubble-wrap ' + (isOwn ? 'own' : 'other')}>
                    {!isOwn && (
                      <div style={{
                        width: 30, height: 30, borderRadius: '50%', flexShrink: 0,
                        background: '#6d28d9', color: '#fff', fontSize: 12, fontWeight: 700,
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        marginRight: 8, alignSelf: 'flex-end',
                      }}>
                        {(msg.sender_id ?? 'U')[0].toUpperCase()}
                      </div>
                    )}
                    <div className={'chat-bubble ' + (isOwn ? 'own' : 'other')}>
                      {msg.text}
                      {msg.sent_at && (
                        <div className="chat-time">
                          {new Date(msg.sent_at).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
                        </div>
                      )}
                    </div>
                  </div>
                )
              })
            )}
            <div ref={bottomRef} />
          </div>

          {/* Input bar — full width of thread */}
          <div className="chat-input-bar">
            <input
              className="chat-input"
              placeholder="Type a message…"
              value={text}
              onChange={e => setText(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() } }}
              disabled={sending}
            />
            <button
              className="btn-primary"
              onClick={handleSend}
              disabled={sending || !text.trim()}
              style={{ padding: '11px 24px', borderRadius: 24, fontSize: 14 }}
            >
              {sending ? '…' : '➤ Send'}
            </button>
          </div>
        </div>

        {/* RIGHT: booking info panel */}
        <div className="chat-info-panel">
          <div style={{ fontSize: 11, fontWeight: 700, color: '#9ca3af', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 16 }}>
            Booking Details
          </div>

          {/* Status badge */}
          <div style={{
            display: 'inline-flex', alignItems: 'center', gap: 6,
            padding: '6px 14px', borderRadius: 20, marginBottom: 20,
            background: statusColor + '18', color: statusColor,
            fontSize: 13, fontWeight: 700,
          }}>
            <span style={{ width: 7, height: 7, borderRadius: '50%', background: statusColor, display: 'inline-block' }} />
            {booking.status?.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
          </div>

          {/* Info rows */}
          {[
            ['📅', 'Date', booking.slot_date],
            ['⏰', 'Time', booking.slot_time?.slice(0, 5)],
            ['📍', 'Location', booking.session_location?.replace(/_/g, ' ')],
            ['💰', 'Amount', `₹${priceINR}`],
          ].filter(([,,v]) => v).map(([icon, label, value]) => (
            <div key={label} style={{ padding: '12px 0', borderBottom: '1px solid #f3f4f6' }}>
              <div style={{ fontSize: 11, color: '#9ca3af', marginBottom: 3 }}>{icon} {label}</div>
              <div style={{ fontSize: 14, fontWeight: 600, color: '#111827' }}>{value}</div>
            </div>
          ))}

          {/* Tips */}
          <div style={{ marginTop: 24, background: '#f5f3ff', borderRadius: 12, padding: '14px 16px' }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: '#6d28d9', marginBottom: 6 }}>💡 Tips</div>
            <div style={{ fontSize: 12, color: '#7c3aed', lineHeight: 1.6 }}>
              Coordinate session details here. Phone numbers are automatically masked for your privacy.
            </div>
          </div>

          <div style={{ marginTop: 16, background: '#fef3c7', borderRadius: 12, padding: '14px 16px' }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: '#92400e', marginBottom: 4 }}>⚠️ Safety</div>
            <div style={{ fontSize: 12, color: '#78350f', lineHeight: 1.6 }}>
              Keep all communication within the app. Report any inappropriate behaviour.
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  )
}
