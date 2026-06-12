import { useState, useEffect, useCallback } from 'react'
import AppShell from '../components/AppShell'
import { formatDuration } from '../utils/duration'
import { searchListings } from '../api'

const CAT_EMOJI  = { cooking:'🍳', fitness:'💪', beauty_salon:'💅', music_dance:'🎵', academic_tutoring:'📚', photography:'📷', craft_hobby:'🎨', other:'✨' }
const CAT_LABEL  = { cooking:'Cooking', fitness:'Fitness', beauty_salon:'Beauty & Salon', music_dance:'Music & Dance', academic_tutoring:'Academic Tutoring', photography:'Photography', craft_hobby:'Craft & Hobby', other:'Other' }
const CATEGORIES = Object.entries(CAT_LABEL)

export default function SearchPage({ userId, onViewListing, onNavigate, onLogout, userRole }) {
  const [results, setResults]   = useState([])
  const [loading, setLoading]   = useState(true)
  const [keyword, setKeyword]   = useState('')
  const [category, setCategory] = useState('')
  const [city, setCity]         = useState('')
  const [maxPrice, setMaxPrice] = useState('')

  const doSearch = useCallback(async (overrides = {}) => {
    setLoading(true)
    try {
      const params = {
        keyword:         (overrides.keyword   ?? keyword)   || undefined,
        category:        (overrides.category  ?? category)  || undefined,
        city:            (overrides.city      ?? city)      || undefined,
        max_price_paise: (overrides.maxPrice  ?? maxPrice)  ? Number(overrides.maxPrice ?? maxPrice) * 100 : undefined,
      }
      const data = await searchListings(params)
      setResults(Array.isArray(data) ? data : data.results ?? [])
    } catch { setResults([]) }
    finally { setLoading(false) }
  }, [keyword, category, city, maxPrice])

  useEffect(() => { doSearch() }, []) // eslint-disable-line

  return (
    <AppShell userId={userId} userRole={userRole} activeScreen="search" onNavigate={onNavigate} onLogout={onLogout}>
      <div className="page-header">
        <div>
          <div style={{fontWeight:700,fontSize:20,color:'#111827'}}>Browse Skills</div>
          <div style={{fontSize:13,color:'#6b7280',marginTop:2}}>Find the perfect skill session near you</div>
        </div>
        {!loading && <div style={{fontSize:13,color:'#9ca3af'}}>{results.length} listing{results.length!==1?'s':''} found</div>}
      </div>

      <div className="page-body" style={{display:'flex',flexDirection:'column',width:'100%'}}>
        {/* Search bar + filters */}
        <div style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:14,padding:'20px 24px',marginBottom:24,display:'flex',gap:12,alignItems:'center',flexWrap:'wrap',width:'100%',boxSizing:'border-box'}}>
          <div style={{position:'relative',flex:'1',minWidth:200}}>
            <span style={{position:'absolute',left:12,top:'50%',transform:'translateY(-50%)',fontSize:16,pointerEvents:'none'}}>🔍</span>
            <input value={keyword} onChange={e=>setKeyword(e.target.value)} onKeyDown={e=>e.key==='Enter'&&doSearch()} placeholder="Search skills, e.g. guitar lessons, yoga…"
              style={{width:'100%',padding:'10px 12px 10px 40px',border:'1.5px solid #e5e7eb',borderRadius:10,fontSize:14,outline:'none',boxSizing:'border-box',fontFamily:'inherit',background:'#f9fafb'}}
              onFocus={e=>{e.target.style.borderColor='#6d28d9';e.target.style.background='#fff'}} onBlur={e=>{e.target.style.borderColor='#e5e7eb';e.target.style.background='#f9fafb'}} />
          </div>
          <select value={category} onChange={e=>{setCategory(e.target.value);doSearch({category:e.target.value})}}
            style={{padding:'10px 12px',border:'1.5px solid #e5e7eb',borderRadius:10,fontSize:14,color:'#374151',background:'#f9fafb',outline:'none',cursor:'pointer',minWidth:160}}>
            <option value="">All Categories</option>
            {CATEGORIES.map(([v,l])=><option key={v} value={v}>{CAT_EMOJI[v]} {l}</option>)}
          </select>
          <input value={city} onChange={e=>setCity(e.target.value)} onKeyDown={e=>e.key==='Enter'&&doSearch()} placeholder="📍 City"
            style={{padding:'10px 12px',border:'1.5px solid #e5e7eb',borderRadius:10,fontSize:14,width:130,outline:'none',fontFamily:'inherit',background:'#f9fafb'}}
            onFocus={e=>e.target.style.borderColor='#6d28d9'} onBlur={e=>e.target.style.borderColor='#e5e7eb'} />
          <input value={maxPrice} onChange={e=>setMaxPrice(e.target.value)} onKeyDown={e=>e.key==='Enter'&&doSearch()} placeholder="Max ₹" type="number"
            style={{padding:'10px 12px',border:'1.5px solid #e5e7eb',borderRadius:10,fontSize:14,width:110,outline:'none',fontFamily:'inherit',background:'#f9fafb'}}
            onFocus={e=>e.target.style.borderColor='#6d28d9'} onBlur={e=>e.target.style.borderColor='#e5e7eb'} />
          <button className="btn-primary" onClick={()=>doSearch()} style={{padding:'10px 24px',whiteSpace:'nowrap'}}>Search</button>
          {(keyword||category||city||maxPrice) && (
            <button className="btn-ghost" onClick={()=>{setKeyword('');setCategory('');setCity('');setMaxPrice('');doSearch({keyword:'',category:'',city:'',maxPrice:''})}}>✕ Clear</button>
          )}
        </div>

        {/* Category quick-filter pills */}
        <div style={{display:'flex',gap:8,marginBottom:24,flexWrap:'wrap'}}>
          <button onClick={()=>{setCategory('');doSearch({category:''})}}
            style={{padding:'6px 16px',borderRadius:20,border:'1.5px solid',fontSize:13,fontWeight:600,cursor:'pointer',transition:'all 0.15s',borderColor:category===''?'#6d28d9':'#e5e7eb',background:category===''?'#ede9fe':'#fff',color:category===''?'#6d28d9':'#6b7280'}}>
            All
          </button>
          {CATEGORIES.map(([v,l])=>(
            <button key={v} onClick={()=>{setCategory(v);doSearch({category:v})}}
              style={{padding:'6px 16px',borderRadius:20,border:'1.5px solid',fontSize:13,fontWeight:600,cursor:'pointer',transition:'all 0.15s',borderColor:category===v?'#6d28d9':'#e5e7eb',background:category===v?'#ede9fe':'#fff',color:category===v?'#6d28d9':'#6b7280'}}>
              {CAT_EMOJI[v]} {l}
            </button>
          ))}
        </div>

        {/* Results */}
        {loading ? (
          <div style={{flex:1,display:'flex',flexDirection:'column',alignItems:'center',justifyContent:'center',padding:'80px 0',color:'#6b7280',gap:16}}>
            <div style={{fontSize:40}}>⏳</div>
            <div style={{fontSize:16,fontWeight:600}}>Finding skills near you…</div>
          </div>
        ) : results.length === 0 ? (
          <div style={{textAlign:'center',padding:'80px 0',color:'#6b7280'}}>
            <div style={{fontSize:56,marginBottom:16}}>🔍</div>
            <div style={{fontSize:20,fontWeight:700,color:'#111827',marginBottom:8}}>No results found</div>
            <div style={{fontSize:14,color:'#9ca3af',marginBottom:24}}>Try different keywords or clear the filters.</div>
            <button className="btn-outline" onClick={()=>{setKeyword('');setCategory('');setCity('');setMaxPrice('');doSearch({keyword:'',category:'',city:'',maxPrice:''})}}>Clear Filters</button>
          </div>
        ) : (
          <>
            {/* Results grid — always 3 col, cards stretch to fill */}
            <div style={{display:'grid',gridTemplateColumns:'repeat(3,1fr)',gap:20,width:'100%',marginBottom:32}}>
              {results.map(listing => {
                const priceINR = ((listing.price_paise??0)/100).toLocaleString('en-IN')
                const emoji    = CAT_EMOJI[listing.category] ?? '✨'
                const catLabel = CAT_LABEL[listing.category] ?? listing.category
                return (
                  <div key={listing.listing_id}
                    style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:16,overflow:'hidden',display:'flex',flexDirection:'column',boxShadow:'0 1px 4px rgba(0,0,0,0.05)',transition:'all 0.2s',cursor:'pointer'}}
                    onMouseEnter={e=>{e.currentTarget.style.boxShadow='0 8px 24px rgba(109,40,217,0.12)';e.currentTarget.style.borderColor='#c4b5fd';e.currentTarget.style.transform='translateY(-3px)'}}
                    onMouseLeave={e=>{e.currentTarget.style.boxShadow='0 1px 4px rgba(0,0,0,0.05)';e.currentTarget.style.borderColor='#e5e7eb';e.currentTarget.style.transform='translateY(0)'}}>
                    <div style={{height:160,background:'linear-gradient(135deg,#ede9fe,#ddd6fe)',display:'flex',alignItems:'center',justifyContent:'center',fontSize:64,position:'relative'}}>
                      {emoji}
                      {listing.avg_rating>0 && (
                        <div style={{position:'absolute',top:12,right:12,background:'rgba(255,255,255,0.95)',borderRadius:20,padding:'4px 10px',fontSize:12,fontWeight:700,color:'#111827',display:'flex',alignItems:'center',gap:4}}>
                          ⭐ {listing.avg_rating?.toFixed(1)}
                        </div>
                      )}
                    </div>
                    <div style={{padding:'16px 18px',flex:1,display:'flex',flexDirection:'column'}}>
                      <div style={{display:'flex',gap:8,marginBottom:10,flexWrap:'wrap'}}>
                        <span style={{display:'inline-flex',alignItems:'center',gap:4,padding:'3px 10px',borderRadius:20,fontSize:11,fontWeight:600,background:'#ede9fe',color:'#5b21b6'}}>{catLabel}</span>
                        {listing.city && <span style={{fontSize:11,color:'#6b7280',display:'flex',alignItems:'center',gap:3}}>📍 {listing.city}</span>}
                      </div>
                      <div style={{fontSize:15,fontWeight:700,color:'#111827',marginBottom:6,lineHeight:1.3}}>{listing.title}</div>
                      {listing.description && (
                        <div style={{fontSize:13,color:'#6b7280',lineHeight:1.5,flex:1,overflow:'hidden',display:'-webkit-box',WebkitLineClamp:2,WebkitBoxOrient:'vertical',marginBottom:12}}>{listing.description}</div>
                      )}
                      <div style={{display:'flex',gap:16,fontSize:12,color:'#9ca3af',marginBottom:14}}>
                        <span>⏱ {formatDuration(listing.duration_minutes)}</span>
                        {listing.review_count>0 && <span>💬 {listing.review_count} review{listing.review_count!==1?'s':''}</span>}
                      </div>
                      <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',paddingTop:12,borderTop:'1px solid #f3f4f6'}}>
                        <div>
                          <span style={{fontSize:20,fontWeight:800,color:'#6d28d9'}}>₹{priceINR}</span>
                          <span style={{fontSize:12,color:'#9ca3af',marginLeft:4}}>/ session</span>
                        </div>
                        <button className="btn-primary" style={{fontSize:13,padding:'8px 18px'}} onClick={()=>onViewListing(listing)}>Book Now</button>
                      </div>
                    </div>
                  </div>
                )
              })}
            </div>

            {/* How it works banner */}
            <div style={{width:'100%',marginTop:32}}>

              {/* How it works banner */}
              <div style={{background:'linear-gradient(135deg,#1a1049 0%,#3730a3 50%,#6d28d9 100%)',borderRadius:20,padding:'36px 40px',display:'grid',gridTemplateColumns:'repeat(3,1fr)',gap:32,width:'100%',boxSizing:'border-box'}}>
                {[
                  {icon:'🔍',t:'Discover',d:'Search by skill, city or budget and find the perfect match.'},
                  {icon:'📅',t:'Book',d:'Pick a slot, book instantly or request approval from the seller.'},
                  {icon:'⭐',t:'Experience & Review',d:'Attend your session and leave a review to help others.'},
                ].map(s=>(
                  <div key={s.t} style={{color:'#fff'}}>
                    <div style={{fontSize:36,marginBottom:12}}>{s.icon}</div>
                    <div style={{fontSize:16,fontWeight:700,marginBottom:6}}>{s.t}</div>
                    <div style={{fontSize:13,color:'rgba(255,255,255,0.7)',lineHeight:1.6}}>{s.d}</div>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}
      </div>
    </AppShell>
  )
}
