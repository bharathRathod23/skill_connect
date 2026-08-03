import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Search, SlidersHorizontal, Star } from 'lucide-react'
import { searchListings } from '../api'
import AppShell from '../components/AppShell'
import type { Listing, Category } from '../types'

const CATEGORIES: { key: Category | 'all'; label: string; emoji: string }[] = [
  { key: 'all',              label: 'All',       emoji: '✨' },
  { key: 'cooking',          label: 'Cooking',   emoji: '🍳' },
  { key: 'fitness',          label: 'Fitness',   emoji: '💪' },
  { key: 'beauty_salon',     label: 'Beauty',    emoji: '💅' },
  { key: 'music_dance',      label: 'Music',     emoji: '🎵' },
  { key: 'academic_tutoring',label: 'Tutoring',  emoji: '📚' },
  { key: 'photography',      label: 'Photo',     emoji: '📷' },
  { key: 'craft_hobby',      label: 'Crafts',    emoji: '🎨' },
  { key: 'other',            label: 'Other',     emoji: '🌟' },
]

function SkeletonCard() {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-5 space-y-3">
      <div className="skeleton h-4 w-2/3 rounded-lg" />
      <div className="skeleton h-3 w-full rounded-lg" />
      <div className="skeleton h-3 w-3/4 rounded-lg" />
      <div className="flex justify-between mt-2">
        <div className="skeleton h-6 w-16 rounded-full" />
        <div className="skeleton h-6 w-20 rounded-lg" />
      </div>
    </div>
  )
}

export default function SearchPage() {
  const navigate = useNavigate()
  const [query, setQuery]         = useState('')
  const [category, setCategory]   = useState<Category | 'all'>('all')
  const [city, setCity]           = useState('')
  const [showFilters, setShowFilters] = useState(false)

  const activeFilters = {
    q:        query   || undefined,
    category: category === 'all' ? undefined : category,
    city:     city    || undefined,
  }

  const { data: rawListings, isLoading } = useQuery({
    queryKey: ['listings', activeFilters],
    queryFn:  () => searchListings(activeFilters),
  })
  const listings: Listing[] = Array.isArray(rawListings) ? rawListings : []

  return (
    <AppShell>
      {/* Header */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-4 md:px-8 py-3">
        <div className="flex items-center gap-3 mb-3">
          <div className="flex-1 flex items-center gap-2 bg-gray-50 border border-gray-200 rounded-2xl px-4 py-2.5 focus-within:border-brand-400 focus-within:bg-white transition-all">
            <Search size={16} className="text-gray-400 flex-shrink-0" />
            <input
              type="text"
              placeholder="Search skills, subjects, services…"
              value={query}
              onChange={e => setQuery(e.target.value)}
              className="flex-1 text-sm bg-transparent outline-none text-gray-800 placeholder-gray-400"
            />
          </div>
          <button
            onClick={() => setShowFilters(v => !v)}
            className={`p-2.5 rounded-2xl border transition-colors ${showFilters ? 'border-brand-600 bg-brand-50 text-brand-700' : 'border-gray-200 text-gray-500 hover:border-gray-300'}`}
          >
            <SlidersHorizontal size={16} />
          </button>
        </div>

        {/* City filter */}
        {showFilters && (
          <div className="mb-3">
            <input
              type="text"
              placeholder="Filter by city (e.g. Mumbai)"
              value={city}
              onChange={e => setCity(e.target.value)}
              className="w-full px-4 py-2.5 text-sm bg-gray-50 border border-gray-200 rounded-xl outline-none focus:border-brand-400 transition-all"
            />
          </div>
        )}

        {/* Category pills */}
        <div className="flex gap-2 overflow-x-auto scrollbar-hide pb-0.5">
          {CATEGORIES.map(cat => (
            <button
              key={cat.key}
              onClick={() => setCategory(cat.key)}
              className={`flex-shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${
                category === cat.key
                  ? 'bg-brand-700 text-white'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              <span>{cat.emoji}</span>
              <span>{cat.label}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="px-4 md:px-8 py-5">
        <p className="text-xs text-gray-400 mb-4 font-medium">
          {isLoading ? 'Searching…' : `${listings.length} result${listings.length !== 1 ? 's' : ''}`}
        </p>

        {isLoading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3, 4, 5, 6].map(i => <SkeletonCard key={i} />)}
          </div>
        ) : listings.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-4xl mb-3">🔍</div>
            <h3 className="font-bold text-gray-900 mb-1">No results found</h3>
            <p className="text-sm text-gray-400">Try a different search or category.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {listings.map(listing => (
              <button
                key={listing.listing_id}
                onClick={() => navigate(`/listings/${listing.listing_id}`, { state: { listing } })}
                className="bg-white rounded-2xl border border-gray-100 shadow-card hover:shadow-card-purple hover:-translate-y-0.5 transition-all duration-200 text-left overflow-hidden"
              >
                {/* Category stripe */}
                <div className="h-1 w-full bg-gradient-to-r from-brand-500 to-brand-700" />
                <div className="p-5">
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <h3 className="font-bold text-gray-900 text-sm leading-snug line-clamp-2 flex-1">
                      {listing.title}
                    </h3>
                    <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-brand-50 text-brand-700 flex-shrink-0 capitalize">
                      {listing.category?.replace(/_/g, ' ')}
                    </span>
                  </div>

                  {listing.description && (
                    <p className="text-xs text-gray-500 line-clamp-2 mb-3">{listing.description}</p>
                  )}

                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-1">
                      {listing.avg_rating != null && listing.avg_rating > 0 ? (
                        <>
                          <Star size={12} fill="#f59e0b" color="#f59e0b" />
                          <span className="text-xs font-semibold text-gray-700">{listing.avg_rating.toFixed(1)}</span>
                          <span className="text-xs text-gray-400">({listing.review_count ?? 0})</span>
                        </>
                      ) : (
                        <span className="text-xs text-gray-400">No reviews yet</span>
                      )}
                    </div>
                    <span className="text-sm font-bold text-brand-700">
                      ₹{((listing.price_paise) / 100).toLocaleString('en-IN')}
                    </span>
                  </div>

                  <div className="flex items-center gap-3 mt-3 text-xs text-gray-400">
                    <span>⏱ {listing.duration_minutes} min</span>
                    {listing.city && <span>📍 {listing.city}</span>}
                  </div>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  )
}
