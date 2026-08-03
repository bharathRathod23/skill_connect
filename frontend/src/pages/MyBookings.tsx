import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { X, MessageCircle, CreditCard, Check } from 'lucide-react'
import { getUserBookings, respondToBooking, initiatePayment, confirmPayment } from '../api'
import { formatDuration } from '../utils/duration'
import AppShell from '../components/AppShell'
import { useAppSelector } from '../store'
import type { Booking } from '../types'

const CAT_EMOJI: Record<string, string> = {
  cooking: '🍳', fitness: '💪', beauty_salon: '💅', music_dance: '🎵',
  academic_tutoring: '📚', photography: '📷', craft_hobby: '🎨', other: '✨',
}
const STATUS_LABEL: Record<string, string> = {
  pending_approval: 'Pending', confirmed: 'Confirmed',
  completed: 'Completed', cancelled: 'Cancelled', rejected: 'Rejected',
}
const STATUS_COLOR: Record<string, string> = {
  pending_approval: 'bg-amber-100 text-amber-700',
  confirmed:        'bg-green-100 text-green-700',
  completed:        'bg-blue-100 text-blue-700',
  cancelled:        'bg-red-100 text-red-600',
  rejected:         'bg-red-100 text-red-600',
}
const TABS = [
  { key: 'all',              label: 'All' },
  { key: 'pending_approval', label: 'Pending' },
  { key: 'confirmed',        label: 'Confirmed' },
  { key: 'completed',        label: 'Completed' },
  { key: 'cancelled',        label: 'Cancelled' },
]

