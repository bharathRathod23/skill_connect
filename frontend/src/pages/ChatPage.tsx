import { useState, useEffect, useRef } from 'react'
import { useParams, useLocation, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ArrowLeft, Send } from 'lucide-react'
import { getMessages, sendMessage } from '../api'
import AppShell from '../components/AppShell'
import { useAppSelector } from '../store'
import type { Booking, Message } from '../types'

export default function ChatPage() {
  const { id }     = useParams<{ id: string }>()
  const location   = useLocation()
  const navigate   = useNavigate()
  const queryClient = useQueryClient()
  const { userId } = useAppSelector(s => s.auth)

  const booking: Booking = (location.state as { booking?: Booking })?.booking!
  const bottomRef = useRef<HTMLDivElement>(null)
  const [text, setText] = useState('')

  const { data: rawMessages } = useQuery({
    queryKey: ['chat', id],
    queryFn:  () => getMessages(id!),
    enabled:  !!id,
    refetchInterval: 5000,
  })
  const messages: Message[] = Array.isArray(rawMessages) ? rawMessages : []

  const sendMutation = useMutation({
    mutationFn: () => sendMessage(id!, userId!, text.trim()),
    onSuccess: () => {
      setText('')
      queryClient.invalidateQueries({ queryKey: ['chat', id] })
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Failed to send.'),
  })

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  function handleSend(e: React.FormEvent) {
    e.preventDefault()
    if (!text.trim()) return
    sendMutation.mutate()
  }

  return (
    <AppShell>
      {/* Header */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-4 md:px-8 h-14 flex items-center gap-3">
        <button onClick={() => navigate('/my-bookings')} className="p-2 rounded-xl hover:bg-gray-100 text-gray-500 transition-colors">
          <ArrowLeft size={18} />
        </button>
        <div className="flex-1 min-w-0">
          <p className="font-bold text-gray-900 text-sm truncate">{booking?.listing_title ?? 'Chat'}</p>
          <p className="text-xs text-gray-400">📅 {booking?.slot_date} · ⏰ {booking?.slot_time?.slice(0, 5)}</p>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden" style={{ height: 'calc(100vh - 3.5rem - 4rem)' }}>
        {/* Messages */}
        <div className="flex-1 flex flex-col overflow-hidden">
          <div className="flex-1 overflow-y-auto px-4 md:px-8 py-4 space-y-3">
            {messages.length === 0 ? (
              <div className="text-center py-12 text-gray-400">
                <div className="text-4xl mb-2">💬</div>
                <p className="text-sm">No messages yet. Start the conversation!</p>
              </div>
            ) : (
              messages.map((msg, i) => {
                const isMe = msg.sender_id === userId
                return (
                  <div key={msg.message_id ?? i} className={`flex ${isMe ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[75%] px-4 py-2.5 rounded-2xl text-sm ${
                      isMe
                        ? 'bg-brand-700 text-white rounded-br-md'
                        : 'bg-white border border-gray-100 text-gray-800 rounded-bl-md shadow-sm'
                    }`}>
                      <p>{msg.text}</p>
                      {msg.sent_at && (
                        <p className={`text-[10px] mt-1 ${isMe ? 'text-brand-200' : 'text-gray-400'}`}>
                          {new Date(msg.sent_at).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
                        </p>
                      )}
                    </div>
                  </div>
                )
              })
            )}
            <div ref={bottomRef} />
          </div>

          {/* Input */}
          <form onSubmit={handleSend} className="px-4 md:px-8 py-3 border-t border-gray-100 bg-white">
            <div className="flex gap-2 items-center">
              <input
                type="text"
                value={text}
                onChange={e => setText(e.target.value)}
                placeholder="Type a message…"
                className="flex-1 px-4 py-3 text-sm bg-gray-50 border border-gray-200 rounded-2xl outline-none focus:border-brand-400 transition-all"
              />
              <button
                type="submit"
                disabled={!text.trim() || sendMutation.isPending}
                className="w-11 h-11 flex items-center justify-center bg-brand-700 hover:bg-brand-800 text-white rounded-2xl transition-all disabled:opacity-50"
              >
                <Send size={16} />
              </button>
            </div>
          </form>
        </div>

        {/* Desktop info panel */}
        {booking && (
          <div className="hidden lg:flex w-72 flex-col border-l border-gray-100 bg-white px-5 py-5">
            <p className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4">Booking Info</p>
            {[
              ['📋', 'Service', booking.listing_title ?? '—'],
              ['📅', 'Date', booking.slot_date],
              ['⏰', 'Time', booking.slot_time?.slice(0, 5)],
              ['📍', 'Location', booking.session_location?.replace(/_/g, ' ')],
              ['💰', 'Amount', `₹${((booking.price_paise ?? 0) / 100).toLocaleString('en-IN')}`],
            ].filter(([,, v]) => v).map(([icon, label, value]) => (
              <div key={String(label)} className="py-2.5 border-b border-gray-50 last:border-0">
                <p className="text-xs text-gray-400 mb-0.5">{icon} {label}</p>
                <p className="text-sm font-semibold text-gray-800 capitalize">{value}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  )
}
