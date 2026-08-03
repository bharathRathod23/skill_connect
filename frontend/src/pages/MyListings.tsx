import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { Plus, Star, Trash2 } from 'lucide-react'
import { getSellerListings, deleteListing } from '../api'
import AppShell from '../components/AppShell'
import { useAppSelector } from '../store'
import type { Listing } from '../types'

const CAT_EMOJI: Record<string, string> = {
  cooking: '🍳', fitness: '💪', beauty_salon: '💅', music_dance: '🎵',
  academic_tutoring: '📚', photography: '📷', craft_hobby: '🎨', other: '✨',
}

export default function MyListings() {
  const navigate    = useNavigate()
  const queryClient = useQueryClient()
  const { userId }  = useAppSelector(s => s.auth)

  const { data: rawListings, isLoading } = useQuery({
    queryKey: ['my-listings', userId],
    queryFn:  () => getSellerListings(userId!),
    enabled:  !!userId,
  })
  const listings: Listing[] = Array.isArray(rawListings) ? rawListings : []

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteListing(id),
    onSuccess: () => {
      toast.success('Listing deleted.')
      queryClient.invalidateQueries({ queryKey: ['my-listings', userId] })
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Delete failed.'),
  })

  const activeCount  = listings.filter(l => l.status === 'active').length
  const avgRating    = listings.length
    ? (listings.reduce((s, l) => s + (l.avg_rating ?? 0), 0) / listings.length)
    : 0
  const totalReviews = listings.reduce((s, l) => s + (l.review_count ?? 0), 0)

  return (
    <AppShell>
      {/* Header */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-6 md:px-8 h-14 flex items-center justify-between">
        <div>
          <span className="font-bold text-gray-900 text-base">My Listings</span>
          <span className="ml-2 text-xs text-gray-400">Manage your skill offerings</span>
        </div>
        <button
          onClick={() => navigate('/my-listings/create')}
          className="flex items-center gap-1.5 px-4 py-2 bg-brand-700 hover:bg-brand-800 text-white text-sm font-semibold rounded-xl transition-all"
        >
          <Plus size={16} />
          + Create New
        </button>
      </div>

      <div className="px-4 md:px-8 py-6">
        {/* Stats */}
        <div className="grid grid-cols-4 gap-3 mb-6">
          {[
            { label: 'Total Listings', value: listings.length,    icon: '📋', cls: 'bg-gray-50 text-gray-700' },
            { label: 'Active',         value: activeCount,         icon: '✅', cls: 'bg-green-50 text-green-700' },
            { label: 'Avg Rating',     value: avgRating.toFixed(1),icon: '⭐', cls: 'bg-amber-50 text-amber-700' },
            { label: 'Reviews',        value: totalReviews,        icon: '💬', cls: 'bg-blue-50 text-blue-700' },
          ].map(s => (
            <div key={s.label} className={`${s.cls} rounded-2xl p-3 md:p-4`}>
              <div className="text-xl md:text-2xl font-extrabold">{s.value}</div>
              <div className="text-xs font-medium mt-0.5 opacity-75">{s.label}</div>
            </div>
          ))}
        </div>

        {isLoading ? (
          <div className="space-y-4">
            {[1,2,3].map(i => <div key={i} className="skeleton h-28 rounded-2xl" />)}
          </div>
        ) : listings.length === 0 ? (
          <div className="text-center py-16 bg-white rounded-2xl border border-gray-100 shadow-card">
            <div className="text-4xl mb-3">📋</div>
            <h3 className="font-bold text-gray-900 mb-1">No listings yet</h3>
            <p className="text-sm text-gray-400 mb-4">Create your first skill listing to start earning.</p>
            <button onClick={() => navigate('/my-listings/create')}
              className="px-6 py-3 bg-brand-700 text-white font-semibold rounded-xl text-sm hover:bg-brand-800 transition-colors">
              + Create Listing
            </button>
          </div>
        ) : (
          <>
            <p className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Your Listings</p>
            <div className="space-y-3">
              {listings.map(listing => (
                <div key={listing.listing_id}
                  className="bg-white rounded-2xl border border-gray-100 shadow-card hover:shadow-card-purple hover:-translate-y-0.5 transition-all duration-200 overflow-hidden">
                  <div className="flex items-center gap-4 px-4 py-4">
                    {/* Icon */}
                    <div className="w-12 h-12 rounded-2xl bg-brand-50 flex items-center justify-center text-xl flex-shrink-0">
                      {CAT_EMOJI[listing.category] ?? '✨'}
                    </div>

                    {/* Content */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1 flex-wrap">
                        <span className="text-sm font-bold text-gray-900 truncate">{listing.title}</span>
                        <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-brand-50 text-brand-700 capitalize">
                          {listing.category?.replace(/_/g, ' ')}
                        </span>
                        <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${
                          listing.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'
                        }`}>{listing.status}</span>
                      </div>
                      <div className="flex gap-3 text-xs text-gray-400 flex-wrap">
                        <span>⏱ {listing.duration_minutes} min</span>
                        <span className="text-brand-600 font-semibold">₹{(listing.price_paise / 100).toLocaleString('en-IN')}</span>
                        {(listing.avg_rating ?? 0) > 0 && (
                          <span className="flex items-center gap-0.5">
                            <Star size={10} fill="#f59e0b" color="#f59e0b" />
                            {(listing.avg_rating ?? 0).toFixed(1)}
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Actions */}
                    <div className="flex gap-2 flex-shrink-0">
                      <button
                        onClick={() => navigate(`/listings/${listing.listing_id}`, { state: { listing } })}
                        className="px-3 py-1.5 text-xs font-semibold border border-brand-200 text-brand-700 rounded-xl hover:bg-brand-50 transition-colors"
                      >
                        View
                      </button>
                      <button
                        onClick={() => {
                          if (confirm('Delete this listing?')) deleteMutation.mutate(listing.listing_id)
                        }}
                        disabled={deleteMutation.isPending}
                        className="p-1.5 rounded-xl text-gray-400 hover:text-red-500 hover:bg-red-50 transition-colors"
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </AppShell>
  )
}
