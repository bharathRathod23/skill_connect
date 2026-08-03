import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ArrowLeft, Star } from 'lucide-react'
import { submitReview } from '../api'
import AppShell from '../components/AppShell'
import { useAppSelector } from '../store'
import type { Booking } from '../types'

const RATING_LABEL = ['', 'Poor', 'Fair', 'Good', 'Very Good', 'Excellent']
const RATING_COLOR = ['', '#ef4444', '#f97316', '#eab308', '#22c55e', '#10b981']

export default function ReviewPage() {
  const navigate   = useNavigate()
  const location   = useLocation()
  const { userId } = useAppSelector(s => s.auth)

  const booking: Booking = (location.state as { booking?: Booking })?.booking!

  const [rating, setRating]   = useState(0)
  const [hovered, setHovered] = useState(0)
  const [text, setText]       = useState('')
  const [done, setDone]       = useState(false)

  const isBuyer    = booking?.buyer_id === userId
  const revieweeId = isBuyer ? booking?.seller_id : booking?.buyer_id

  const mutation = useMutation({
    mutationFn: () => submitReview({
      booking_id:  booking.booking_id,
      listing_id:  booking.listing_id,
      reviewer_id: userId!,
      reviewee_id: revieweeId!,
      rating,
      text,
    }),
    onSuccess: () => setDone(true),
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Failed to submit review.'),
  })

  function handleSubmit() {
    if (rating === 0) { toast.error('Please select a star rating.'); return }
    mutation.mutate()
  }

  const displayStars = hovered || rating

  return (
    <AppShell>
      {/* Header */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-6 md:px-8 h-14 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/my-bookings')} className="p-2 rounded-xl hover:bg-gray-100 text-gray-500 transition-colors">
            <ArrowLeft size={18} />
          </button>
          <div>
            <p className="font-bold text-gray-900 text-base">Leave a Review</p>
            <p className="text-xs text-gray-400">Share your experience</p>
          </div>
        </div>
      </div>

      <div className="px-4 md:px-8 py-6 max-w-4xl">
        {done ? (
          <div className="text-center py-16 bg-gradient-to-br from-green-50 to-emerald-50 rounded-2xl border border-green-100">
            <div className="text-6xl mb-4">🎉</div>
            <h2 className="text-2xl font-bold text-green-900 mb-2">Review Submitted!</h2>
            <p className="text-green-700 mb-6">Thank you for helping the community.</p>
            <button onClick={() => navigate('/my-bookings')}
              className="px-6 py-3 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-xl transition-colors text-sm">
              Back to Bookings
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-[1fr_280px] gap-6">

            {/* Form */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-6">
              <p className="text-xs font-bold text-brand-700 uppercase tracking-widest mb-5">Your Rating</p>

              {/* Stars */}
              <div className="flex gap-2 mb-2">
                {[1, 2, 3, 4, 5].map(star => (
                  <button key={star} type="button"
                    onMouseEnter={() => setHovered(star)} onMouseLeave={() => setHovered(0)}
                    onClick={() => setRating(star)}
                    className="transition-transform hover:scale-110 active:scale-95"
                  >
                    <Star
                      size={44}
                      fill={star <= displayStars ? RATING_COLOR[displayStars] : 'none'}
                      color={star <= displayStars ? RATING_COLOR[displayStars] : '#e5e7eb'}
                      strokeWidth={1.5}
                    />
                  </button>
                ))}
              </div>
              {displayStars > 0 && (
                <p className="text-lg font-bold mb-6" style={{ color: RATING_COLOR[displayStars] }}>
                  {RATING_LABEL[displayStars]}
                </p>
              )}

              <div className="mb-5">
                <p className="text-xs font-bold text-brand-700 uppercase tracking-widest mb-3">
                  Write a Review <span className="text-gray-400 normal-case font-normal tracking-normal">(optional)</span>
                </p>
                <textarea
                  rows={5}
                  maxLength={500}
                  placeholder="Tell others about your experience…"
                  value={text}
                  onChange={e => setText(e.target.value)}
                  className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 focus:shadow-[0_0_0_3px_rgba(109,40,217,0.08)] resize-none transition-all"
                />
                <p className="text-right text-xs text-gray-400 mt-1">{text.length} / 500</p>
              </div>

              <button
                onClick={handleSubmit}
                disabled={mutation.isPending || rating === 0}
                className="w-full py-4 bg-brand-700 hover:bg-brand-800 text-white font-bold rounded-2xl transition-all disabled:opacity-50 active:scale-[0.99]"
              >
                {mutation.isPending
                  ? <span className="flex items-center justify-center gap-2"><span className="w-5 h-5 border-2 border-white/40 border-t-white rounded-full animate-spin" />Submitting…</span>
                  : '⭐ Submit Review'
                }
              </button>
            </div>

            {/* Right panel */}
            <div className="space-y-4 lg:sticky lg:top-20">
              <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-4">
                <p className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Session Summary</p>
                {booking && [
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

              <div className="bg-brand-50 border border-brand-100 rounded-2xl p-4">
                <p className="text-xs font-semibold text-brand-700 mb-2">💡 Why reviews matter</p>
                <p className="text-xs text-brand-600 leading-relaxed">Your review helps buyers discover great sellers and helps sellers improve their service.</p>
              </div>

              <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-4">
                <p className="text-xs font-bold text-gray-800 mb-3">Rating Guide</p>
                {[5, 4, 3, 2, 1].map(s => (
                  <div key={s} className="flex items-center gap-2 mb-2">
                    <div className="flex gap-0.5">
                      {[1, 2, 3, 4, 5].map(n => (
                        <Star key={n} size={12} fill={n <= s ? RATING_COLOR[s] : 'none'} color={n <= s ? RATING_COLOR[s] : '#e5e7eb'} strokeWidth={1.5} />
                      ))}
                    </div>
                    <span className="text-xs text-gray-500">{RATING_LABEL[s]}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  )
}
