import { useState, useEffect } from 'react'
import { message as antMessage } from 'antd'
import AppShell from '../components/AppShell'
import { DURATION_UNITS, formatDuration, toMinutes } from '../utils/duration'
import { deleteListing, getSellerListings, updateListing } from '../api'

const CAT_EMOJI  = { cooking:'🍳', fitness:'💪', beauty_salon:'💅', music_dance:'🎵', academic_tutoring:'📚', photography:'📷', craft_hobby:'🎨', other:'✨' }
const CAT_LABEL  = { cooking:'Cooking', fitness:'Fitness', beauty_salon:'Beauty & Salon', music_dance:'Music & Dance', academic_tutoring:'Academic Tutoring', photography:'Photography', craft_hobby:'Craft & Hobby', other:'Other' }

const CATEGORIES = Object.keys(CAT_LABEL)

// Map stored minutes back to the largest clean unit for editing
function splitDuration(minutes) {
  if (!minutes) return { value: '', unit: 'minutes' }
  if (minutes % 1440 === 0) return { value: String(minutes / 1440), unit: 'days' }
  if (minutes % 60 === 0)   return { value: String(minutes / 60),   unit: 'hours' }
  return { value: String(minutes), unit: 'minutes' }
}

export default function MyListings({ userId, onCreateNew, onViewListing, onNavigate, onLogout, userRole }) {
  const [listings, setListings] = useState([])
  const [loading, setLoading]   = useState(true)
  const [editing, setEditing]   = useState(null)      // listing being edited
  const [editForm, setEditForm] = useState(null)
  const [busy, setBusy]         = useState(false)
  const [confirmDelete, setConfirmDelete] = useState(null)

  const load = async () => {
    if (!userId) return
    setLoading(true)
    try {
      const data = await getSellerListings(userId)
      setListings(Array.isArray(data) ? data : data.listings ?? [])
    } catch { setListings([]) }
    finally { setLoading(false) }
  }

  useEffect(() => {
    if (!userId) return
    let cancelled = false
    getSellerListings(userId)
      .then(data => { if (!cancelled) setListings(Array.isArray(data) ? data : data.listings ?? []) })
      .catch(() => { if (!cancelled) setListings([]) })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [userId])

  function startEdit(listing) {
    setEditing(listing)
    const d = splitDuration(listing.duration_minutes)
    setEditForm({
      title: listing.title,
      description: listing.description ?? '',
      category: listing.category,
      duration_value: d.value, duration_unit: d.unit,
      price_inr: String((listing.price_paise ?? 0) / 100),
      city: listing.city ?? '',
      address: listing.address ?? '',
      languages: Array.isArray(listing.languages) ? listing.languages.join(', ') : (listing.languages ?? ''),
    })
  }

  async function saveEdit() {
    if (!editing || !editForm) return
    setBusy(true)
    try {
      await updateListing(editing.listing_id, {
        title: editForm.title,
        description: editForm.description,
        category: editForm.category,
        duration_minutes: editForm.duration_value ? toMinutes(editForm.duration_value, editForm.duration_unit) : editing.duration_minutes,
        price_paise: Math.round(Number(editForm.price_inr) * 100),
        city: editForm.city,
        address: editForm.address,
        languages: editForm.languages ? editForm.languages.split(',').map(s => s.trim()).filter(Boolean) : [],
      })
      antMessage.success('Listing updated.')
      setEditing(null); setEditForm(null)
      load()
    } catch (e) {
      antMessage.error(e.detail ?? 'Update failed.')
    } finally { setBusy(false) }
  }

  async function doDelete(listing) {
    setBusy(true)
    try {
      await deleteListing(listing.listing_id)
      antMessage.success('Listing removed.')
      setConfirmDelete(null)
      load()
    } catch (e) {
      antMessage.error(e.detail ?? 'Delete failed.')
    } finally { setBusy(false) }
  }

  const total   = listings.length
  const active  = listings.filter(l => l.status === 'active').length
  const avgRating = listings.length
    ? (listings.reduce((s, l) => s + (l.avg_rating ?? 0), 0) / listings.length).toFixed(1)
    : '—'
  const totalReviews = listings.reduce((s, l) => s + (l.review_count ?? 0), 0)

  return (
    <AppShell userId={userId} userRole={userRole} activeScreen="my-listings" onNavigate={onNavigate} onLogout={onLogout}>
      <div className="page-header">
        <div>
          <div style={{ fontWeight: 700, fontSize: 20, color: '#111827' }}>My Listings</div>
          <div style={{ fontSize: 13, color: '#6b7280', marginTop: 2 }}>Manage your skill offerings</div>
        </div>
        <button className="btn-primary" onClick={onCreateNew}>+ Create New</button>
      </div>

      <div className="page-body">
        {/* Stats */}
        <div className="stats-row">
          <div className="stat-tile">
            <div className="stat-tile-icon purple">📋</div>
            <div className="stat-tile-val">{total}</div>
            <div className="stat-tile-label">Total Listings</div>
          </div>
          <div className="stat-tile">
            <div className="stat-tile-icon green">✅</div>
            <div className="stat-tile-val">{active}</div>
            <div className="stat-tile-label">Active</div>
          </div>
          <div className="stat-tile">
            <div className="stat-tile-icon amber">⭐</div>
            <div className="stat-tile-val">{avgRating}</div>
            <div className="stat-tile-label">Avg Rating</div>
          </div>
          <div className="stat-tile">
            <div className="stat-tile-icon blue">💬</div>
            <div className="stat-tile-val">{totalReviews}</div>
            <div className="stat-tile-label">Reviews</div>
          </div>
        </div>

        <div className="section-header">
          <div className="section-title">Your Listings</div>
        </div>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '80px 0', color: '#6b7280' }}>Loading…</div>
        ) : listings.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">📋</div>
            <div className="empty-state-title">No listings yet</div>
            <div className="empty-state-desc">Create your first skill listing to start earning.</div>
            <button className="btn-primary" onClick={onCreateNew}>Create First Listing</button>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12, width: '100%' }}>
            {listings.map(listing => {
              const priceINR = ((listing.price_paise ?? 0) / 100).toLocaleString('en-IN')
              const emoji    = CAT_EMOJI[listing.category] ?? '✨'
              const catLabel = CAT_LABEL[listing.category] ?? listing.category
              const status   = listing.status ?? 'active'
              return (
                <div key={listing.listing_id} style={{
                  background: '#fff', border: '1px solid #e5e7eb', borderRadius: 16,
                  padding: '0', display: 'flex', alignItems: 'stretch',
                  boxShadow: '0 1px 4px rgba(0,0,0,0.05)', overflow: 'hidden',
                  transition: 'box-shadow 0.2s, border-color 0.2s',
                }}
                  onMouseEnter={e => { e.currentTarget.style.boxShadow='0 4px 16px rgba(109,40,217,0.12)'; e.currentTarget.style.borderColor='#c4b5fd' }}
                  onMouseLeave={e => { e.currentTarget.style.boxShadow='0 1px 4px rgba(0,0,0,0.05)'; e.currentTarget.style.borderColor='#e5e7eb' }}
                >
                  {/* Emoji block */}
                  <div style={{
                    width: 110, flexShrink: 0,
                    background: 'linear-gradient(135deg, #ede9fe, #ddd6fe)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontSize: 44,
                  }}>{emoji}</div>

                  {/* Main info */}
                  <div style={{ flex: 1, padding: '18px 22px', minWidth: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8, flexWrap: 'wrap' }}>
                      <span className="cat-badge">{catLabel}</span>
                      <span className={'status-badge ' + status}>{status}</span>
                    </div>
                    <div style={{ fontSize: 16, fontWeight: 700, color: '#111827', marginBottom: 4 }}>{listing.title}</div>
                    {listing.description && (
                      <div style={{ fontSize: 13, color: '#6b7280', lineHeight: 1.5, overflow: 'hidden', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical' }}>
                        {listing.description}
                      </div>
                    )}
                    <div style={{ display: 'flex', gap: 20, marginTop: 10, fontSize: 12, color: '#9ca3af' }}>
                      <span>⏱ {formatDuration(listing.duration_minutes)}</span>
                      {listing.city && <span>🏙 {listing.city}</span>}
                      {listing.avg_rating > 0 && <span>⭐ {listing.avg_rating?.toFixed(1)} ({listing.review_count} reviews)</span>}
                    </div>
                  </div>

                  {/* Price + actions */}
                  <div style={{
                    flexShrink: 0, width: 200, padding: '18px 22px',
                    borderLeft: '1px solid #f3f4f6',
                    display: 'flex', flexDirection: 'column', justifyContent: 'space-between',
                    alignItems: 'flex-end',
                  }}>
                    <div style={{ textAlign: 'right' }}>
                      <div style={{ fontSize: 22, fontWeight: 800, color: '#6d28d9' }}>₹{priceINR}</div>
                      <div style={{ fontSize: 12, color: '#9ca3af' }}>per session</div>
                    </div>
                    <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
                      <button className="btn-ghost" style={{ fontSize: 13, padding: '7px 14px' }} onClick={() => startEdit(listing)}>Edit</button>
                      <button className="btn-ghost" style={{ fontSize: 13, padding: '7px 14px', color: '#ef4444', borderColor: '#fca5a5' }} onClick={() => setConfirmDelete(listing)}>Delete</button>
                      <button className="btn-outline" style={{ fontSize: 13, padding: '7px 14px' }} onClick={() => onViewListing(listing)}>View →</button>
                    </div>
                  </div>
                </div>
              )
            })}

            {/* Add more listing CTA */}
            <div onClick={onCreateNew} style={{
              border: '2px dashed #ddd6fe', borderRadius: 16,
              padding: '28px 24px', display: 'flex', alignItems: 'center', gap: 20,
              cursor: 'pointer', transition: 'border-color 0.15s, background 0.15s',
              background: 'transparent', width: '100%', boxSizing: 'border-box',
            }}
              onMouseEnter={e => { e.currentTarget.style.borderColor='#7c3aed'; e.currentTarget.style.background='#faf5ff' }}
              onMouseLeave={e => { e.currentTarget.style.borderColor='#ddd6fe'; e.currentTarget.style.background='transparent' }}
            >
              <div style={{ width: 52, height: 52, borderRadius: 14, flexShrink: 0, background: '#ede9fe', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 24 }}>➕</div>
              <div>
                <div style={{ fontSize: 15, fontWeight: 700, color: '#6d28d9', marginBottom: 3 }}>Add another listing</div>
                <div style={{ fontSize: 13, color: '#9ca3af' }}>More listings = more visibility and bookings</div>
              </div>
            </div>
          </div>
        )}

        {/* Tips panel — always shown below, fills the page */}
        <div style={{ marginTop: 28, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16, width: '100%' }}>
          {[
            { icon: '📸', title: 'Add photos', desc: 'Listings with photos get 3× more bookings.' },
            { icon: '⭐', title: 'Earn reviews', desc: 'Complete sessions to build your reputation.' },
            { icon: '🚀', title: 'Go Pro', desc: 'Unlimited listings + priority placement for ₹299/mo.' },
          ].map(tip => (
            <div key={tip.title} style={{ background: '#fff', border: '1px solid #e5e7eb', borderRadius: 14, padding: '20px', boxShadow: '0 1px 4px rgba(0,0,0,0.04)' }}>
              <div style={{ fontSize: 28, marginBottom: 10 }}>{tip.icon}</div>
              <div style={{ fontSize: 14, fontWeight: 700, color: '#111827', marginBottom: 4 }}>{tip.title}</div>
              <div style={{ fontSize: 13, color: '#6b7280', lineHeight: 1.5 }}>{tip.desc}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Edit modal */}
      {editing && editForm && (
        <div onClick={() => !busy && (setEditing(null), setEditForm(null))} style={{
          position: 'fixed', inset: 0, background: 'rgba(17,24,39,0.6)', zIndex: 1000,
          display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 20,
        }}>
          <div onClick={e => e.stopPropagation()} style={{
            background: '#fff', borderRadius: 18, padding: 24, width: '100%', maxWidth: 540,
            maxHeight: '90vh', overflowY: 'auto', boxShadow: '0 24px 64px rgba(0,0,0,0.25)',
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
              <div style={{ fontSize: 18, fontWeight: 800 }}>✏️ Edit Listing</div>
              <button onClick={() => { setEditing(null); setEditForm(null) }}
                style={{ border: 'none', background: '#f3f4f6', borderRadius: 8, width: 30, height: 30, cursor: 'pointer' }}>✕</button>
            </div>

            <div className="form-group"><label>Title *</label>
              <input value={editForm.title} onChange={e => setEditForm(f => ({ ...f, title: e.target.value }))} />
            </div>
            <div className="form-group"><label>Description</label>
              <textarea rows={3} value={editForm.description} onChange={e => setEditForm(f => ({ ...f, description: e.target.value }))} />
            </div>
            <div className="form-row">
              <div className="form-group"><label>Category *</label>
                <select value={editForm.category} onChange={e => setEditForm(f => ({ ...f, category: e.target.value }))}>
                  {CATEGORIES.map(c => <option key={c} value={c}>{CAT_LABEL[c]}</option>)}
                </select>
              </div>
              <div className="form-group"><label>Duration</label>
                <div style={{ display: 'flex', gap: 8 }}>
                  <input type="number" min={1} value={editForm.duration_value}
                    onChange={e => setEditForm(f => ({ ...f, duration_value: e.target.value }))} style={{ flex: 1 }} />
                  <select value={editForm.duration_unit}
                    onChange={e => setEditForm(f => ({ ...f, duration_unit: e.target.value }))} style={{ width: 110 }}>
                    {DURATION_UNITS.map(u => <option key={u.value} value={u.value}>{u.label}</option>)}
                  </select>
                </div>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>Price (INR) *</label>
                <input type="number" min={1} value={editForm.price_inr}
                  onChange={e => setEditForm(f => ({ ...f, price_inr: e.target.value }))} />
              </div>
              <div className="form-group"><label>City *</label>
                <input value={editForm.city} onChange={e => setEditForm(f => ({ ...f, city: e.target.value }))} />
              </div>
            </div>
            <div className="form-group"><label>Address</label>
              <textarea rows={2} value={editForm.address} onChange={e => setEditForm(f => ({ ...f, address: e.target.value }))} />
              <div className="form-hint">Required for sessions at your location</div>
            </div>
            <div className="form-group"><label>Languages</label>
              <input value={editForm.languages} onChange={e => setEditForm(f => ({ ...f, languages: e.target.value }))} placeholder="Hindi, English" />
            </div>

            <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end', marginTop: 16 }}>
              <button className="btn-ghost" onClick={() => { setEditing(null); setEditForm(null) }} disabled={busy}>Cancel</button>
              <button className="btn-primary" onClick={saveEdit} disabled={busy}>{busy ? 'Saving…' : '💾 Save changes'}</button>
            </div>
          </div>
        </div>
      )}

      {/* Delete confirmation */}
      {confirmDelete && (
        <div onClick={() => !busy && setConfirmDelete(null)} style={{
          position: 'fixed', inset: 0, background: 'rgba(17,24,39,0.6)', zIndex: 1000,
          display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 20,
        }}>
          <div onClick={e => e.stopPropagation()} style={{
            background: '#fff', borderRadius: 18, padding: 28, width: '100%', maxWidth: 420,
            boxShadow: '0 24px 64px rgba(0,0,0,0.25)',
          }}>
            <div style={{ fontSize: 17, fontWeight: 800, marginBottom: 8 }}>Delete this listing?</div>
            <div style={{ fontSize: 14, color: '#6b7280', marginBottom: 6 }}>
              <strong>{CAT_EMOJI[confirmDelete.category] ?? '✨'} {confirmDelete.title}</strong> will be removed from search and Browse Skills.
            </div>
            <div style={{ fontSize: 12, color: '#9ca3af', marginBottom: 20 }}>
              Existing bookings for this listing are preserved — they still show in My Bookings for both you and the buyer.
            </div>
            <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
              <button className="btn-ghost" onClick={() => setConfirmDelete(null)} disabled={busy}>Cancel</button>
              <button className="btn-primary" style={{ background: '#ef4444' }} onClick={() => doDelete(confirmDelete)} disabled={busy}>
                {busy ? 'Deleting…' : '🗑 Delete listing'}
              </button>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  )
}
