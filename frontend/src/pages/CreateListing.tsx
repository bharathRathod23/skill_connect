import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ArrowLeft } from 'lucide-react'
import { createListing } from '../api'
import AppShell from '../components/AppShell'
import { useAppSelector } from '../store'
import type { Category, LocationType } from '../types'
import type { DurationUnit } from '../utils/duration'
import { DURATION_UNITS, toMinutes } from '../utils/duration'

const CATEGORIES: { value: Category; label: string }[] = [
  { value: 'cooking',           label: '🍳 Cooking' },
  { value: 'fitness',           label: '💪 Fitness' },
  { value: 'beauty_salon',      label: '💅 Beauty Salon' },
  { value: 'music_dance',       label: '🎵 Music & Dance' },
  { value: 'academic_tutoring', label: '📚 Academic Tutoring' },
  { value: 'photography',       label: '📷 Photography' },
  { value: 'craft_hobby',       label: '🎨 Craft & Hobby' },
  { value: 'other',             label: '✨ Other' },
]

const LOCATION_TYPES: { value: LocationType; label: string }[] = [
  { value: 'buyer_home',      label: '🏠 Buyer\'s Home' },
  { value: 'seller_location', label: '📍 My Location' },
  { value: 'online',          label: '💻 Online' },
]

export default function CreateListing() {
  const navigate   = useNavigate()
  const { userId } = useAppSelector(s => s.auth)

  const [title, setTitle]             = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory]       = useState<Category>('other')
  const [durValue, setDurValue]       = useState(60)
  const [durUnit, setDurUnit]         = useState<DurationUnit>('minutes')
  const [priceINR, setPriceINR]       = useState(500)
  const [locationType, setLocationType] = useState<LocationType>('buyer_home')
  const [city, setCity]               = useState('')
  const [languages, setLanguages]     = useState('')

  const mutation = useMutation({
    mutationFn: () => createListing({
      seller_id:        userId!,
      title,
      description,
      category,
      duration_minutes: toMinutes(durValue, durUnit),
      price_paise:      priceINR * 100,
      location_type:    locationType,
      city,
      languages:        languages ? languages.split(',').map(l => l.trim()).filter(Boolean) : [],
    }),
    onSuccess: () => {
      toast.success('Listing created! 🎉')
      navigate('/my-listings')
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Failed to create listing.'),
  })

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!title.trim()) { toast.error('Title is required.'); return }
    if (!city.trim())  { toast.error('City is required.'); return }
    mutation.mutate()
  }

  const durationMins = toMinutes(durValue, durUnit)
  const priceFormatted = priceINR.toLocaleString('en-IN')

  return (
    <AppShell>
      {/* Header */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-6 md:px-8 h-14 flex items-center gap-3">
        <button onClick={() => navigate('/my-listings')} className="p-2 rounded-xl hover:bg-gray-100 text-gray-500 transition-colors">
          <ArrowLeft size={18} />
        </button>
        <div>
          <p className="font-bold text-gray-900 text-base">Create New Listing</p>
          <p className="text-xs text-gray-400">List your skill and start earning</p>
        </div>
      </div>

      <div className="px-4 md:px-8 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-[1fr_300px] gap-6">

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-6">

            {/* Basic Info */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-6">
              <p className="text-xs font-bold text-brand-700 uppercase tracking-widest mb-5">Basic Info</p>

              <div className="mb-4">
                <label className="block text-xs font-bold text-gray-700 mb-1.5">Listing Title *</label>
                <input type="text" value={title} onChange={e => setTitle(e.target.value)}
                  placeholder="e.g. Beginner Guitar Lessons at your home"
                  className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 focus:shadow-[0_0_0_3px_rgba(109,40,217,0.08)] transition-all" />
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-700 mb-1.5">Description</label>
                <textarea rows={4} value={description} onChange={e => setDescription(e.target.value)}
                  placeholder="Describe your session — what you will teach, your experience, what buyers can expect..."
                  className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 focus:shadow-[0_0_0_3px_rgba(109,40,217,0.08)] transition-all resize-none" />
              </div>
            </div>

            {/* Session Details */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-6">
              <p className="text-xs font-bold text-brand-700 uppercase tracking-widest mb-5">Session Details</p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-4">
                <div>
                  <label className="block text-xs font-bold text-gray-700 mb-1.5">Category *</label>
                  <select value={category} onChange={e => setCategory(e.target.value as Category)}
                    className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all appearance-none">
                    {CATEGORIES.map(c => <option key={c.value} value={c.value}>{c.label}</option>)}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-bold text-gray-700 mb-1.5">Duration</label>
                  <div className="flex gap-2">
                    <input type="number" min={1} value={durValue} onChange={e => setDurValue(Number(e.target.value))}
                      className="flex-1 px-3 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all" />
                    <select value={durUnit} onChange={e => setDurUnit(e.target.value as DurationUnit)}
                      className="px-3 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all appearance-none">
                      {DURATION_UNITS.map(u => <option key={u.value} value={u.value}>{u.label}</option>)}
                    </select>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-4">
                <div>
                  <label className="block text-xs font-bold text-gray-700 mb-1.5">Price (INR) *</label>
                  <input type="number" min={1} value={priceINR} onChange={e => setPriceINR(Number(e.target.value))}
                    placeholder="500"
                    className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all" />
                </div>

                <div>
                  <label className="block text-xs font-bold text-gray-700 mb-1.5">Session Location *</label>
                  <select value={locationType} onChange={e => setLocationType(e.target.value as LocationType)}
                    className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all appearance-none">
                    {LOCATION_TYPES.map(l => <option key={l.value} value={l.value}>{l.label}</option>)}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-gray-700 mb-1.5">City *</label>
                  <input type="text" value={city} onChange={e => setCity(e.target.value)}
                    placeholder="e.g. Mumbai"
                    className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all" />
                </div>

                <div>
                  <label className="block text-xs font-bold text-gray-700 mb-1.5">Languages Spoken</label>
                  <input type="text" value={languages} onChange={e => setLanguages(e.target.value)}
                    placeholder="Hindi, English"
                    className="w-full px-4 py-3 text-sm border-2 border-gray-200 rounded-xl outline-none focus:border-brand-600 transition-all" />
                  <p className="text-xs text-gray-400 mt-1">Comma-separated</p>
                </div>
              </div>
            </div>

            <button type="submit" disabled={mutation.isPending}
              className="w-full py-4 bg-brand-700 hover:bg-brand-800 text-white font-bold rounded-2xl transition-all disabled:opacity-50 active:scale-[0.99]">
              {mutation.isPending
                ? <span className="flex items-center justify-center gap-2"><span className="w-5 h-5 border-2 border-white/40 border-t-white rounded-full animate-spin" />Creating…</span>
                : '🚀 Create Listing'
              }
            </button>
          </form>

          {/* Live Preview */}
          <div className="lg:sticky lg:top-20 space-y-4">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-5">
              <p className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4">Live Preview</p>
              <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">
                <div className="flex items-start justify-between gap-2 mb-2">
                  <h3 className="font-bold text-gray-900 text-sm">{title || 'Your listing title'}</h3>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-brand-50 text-brand-700 flex-shrink-0 capitalize">
                    {category.replace(/_/g, ' ')}
                  </span>
                </div>
                {description && <p className="text-xs text-gray-500 mb-3 line-clamp-2">{description}</p>}
                <div className="flex items-center justify-between mb-2">
                  <span className="text-lg font-extrabold text-brand-700">₹{priceFormatted}</span>
                  <span className="text-xs text-gray-400">{durationMins} min</span>
                </div>
                {city && <p className="text-xs text-gray-400">📍 {city}</p>}
              </div>

              <div className="mt-4 space-y-2">
                {[
                  ['Duration', `${durationMins} min`],
                  ['Price', `₹${priceFormatted}`],
                  ['Location', locationType.replace(/_/g, ' ')],
                  city && ['City', city],
                  languages && ['Languages', languages],
                ].filter(Boolean).map(item => {
                  const [label, value] = item as [string, string]
                  return (
                    <div key={label} className="flex justify-between py-1.5 border-b border-gray-50 last:border-0">
                      <span className="text-xs text-gray-400">{label}</span>
                      <span className="text-xs font-semibold text-gray-700 capitalize">{value}</span>
                    </div>
                  )
                })}
              </div>
            </div>

            <div className="bg-brand-50 border border-brand-100 rounded-2xl p-4">
              <p className="text-xs font-semibold text-brand-700 mb-2">💡 Tips for a great listing</p>
              <ul className="text-xs text-brand-600 space-y-1">
                <li>• Be specific about what you'll teach</li>
                <li>• Mention your experience level</li>
                <li>• Set a fair, competitive price</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  )
}