export default function MyBookings() {
  const navigate      = useNavigate()
  const queryClient   = useQueryClient()
  const { userId }    = useAppSelector(s => s.auth)
  const [tab, setTab] = useState('all')
  const [detail, setDetail] = useState<Booking | null>(null)

  const { data: rawBookings, isLoading } = useQuery({
    queryKey: ['bookings', userId],
    queryFn:  () => getUserBookings(userId!),
    enabled:  !!userId,
  })
  const bookings: Booking[] = Array.isArray(rawBookings) ? rawBookings : []

  const respondMutation = useMutation({
    mutationFn: ({ id, action }: { id: string; action: 'approve' | 'decline' }) =>
      respondToBooking(id, action),
    onSuccess: (_, { action }) => {
      toast.success(`Booking ${action === 'approve' ? 'approved ✅' : 'declined'}.`)
      queryClient.invalidateQueries({ queryKey: ['bookings', userId] })
      setDetail(null)
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Action failed.'),
  })

  const payMutation = useMutation({
    mutationFn: async (booking: Booking) => {
      const payment = await initiatePayment(booking, 'upi')
      await confirmPayment(payment.payment_id)
    },
    onSuccess: () => {
      toast.success('Payment successful! 🎉')
      queryClient.invalidateQueries({ queryKey: ['bookings', userId] })
      setDetail(null)
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Payment failed.'),
  })

  const filtered  = tab === 'all' ? bookings : bookings.filter(b => b.status === tab)
  const incoming  = filtered.filter(b => b.seller_id === userId)
  const hires     = filtered.filter(b => b.seller_id !== userId)

  const totalCount     = bookings.length
  const confirmedCount = bookings.filter(b => b.status === 'confirmed').length
  const pendingCount   = bookings.filter(b => b.status === 'pending_approval').length
  const completedCount = bookings.filter(b => b.status === 'completed').length

  return (
    <AppShell>
      {/* Header */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-6 md:px-8 h-14 flex items-center">
        <div>
          <span className="font-bold text-gray-900 text-base">My Bookings</span>
          <span className="ml-2 text-xs text-gray-400">Your upcoming and past sessions</span>
        </div>
      </div>

      <div className="px-4 md:px-8 py-6">

        {/* Stats */}
        <div className="grid grid-cols-4 gap-3 mb-6">
          {[
            { label: 'Total', value: totalCount, cls: 'bg-brand-50 text-brand-700' },
            { label: 'Confirmed', value: confirmedCount, cls: 'bg-green-50 text-green-700' },
            { label: 'Pending', value: pendingCount, cls: 'bg-amber-50 text-amber-700' },
            { label: 'Completed', value: completedCount, cls: 'bg-blue-50 text-blue-700' },
          ].map(s => (
            <div key={s.label} className={`${s.cls} rounded-2xl p-3 md:p-4`}>
              <div className="text-xl md:text-2xl font-extrabold">{s.value}</div>
              <div className="text-xs font-medium mt-0.5 opacity-75">{s.label}</div>
            </div>
          ))}
        </div>

        {/* Tabs */}
        <div className="flex gap-2 mb-5 overflow-x-auto scrollbar-hide pb-1">
          {TABS.map(t => (
            <button key={t.key} onClick={() => setTab(t.key)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold whitespace-nowrap transition-all ${
                tab === t.key ? 'bg-brand-700 text-white' : 'bg-white border border-gray-200 text-gray-600 hover:border-gray-300'
              }`}>
              {t.label}
            </button>
          ))}
        </div>

        {isLoading ? (
          <div className="space-y-3">
            {[1, 2, 3].map(i => (
              <div key={i} className="bg-white rounded-2xl border border-gray-100 p-4 shadow-card">
                <div className="skeleton h-16 rounded-xl" />
              </div>
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-16 bg-white rounded-2xl border border-gray-100 shadow-card">
            <div className="text-4xl mb-3">📅</div>
            <h3 className="font-bold text-gray-900 mb-1">No bookings found</h3>
            <p className="text-sm text-gray-400">Your booking requests will appear here.</p>
          </div>
        ) : (
          <div className="space-y-6">
            {[
              { key: 'incoming', icon: '🛠', name: 'My Services', hint: "Bookings on your listings — you're the seller", items: incoming },
              { key: 'hires',    icon: '🛒', name: 'My Hires',    hint: 'Sessions you booked with other sellers',    items: hires },
            ].filter(s => s.items.length > 0).map(section => (
              <section key={section.key}>
                <div className="flex items-center gap-2 mb-3 flex-wrap">
                  <span className="text-sm font-bold text-gray-900">{section.icon} {section.name}</span>
                  <span className="text-xs font-semibold text-brand-700 bg-brand-100 px-2.5 py-0.5 rounded-full">{section.items.length}</span>
                  <span className="text-xs text-gray-400">{section.hint}</span>
                </div>
                <div className="space-y-3">
                  {section.items.map(booking => {
                    const priceINR  = ((booking.price_paise ?? 0) / 100).toLocaleString('en-IN')
                    const isSeller  = booking.seller_id === userId
                    const statusCls = STATUS_COLOR[booking.status] ?? STATUS_COLOR.pending_approval
                    return (
                      <div key={booking.booking_id}
                        onClick={() => setDetail(booking)}
                        className="bg-white rounded-2xl border border-gray-100 shadow-card hover:shadow-card-purple hover:-translate-y-0.5 transition-all duration-200 cursor-pointer overflow-hidden">
                        {/* Status stripe */}
                        <div className={`h-1 w-full ${
                          booking.status === 'confirmed'        ? 'bg-green-400' :
                          booking.status === 'pending_approval' ? 'bg-amber-400' :
                          booking.status === 'completed'        ? 'bg-blue-400'  : 'bg-gray-200'
                        }`} />

                        <div className="flex items-center gap-4 px-4 py-3.5">
                          {/* Icon */}
                          <div className={`w-12 h-12 rounded-2xl flex items-center justify-center text-xl flex-shrink-0 ${
                            booking.status === 'confirmed' ? 'bg-green-100' : booking.status === 'pending_approval' ? 'bg-amber-100' : booking.status === 'completed' ? 'bg-blue-100' : 'bg-gray-100'
                          }`}>
                            {CAT_EMOJI[booking.listing_category ?? ''] ?? '✨'}
                          </div>

                          {/* Content */}
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2 mb-1 flex-wrap">
                              <span className="text-sm font-bold text-gray-900 truncate">
                                {booking.listing_title ?? (isSeller ? 'Request for your listing' : 'Your booking')}
                              </span>
                              <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${statusCls}`}>
                                {STATUS_LABEL[booking.status] ?? booking.status}
                              </span>
                              <span className={`text-xs font-semibold px-2 py-0.5 rounded-full border ${
                                isSeller ? 'bg-amber-50 text-amber-700 border-amber-200' : 'bg-blue-50 text-blue-700 border-blue-200'
                              }`}>
                                {isSeller ? '🛠 You\'re the seller' : '🛒 You booked'}
                              </span>
                            </div>
                            {/* Counterparty identity */}
                            <div className="flex items-center gap-1.5 mb-1">
                              <span className="text-xs font-semibold text-gray-600">
                                {isSeller ? '👤 Buyer:' : '👤 Seller:'}
                              </span>
                              <span className="text-xs font-bold text-gray-800 tracking-wide">
                                {(isSeller ? booking.buyer_phone : booking.seller_phone) ?? '—'}
                              </span>
                            </div>
                            <div className="flex gap-3 text-xs text-gray-400 flex-wrap">
                              <span>📅 {booking.slot_date}</span>
                              <span>⏰ {booking.slot_time?.slice(0, 5)}</span>
                              {booking.session_location && (
                                <span>📍 {booking.session_location.replace(/_/g, ' ')}</span>
                              )}
                              <span className="text-brand-600 font-semibold">₹{priceINR}</span>
                            </div>
                          </div>

                          {/* Actions */}
                          <div className="flex gap-2 flex-shrink-0" onClick={e => e.stopPropagation()}>
                            {isSeller && booking.status === 'pending_approval' && (
                              <>
                                <button
                                  onClick={() => respondMutation.mutate({ id: booking.booking_id, action: 'approve' })}
                                  disabled={respondMutation.isPending}
                                  className="p-2 rounded-xl bg-green-100 text-green-700 hover:bg-green-200 transition-colors"
                                  title="Approve"
                                ><Check size={14} /></button>
                                <button
                                  onClick={() => respondMutation.mutate({ id: booking.booking_id, action: 'decline' })}
                                  disabled={respondMutation.isPending}
                                  className="p-2 rounded-xl bg-red-100 text-red-600 hover:bg-red-200 transition-colors"
                                  title="Decline"
                                ><X size={14} /></button>
                              </>
                            )}
                            {booking.status === 'confirmed' && (
                              <button
                                onClick={() => navigate(`/bookings/${booking.booking_id}/chat`, { state: { booking } })}
                                className="p-2 rounded-xl border border-brand-200 text-brand-700 hover:bg-brand-50 transition-colors"
                                title="Chat"
                              ><MessageCircle size={14} /></button>
                            )}
                            {!isSeller && booking.status === 'confirmed' && (
                              <button
                                onClick={() => payMutation.mutate(booking)}
                                disabled={payMutation.isPending}
                                className="p-2 rounded-xl bg-brand-100 text-brand-700 hover:bg-brand-200 transition-colors"
                                title="Pay"
                              ><CreditCard size={14} /></button>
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

      {/* Detail modal */}
      {detail && (() => {
        const isSeller      = detail.seller_id === userId
        const counterLabel  = isSeller ? 'Booked by' : 'Seller'
        const counterPhone  = isSeller ? detail.buyer_phone : detail.seller_phone
        return (
          <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4 animate-fade-in" onClick={() => setDetail(null)}>
            <div className="bg-white rounded-2xl w-full max-w-md shadow-2xl" onClick={e => e.stopPropagation()}>
              <div className="flex items-start justify-between p-5 border-b border-gray-100">
                <div>
                  <h3 className="text-base font-bold text-gray-900">
                    {CAT_EMOJI[detail.listing_category ?? ''] ?? '✨'} {detail.listing_title ?? 'Booking'}
                  </h3>
                  <div className="flex gap-2 mt-1.5">
                    <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${STATUS_COLOR[detail.status] ?? 'bg-gray-100 text-gray-600'}`}>
                      {STATUS_LABEL[detail.status] ?? detail.status}
                    </span>
                    <span className={`text-xs font-semibold px-2 py-0.5 rounded-full border ${
                      isSeller ? 'bg-amber-50 text-amber-700 border-amber-200' : 'bg-blue-50 text-blue-700 border-blue-200'
                    }`}>{isSeller ? "🛠 You're the seller" : '🛒 You booked'}</span>
                  </div>
                </div>
                <button onClick={() => setDetail(null)} className="p-1.5 rounded-xl hover:bg-gray-100 text-gray-400 transition-colors"><X size={18} /></button>
              </div>

              <div className="px-5 py-4 space-y-0.5">
                {[
                  [counterLabel, `📱 ${counterPhone ?? 'Unknown'}`],
                  ['Date', detail.slot_date],
                  ['Time', `${detail.slot_time?.slice(0, 5)} · ${formatDuration(detail.duration_minutes)}`],
                  ['Location', detail.session_location?.replace(/_/g, ' ')],
                  detail.address && ['Address', detail.address],
                  ['Price', `₹${((detail.price_paise ?? 0) / 100).toLocaleString('en-IN')}`],
                  detail.notes && ['Notes', `"${detail.notes}"`],
                  ['Booking ID', detail.booking_id],
                ].filter(Boolean).map(row => {
                  const [label, value] = row as [string, string]
                  return (
                    <div key={label} className="flex justify-between gap-4 py-2.5 border-b border-gray-50">
                      <span className="text-xs text-gray-500 flex-shrink-0">{label}</span>
                      <span className="text-xs font-semibold text-gray-800 text-right break-all">{value}</span>
                    </div>
                  )
                })}
              </div>

              <div className="flex gap-2.5 p-4 border-t border-gray-100 justify-end flex-wrap">
                {isSeller && detail.status === 'pending_approval' && (
                  <>
                    <button onClick={() => respondMutation.mutate({ id: detail.booking_id, action: 'approve' })}
                      className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white text-xs font-semibold rounded-xl transition-colors">✓ Approve</button>
                    <button onClick={() => respondMutation.mutate({ id: detail.booking_id, action: 'decline' })}
                      className="px-4 py-2 bg-red-100 text-red-600 text-xs font-semibold rounded-xl hover:bg-red-200 transition-colors">✕ Decline</button>
                  </>
                )}
                {detail.status === 'confirmed' && (
                  <>
                    <button onClick={() => navigate(`/bookings/${detail.booking_id}/chat`, { state: { booking: detail } })}
                      className="px-4 py-2 border border-brand-300 text-brand-700 text-xs font-semibold rounded-xl hover:bg-brand-50 transition-colors">💬 Chat</button>
                    <button onClick={() => navigate(`/bookings/${detail.booking_id}/review`, { state: { booking: detail } })}
                      className="px-4 py-2 bg-brand-700 text-white text-xs font-semibold rounded-xl hover:bg-brand-800 transition-colors">⭐ Review</button>
                  </>
                )}
                {!isSeller && detail.status === 'confirmed' && (
                  <button onClick={() => payMutation.mutate(detail)} disabled={payMutation.isPending}
                    className="px-4 py-2 bg-brand-100 text-brand-700 text-xs font-semibold rounded-xl hover:bg-brand-200 transition-colors">💳 Pay</button>
                )}
              </div>
            </div>
          </div>
        )
      })()}
    </AppShell>
  )
}
