import { useEffect, useRef, useState } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// Interactive map pin picker — Leaflet + OpenStreetMap (free, no API key).
// Click anywhere (or drag the pin) to choose the exact session location;
// the search box geocodes via OSM Nominatim to jump to an area first.
const DEFAULT_CENTER = { lat: 12.9716, lng: 77.5946 } // Bengaluru

export default function LocationPicker({ open, initial, onSelect, onClose }) {
  const containerRef = useRef(null)
  const mapRef = useRef(null)
  const markerRef = useRef(null)
  const [pos, setPos] = useState(null)
  const [query, setQuery] = useState('')
  const [searching, setSearching] = useState(false)
  const [searchErr, setSearchErr] = useState('')

  useEffect(() => {
    if (!open || !containerRef.current) return
    const start = initial?.lat != null ? initial : DEFAULT_CENTER
    const map = L.map(containerRef.current).setView([start.lat, start.lng], initial?.lat != null ? 16 : 12)
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map)

    const icon = L.divIcon({ html: '<div style="font-size:30px;line-height:1">📍</div>', className: '', iconSize: [30, 30], iconAnchor: [15, 30] })
    const marker = L.marker([start.lat, start.lng], { icon, draggable: true }).addTo(map)
    marker.on('dragend', () => {
      const p = marker.getLatLng()
      setPos({ lat: p.lat, lng: p.lng })
    })
    map.on('click', e => {
      marker.setLatLng(e.latlng)
      setPos({ lat: e.latlng.lat, lng: e.latlng.lng })
    })

    setPos(initial?.lat != null ? { ...initial } : null)
    mapRef.current = map
    markerRef.current = marker
    // the modal animates in; make sure tiles lay out at final size
    setTimeout(() => map.invalidateSize(), 150)
    return () => { map.remove(); mapRef.current = null }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open])

  async function handleSearch(e) {
    e?.preventDefault?.()
    if (!query.trim() || !mapRef.current) return
    setSearching(true)
    setSearchErr('')
    try {
      const res = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=in&q=${encodeURIComponent(query)}`,
        { headers: { Accept: 'application/json' } },
      )
      const results = await res.json()
      if (!results.length) { setSearchErr('No match found — try a broader area, then click the exact spot.'); return }
      const lat = parseFloat(results[0].lat)
      const lng = parseFloat(results[0].lon)
      mapRef.current.setView([lat, lng], 16)
      markerRef.current.setLatLng([lat, lng])
      setPos({ lat, lng })
    } catch {
      setSearchErr('Search failed — you can still click the spot on the map.')
    } finally {
      setSearching(false)
    }
  }

  if (!open) return null

  return (
    <div onClick={onClose} style={{
      position: 'fixed', inset: 0, background: 'rgba(17,24,39,0.6)', zIndex: 1100,
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 16,
    }}>
      <div onClick={e => e.stopPropagation()} style={{
        background: '#fff', borderRadius: 18, width: '100%', maxWidth: 640,
        boxShadow: '0 24px 64px rgba(0,0,0,0.3)', overflow: 'hidden',
        display: 'flex', flexDirection: 'column',
      }}>
        <div style={{ padding: '16px 20px 12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <div style={{ fontSize: 16, fontWeight: 800, color: '#111827' }}>🗺 Choose the exact location</div>
            <div style={{ fontSize: 12, color: '#6b7280', marginTop: 2 }}>
              Search an area, then click (or drag the pin to) the exact spot
            </div>
          </div>
          <button onClick={onClose} style={{
            border: 'none', background: '#f3f4f6', borderRadius: 8,
            width: 30, height: 30, cursor: 'pointer', color: '#6b7280',
          }}>✕</button>
        </div>

        <div style={{ display: 'flex', gap: 8, padding: '0 20px 12px' }}>
          <input
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSearch(e)}
            placeholder="Search area, e.g. Bellandur, Bengaluru"
            style={{ flex: 1, border: '1px solid #e5e7eb', borderRadius: 10, padding: '9px 12px', fontSize: 14 }}
          />
          <button className="btn-ghost" style={{ fontSize: 13 }} onClick={handleSearch} disabled={searching}>
            {searching ? 'Searching…' : '🔍 Search'}
          </button>
        </div>
        {searchErr && <div style={{ padding: '0 20px 8px', fontSize: 12, color: '#b91c1c' }}>{searchErr}</div>}

        <div ref={containerRef} style={{ height: 380, width: '100%' }} data-testid="location-picker-map" />

        <div style={{
          padding: '14px 20px', display: 'flex', justifyContent: 'space-between',
          alignItems: 'center', gap: 12, borderTop: '1px solid #f3f4f6',
        }}>
          <span style={{ fontSize: 12, color: pos ? '#047857' : '#9ca3af' }}>
            {pos ? `✅ Pin set: ${pos.lat.toFixed(5)}, ${pos.lng.toFixed(5)}` : 'No pin set yet — click the map'}
          </span>
          <div style={{ display: 'flex', gap: 8 }}>
            <button className="btn-ghost" style={{ fontSize: 13 }} onClick={onClose}>Cancel</button>
            <button
              className="btn-primary" style={{ fontSize: 13 }} disabled={!pos}
              onClick={() => { onSelect(pos); onClose() }}
            >
              ✓ Use this location
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
