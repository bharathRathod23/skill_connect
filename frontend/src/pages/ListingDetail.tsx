import { useState } from 'react'
import { useParams, useLocation, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ArrowLeft, Star, Clock, MapPin, X } from 'lucide-react'
import { getListing, createBooking, getListingReviews } from '../api'
import AppShell from '../components/AppShell'
import { useAppSelector } from '../store'
import type { Listing } from '../types'

const LOC_LABEL: Record<string, string> = {
  buyer_home:      'At your home',
  seller_location: 'At seller location',
  online:          'Online',
}

function BookingModal({ listing, onClose }: { listing: Listing; onClose: () => void }) {
  const { userId } = useAppSelector(s => s.auth)
  const navigate   = useNavigate()

  const [date, setDate]         = useState('')
  const [time, setTime]         = useState('')
  const [location, setLocation] = useState(listing.location_type)
  const [address, setAddress]   = useState('')
  const [notes, setNotes]       = useState('')

  const mutation = useMutation({
    mutationFn: () => createBooking({
      listing_id:       listing.listing_id,
      seller_id:        listing.seller_id,
      buyer_id:         userId!,
      slot_date:        date,
      slot_time:        time,
      duration_minutes: listing.duration_minutes,
      price_paise:      listing.price_paise,
      session_location: location,
      address,
      notes,
    }),
    onSuccess: () => {
      toast.success('Booking request sent! ✅')
      onClose()
      navigate('/my-bookings')
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Booking failed.'),
  })

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!date || !time) { toast.error('Please select date and time.'); return }
    mutation.mutate()
  }

  return (
    <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded-2xl w-full max-w-md shadow-2xl max-h-[90vh] overflow-y-auto" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between p-5 border-b border-gray-100 sticky top-0 bg-white">
          <h3 className="font-bold text-gray-900">📅 Book — {listing.title}</h3>
          <button onClick={onClose} className="p-1.5 rounded-xl hover:bg-gray-100 text-gray-400"><X size={18} /></button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          <div>
            <label className="block text-xs font-bold text-gray-700 mb-1.5">Date</label>
            <input type="date" value={date} onChange={e => setDate(e.target.value)} required
              min={new Date().toISOString().split('T')[0]}
              className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all" />
          </div>

          <div>
            <label className="block text-xs font-bold text-gray-700 mb-1.5">Time</label>
            <input type="time" value={time} onChange={e => setTime(e.target.value)} required
              className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all" />
          </div>

          <div>
            <label className="block text-xs font-bold text-gray-700 mb-1.5">Session Location</label>
            <select value={location} onChange={e => setLocation(e.target.value as typeof location)}
              className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all appearance-none">
              {Object.entries(LOC_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </div>

          {location === 'buyer_home' && (
            <div>
              <label className="block text-xs font-bold text-gray-700 mb-1.5">Your Address *</label>
              <textarea rows={3} value={address} onChange={e => setAddress(e.target.value)}
                placeholder="Full address where the seller should come"
                className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all resize-none" />
            </div>
          )}

          <div>
            <label className="block text-xs font-bold text-gray-700 mb-1.5">Notes (optional)</label>
            <textarea rows={3} value={notes} onChange={e => setNotes(e.target.value)}
              placeholder="Any special requests..."
              className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all resize-none" />
          </div>

          <div className="flex gap-3 pt-2">
            <button type="submit" disabled={mutation.isPending}
              className="flex-1 py-3.5 bg-brand-700 hover:bg-brand-800 text-white font-bold rounded-2xl transition-all disabled:opacity-50">
              {mutation.isPending
                ? <span className="flex items-center justify-center gap-2"><span className="w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin" />Booking…</span>
                : 'Confirm Booking'
              }
            </button>
            <button type="button" onClick={onClose}
              className="px-6 py-3.5 border border-gray-200 text-gray-600 font-semibold rounded-2xl hover:bg-gray-50 transition-all text-sm">
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function ListingDetail() {
  const { id }     = useParams<{ id: string }>()
  const location   = useLocation()
  const navigate   = useNavigate()
  const { userId } = useAppSelector(s => s.auth)
  const [showBook, setShowBook] = useState(false)

  const stateData = (location.state as { listing?: Listing })?.listing

  const { data: listing, isLoading } = useQuery<Listing>({
    queryKey: ['listing', id],
    queryFn:  () => getListing(id!),
    initialData: stateData,
    enabled: !!id,
  })

  const { data: rawReviews } = useQuery({
    queryKey: ['reviews', id],
    queryFn:  () => getListingReviews(id!),
    enabled:  !!id,
  })
  const reviews = Array.isArray(rawReviews) ? rawReviews : []

  const isSeller   = listing?.seller_id === userId
  const avgRating  = listing?.avg_rating ?? 0

  if (isLoading) return (
    <AppShell>
      <div className="px-4 md:px-8 py-6 max-w-5xl mx-auto">
        <div className="skeleton h-8 w-1/2 rounded-xl mb-4" />
        <div className="skeleton h-48 rounded-2xl mb-4" />
        <div className="skeleton h-24 rounded-2xl" />
      </div>
    </AppShell>
  )

  if (!listing) return (
    <AppShell>
      <div className="text-center py-16">
        <p className="text-gray-500">Listing not found.</p>
      </div>
    </AppShell>
  )

  return (
    <AppShell>
      {/* Header */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-4 md:px-8 h-14 flex items-center gap-3">
        <button onClick={() => navigate(-1)} className="p-2 rounded-xl hover:bg-gray-100 text-gray-500 transition-colors">
          <ArrowLeft size={18} />
        </button>
        <span className="font-bold text-gray-900 text-sm truncate">{listing.title}</span>
      </div>

      <div className="px-4 md:px-8 py-6 max-w-5xl mx-auto">
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_320px] gap-6">

          {/* Left */}
          <div className="space-y-4">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-6">
              <div className="flex items-start justify-between gap-3 mb-3">
                <h1 className="text-xl font-bold text-gray-900">{listing.title}</h1>
                <span className={`text-xs font-semibold px-2 py-0.5 rounded-full flex-shrink-0 ${
                  listing.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'
                }`}>{listing.status}</span>
              </div>

              {avgRating > 0 && (
                <div className="flex items-center gap-1.5 mb-3">
                  <Star size={14} fill="#f59e0b" color="#f59e0b" />
                  <span className="text-sm font-bold text-gray-800">{avgRating.toFixed(1)}</span>
                  <span className="text-xs text-gray-400">({listing.review_count ?? 0} reviews)</span>
                </div>
              )}

              {listing.description && (
                <p className="text-sm text-gray-600 leading-relaxed mb-4">{listing.description}</p>
              )}

              <div className="grid grid-cols-2 gap-3">
                {[
                  ['⏱', 'Duration', `${listing.duration_minutes} min`],
                  ['💰', 'Price', `₹${(listing.price_paise / 100).toLocaleString('en-IN')}`],
                  ['📍', 'Location', LOC_LABEL[listing.location_type] ?? listing.location_type],
                  listing.city && ['🏙', 'City', listing.city],
                  listing.languages?.length && ['🗣', 'Languages', listing.languages.join(', ')],
                ].filter(Boolean).map(item => {
                  const [icon, label, value] = item as [string, string, string]
                  return (
                    <div key={label} className="bg-gray-50 rounded-xl p-3">
                      <p className="text-xs text-gray-400 mb-0.5">{icon} {label}</p>
                      <p className="text-sm font-semibold text-gray-800">{value}</p>
                    </div>
                  )
                })}
              </div>
            </div>

            {/* Reviews */}
            {reviews.length > 0 && (
              <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-6">
                <p className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4">Reviews</p>
                <div className="space-y-4">
                  {reviews.map(r => (
                    <div key={r.review_id} className="border-b border-gray-50 pb-4 last:border-0 last:pb-0">
                      <div className="flex items-center gap-1 mb-1">
                        {[1,2,3,4,5].map(s => (
                          <Star key={s} size={12} fill={s <= r.rating ? '#f59e0b' : 'none'} color={s <= r.rating ? '#f59e0b' : '#e5e7eb'} strokeWidth={1.5} />
                        ))}
                      </div>
                      {r.text && <p className="text-sm text-gray-600">{r.text}</p>}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Right sidebar */}
          <div className="lg:sticky lg:top-20 space-y-4">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-5">
              <div className="flex items-center gap-1 mb-1">
                <Clock size={14} className="text-gray-400" />
                <span className="text-xs text-gray-400">{listing.duration_minutes} min session</span>
              </div>
              <p className="text-2xl font-extrabold text-gray-900 mb-1">
                ₹{(listing.price_paise / 100).toLocaleString('en-IN')}
              </p>
              {listing.city && (
                <div className="flex items-center gap-1 text-xs text-gray-400 mb-4">
                  <MapPin size={12} />
                  <span>{listing.city}</span>
                </div>
              )}

              {!isSeller ? (
                <button
                  onClick={() => setShowBook(true)}
                  className="w-full py-3.5 bg-brand-700 hover:bg-brand-800 text-white font-bold rounded-2xl transition-all active:scale-[0.98]"
                >
                  Book This Session
                </button>
              ) : (
                <div className="py-3 text-center text-xs text-gray-400 bg-gray-50 rounded-xl">
                  This is your listing
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {showBook && listing && (
        <BookingModal listing={listing} onClose={() => setShowBook(false)} />
      )}
    </AppShell>
  )
}
