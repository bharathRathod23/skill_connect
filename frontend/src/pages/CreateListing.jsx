import { useState } from 'react'
import AppShell from '../components/AppShell'
import LocationPicker from '../components/LocationPicker'
import { DURATION_UNITS, formatDuration, toMinutes } from '../utils/duration'
import { createListing } from '../api'

const CATEGORIES = [
  { value: 'cooking',           label: '🍳 Cooking' },
  { value: 'fitness',           label: '💪 Fitness' },
  { value: 'beauty_salon',      label: '💅 Beauty & Salon' },
  { value: 'music_dance',       label: '🎵 Music & Dance' },
  { value: 'academic_tutoring', label: '📚 Academic Tutoring' },
  { value: 'photography',       label: '📷 Photography' },
  { value: 'craft_hobby',       label: '🎨 Craft & Hobby' },
  { value: 'other',             label: '✨ Other' },
]
const CAT_EMOJI = { cooking:'🍳', fitness:'💪', beauty_salon:'💅', music_dance:'🎵', academic_tutoring:'📚', photography:'📷', craft_hobby:'🎨', other:'✨' }

export default function CreateListing({ userId, onCreated, onBack, onNavigate, onLogout, userRole }) {
  const [submitting, setSubmitting] = useState(false)
  const [created, setCreated]       = useState(null)
  const [error, setError]           = useState('')
  const [form, setForm] = useState({ title:'', description:'', category:'', duration_value:'', duration_unit:'minutes', price_inr:'', location_type:'', city:'', address:'', latitude:null, longitude:null, languages:'' })
  const [pickerOpen, setPickerOpen] = useState(false)
  const set = key => e => setForm(f => ({ ...f, [key]: e.target.value }))

  async function handleSubmit(e) {
    e.preventDefault(); setError('')
    if (!form.title || !form.category || !form.price_inr || !form.location_type || !form.city) { setError('Please fill in all required fields.'); return }
    if (form.location_type === 'seller_location' && !form.address.trim()) { setError('Please add your address — buyers need to know where to come for the session.'); return }
    setSubmitting(true)
    try {
      const result = await createListing({ seller_id: userId, title: form.title, description: form.description, category: form.category, duration_minutes: form.duration_value ? toMinutes(form.duration_value, form.duration_unit) : 60, price_paise: Math.round(Number(form.price_inr) * 100), location_type: form.location_type, city: form.city, address: form.address.trim(), latitude: form.latitude, longitude: form.longitude, languages: form.languages ? form.languages.split(',').map(s=>s.trim()).filter(Boolean) : [] })
      setCreated(result)
    } catch(err) { setError(err.detail ?? 'Failed to create listing.') }
    finally { setSubmitting(false) }
  }

  if (created) return (
    <AppShell userId={userId} userRole={userRole} activeScreen="create-listing" onNavigate={onNavigate} onLogout={onLogout}>
      <div className="page-header"><div style={{fontWeight:700,fontSize:20}}>Listing Published!</div></div>
      <div className="page-body" style={{display:'flex',flexDirection:'column',gap:24}}>
        <div style={{background:'linear-gradient(135deg,#d1fae5,#a7f3d0)',borderRadius:20,padding:'48px 40px',display:'flex',alignItems:'center',gap:32}}>
          <div style={{fontSize:80}}>{CAT_EMOJI[created.category]??'✨'}</div>
          <div>
            <div style={{fontSize:28,fontWeight:800,color:'#065f46',marginBottom:8}}>🎉 You are live!</div>
            <div style={{fontSize:16,color:'#047857',marginBottom:16}}>{created.title}</div>
            <div style={{fontSize:12,color:'#065f46',opacity:0.7,marginBottom:24,fontFamily:'monospace'}}>{created.listing_id}</div>
            <div style={{display:'flex',gap:12}}>
              <button className="btn-primary" onClick={onCreated}>View My Listings</button>
              <button className="btn-ghost" onClick={()=>setCreated(null)} style={{background:'rgba(255,255,255,0.6)'}}>Create Another</button>
            </div>
          </div>
        </div>
        <div style={{display:'grid',gridTemplateColumns:'repeat(3,1fr)',gap:16}}>
          {[{icon:'📸',t:'Add photos',d:'Upload work samples to attract 3x more buyers.'},{icon:'📅',t:'Set availability',d:'Let buyers know when you are free to book.'},{icon:'⭐',t:'Get your first review',d:'Complete a session to build credibility.'}].map(tip=>(
            <div key={tip.t} style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:14,padding:20}}>
              <div style={{fontSize:28,marginBottom:10}}>{tip.icon}</div>
              <div style={{fontWeight:700,fontSize:14,marginBottom:4}}>{tip.t}</div>
              <div style={{fontSize:13,color:'#6b7280'}}>{tip.d}</div>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  )

  return (
    <AppShell userId={userId} userRole={userRole} activeScreen="create-listing" onNavigate={onNavigate} onLogout={onLogout}>
      <div className="page-header">
        <div><div style={{fontWeight:700,fontSize:20,color:'#111827'}}>Create New Listing</div><div style={{fontSize:13,color:'#6b7280',marginTop:2}}>List your skill and start earning</div></div>
        <button className="btn-ghost" onClick={onBack}>← Back</button>
      </div>
      <div className="page-body">
        <form onSubmit={handleSubmit} style={{display:'grid',gridTemplateColumns:'1fr 300px',gap:24,alignItems:'start',width:'100%'}}>
          <div style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:16,padding:32}}>
            {error && <div style={{background:'#fef2f2',border:'1px solid #fca5a5',color:'#dc2626',borderRadius:10,padding:'10px 14px',marginBottom:24,fontSize:14}}>⚠️ {error}</div>}
            <div style={{fontSize:12,fontWeight:700,color:'#6d28d9',textTransform:'uppercase',letterSpacing:'0.08em',marginBottom:20}}>Basic Info</div>
            <div className="form-group"><label>Listing Title *</label><input placeholder="e.g. Beginner Guitar Lessons at your home" value={form.title} onChange={set('title')} required /></div>
            <div className="form-group"><label>Description</label><textarea rows={5} placeholder="Describe your session — what you will teach, your experience, what buyers can expect…" value={form.description} onChange={set('description')} style={{resize:'vertical'}} /></div>
            <div style={{fontSize:12,fontWeight:700,color:'#6d28d9',textTransform:'uppercase',letterSpacing:'0.08em',margin:'24px 0 20px'}}>Session Details</div>
            <div className="form-row">
              <div className="form-group"><label>Category *</label><select value={form.category} onChange={set('category')} required><option value="">Select a category</option>{CATEGORIES.map(c=><option key={c.value} value={c.value}>{c.label}</option>)}</select></div>
              <div className="form-group"><label>Duration</label>
                <div style={{display:'flex',gap:8}}>
                  <input type="number" min={1} placeholder="60" value={form.duration_value} onChange={set('duration_value')} style={{flex:1}} />
                  <select value={form.duration_unit} onChange={set('duration_unit')} style={{width:110}}>
                    {DURATION_UNITS.map(u => <option key={u.value} value={u.value}>{u.label}</option>)}
                  </select>
                </div>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>Price (INR) *</label><input type="number" min={1} placeholder="500" value={form.price_inr} onChange={set('price_inr')} required /></div>
              <div className="form-group"><label>Session Location *</label><select value={form.location_type} onChange={set('location_type')} required><option value="">Where is the session?</option><option value="buyer_home">🏠 At Buyer&apos;s Home</option><option value="seller_location">📍 At My Location</option><option value="online">💻 Online</option></select></div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>City *</label><input placeholder="e.g. Mumbai" value={form.city} onChange={set('city')} required /></div>
              <div className="form-group"><label>Languages Spoken</label><input placeholder="Hindi, English" value={form.languages} onChange={set('languages')} /><div className="form-hint">Comma-separated</div></div>
            </div>
            {form.location_type === 'seller_location' && (
              <div className="form-group"><label>Your Address *</label><textarea rows={2} placeholder="Full address where buyers will come for the session" value={form.address} onChange={set('address')} style={{resize:'vertical'}} required /><div className="form-hint">Shared with buyers so they know where the session happens</div>
                <div style={{display:'flex',gap:8,marginTop:8,flexWrap:'wrap',alignItems:'center'}}>
                  <button type="button" className="btn-ghost" style={{fontSize:12}}
                    onClick={() => {
                      if (!navigator.geolocation) { setError('Location is not supported by this browser.'); return }
                      navigator.geolocation.getCurrentPosition(
                        pos => setForm(f => ({ ...f, latitude: pos.coords.latitude, longitude: pos.coords.longitude })),
                        () => setError('Could not read your location — please allow location access.'),
                      )
                    }}>
                    📍 Use my current location
                  </button>
                  <button type="button" className="btn-ghost" style={{fontSize:12}} onClick={() => setPickerOpen(true)}>
                    🗺 Choose on map
                  </button>
                  {form.latitude != null && (
                    <span style={{fontSize:12,color:'#047857',fontWeight:600}}>
                      ✅ Pinned ({form.latitude.toFixed(4)}, {form.longitude.toFixed(4)})
                    </span>
                  )}
                </div>
                <div className="form-hint">Pinning the exact spot makes buyer navigation precise — use your current location if you're there, or drop a pin on the map.</div>
              </div>
            )}
          </div>

          <div style={{position:'sticky',top:20,display:'flex',flexDirection:'column',gap:16}}>
            <div style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:16,overflow:'hidden'}}>
              <div style={{background:'linear-gradient(135deg,#ede9fe,#ddd6fe)',height:120,display:'flex',alignItems:'center',justifyContent:'center',fontSize:52}}>{CAT_EMOJI[form.category]??'✨'}</div>
              <div style={{padding:'16px 18px'}}>
                <div style={{fontSize:11,color:'#9ca3af',marginBottom:6,textTransform:'uppercase',letterSpacing:1}}>Live Preview</div>
                <div style={{fontWeight:700,fontSize:15,color:'#111827',marginBottom:4}}>{form.title||'Your listing title'}</div>
                <div style={{fontSize:13,color:'#6b7280',marginBottom:10,lineHeight:1.5}}>{form.description?form.description.slice(0,80)+(form.description.length>80?'…':''):'Description will appear here'}</div>
                <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
                  <span style={{fontSize:22,fontWeight:800,color:'#6d28d9'}}>{form.price_inr?`₹${Number(form.price_inr).toLocaleString('en-IN')}`:'₹—'}</span>
                  <span style={{fontSize:12,color:'#9ca3af'}}>{form.duration_value ? formatDuration(toMinutes(form.duration_value, form.duration_unit)) : '—'}</span>
                </div>
              </div>
            </div>
            <button className="btn-primary" type="submit" disabled={submitting} style={{width:'100%',justifyContent:'center',padding:'14px',fontSize:15}}>{submitting?'Publishing…':'🚀 Publish Listing'}</button>
            <div style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:14,padding:'16px 18px',fontSize:13,color:'#6b7280',lineHeight:1.6}}>
              <div style={{fontWeight:600,color:'#111827',marginBottom:6}}>💡 Tips for a great listing</div>
              <ul style={{margin:0,paddingLeft:18,display:'flex',flexDirection:'column',gap:4}}>
                <li>Write a clear, specific title</li><li>Describe your experience and style</li><li>Set a competitive price for your city</li><li>Add photos after publishing</li>
              </ul>
            </div>
          </div>
        </form>
      </div>
      <LocationPicker
        open={pickerOpen}
        initial={form.latitude != null ? { lat: form.latitude, lng: form.longitude } : null}
        onSelect={p => setForm(f => ({ ...f, latitude: p.lat, longitude: p.lng }))}
        onClose={() => setPickerOpen(false)}
      />
    </AppShell>
  )
}
