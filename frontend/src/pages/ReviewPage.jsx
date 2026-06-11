import { useState } from 'react'
import AppShell from '../components/AppShell'
import { submitReview } from '../api'

const RATING_LABEL = ['','Poor','Fair','Good','Very Good','Excellent']
const RATING_COLOR = ['','#ef4444','#f97316','#eab308','#22c55e','#10b981']

export default function ReviewPage({ booking, userId, onBack, onNavigate, onLogout, userRole }) {
  const [rating, setRating]     = useState(0)
  const [hovered, setHovered]   = useState(0)
  const [text, setText]         = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [done, setDone]         = useState(false)
  const [error, setError]       = useState('')

  if (!booking) return null
  const isBuyer    = booking.buyer_id === userId
  const revieweeId = isBuyer ? booking.seller_id : booking.buyer_id
  const displayStars = hovered || rating

  async function handleSubmit() {
    if (rating === 0) { setError('Please select a star rating.'); return }
    setError(''); setSubmitting(true)
    try {
      await submitReview({ booking_id: booking.booking_id, listing_id: booking.listing_id, reviewer_id: userId, reviewee_id: revieweeId, rating, text })
      setDone(true)
    } catch(e) { setError(e.detail ?? 'Failed to submit review.') }
    finally { setSubmitting(false) }
  }

  return (
    <AppShell userId={userId} userRole={userRole} activeScreen="my-bookings" onNavigate={onNavigate} onLogout={onLogout}>
      <div className="page-header">
        <div><div style={{fontWeight:700,fontSize:20,color:'#111827'}}>Leave a Review</div><div style={{fontSize:13,color:'#6b7280',marginTop:2}}>Share your experience with the community</div></div>
        <button className="btn-ghost" onClick={onBack}>← Back</button>
      </div>

      <div className="page-body">
        {done ? (
          <div style={{display:'flex',flexDirection:'column',gap:24}}>
            <div style={{background:'linear-gradient(135deg,#d1fae5,#a7f3d0)',borderRadius:20,padding:'64px 40px',textAlign:'center'}}>
              <div style={{fontSize:72,marginBottom:16}}>✅</div>
              <div style={{fontSize:28,fontWeight:800,color:'#065f46',marginBottom:8}}>Review Submitted!</div>
              <div style={{fontSize:16,color:'#047857',marginBottom:24}}>Thank you for helping the community.</div>
              <button className="btn-primary" onClick={onBack}>Go Back to Bookings</button>
            </div>
            <div style={{display:'grid',gridTemplateColumns:'repeat(3,1fr)',gap:16}}>
              {[{icon:'🌟',t:'You earned a badge',d:'Reviewers get priority matching in future bookings.'},{icon:'🤝',t:'Trust is built',d:'Your review helps other buyers make informed decisions.'},{icon:'💪',t:'Keep going',d:'Complete more sessions to build your profile.'}].map(tip=>(
                <div key={tip.t} style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:14,padding:20}}>
                  <div style={{fontSize:28,marginBottom:10}}>{tip.icon}</div>
                  <div style={{fontWeight:700,fontSize:14,marginBottom:4}}>{tip.t}</div>
                  <div style={{fontSize:13,color:'#6b7280'}}>{tip.d}</div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div style={{display:'grid',gridTemplateColumns:'1fr 300px',gap:24,alignItems:'start',width:'100%'}}>
            {/* Main form */}
            <div style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:16,padding:32}}>
              {error && <div style={{background:'#fef2f2',border:'1px solid #fca5a5',color:'#dc2626',borderRadius:10,padding:'10px 14px',marginBottom:24,fontSize:14}}>⚠️ {error}</div>}

              <div style={{fontSize:12,fontWeight:700,color:'#6d28d9',textTransform:'uppercase',letterSpacing:'0.08em',marginBottom:20}}>Your Rating</div>

              {/* Big star selector */}
              <div style={{display:'flex',gap:8,marginBottom:8}}>
                {[1,2,3,4,5].map(star=>(
                  <span key={star}
                    style={{cursor:'pointer',fontSize:52,lineHeight:1,color:star<=displayStars?RATING_COLOR[displayStars]:'#e5e7eb',transition:'all 0.1s',display:'inline-block'}}
                    onMouseEnter={()=>setHovered(star)} onMouseLeave={()=>setHovered(0)} onClick={()=>setRating(star)}>
                    ★
                  </span>
                ))}
              </div>
              {displayStars>0 && (
                <div style={{fontSize:18,fontWeight:700,color:RATING_COLOR[displayStars],marginBottom:28}}>{RATING_LABEL[displayStars]}</div>
              )}

              <div style={{fontSize:12,fontWeight:700,color:'#6d28d9',textTransform:'uppercase',letterSpacing:'0.08em',margin:'24px 0 16px'}}>Write a Review <span style={{fontWeight:400,color:'#9ca3af',textTransform:'none',letterSpacing:0}}>(optional)</span></div>
              <textarea rows={6} maxLength={500} placeholder="Tell others about your experience — was the session helpful? Would you recommend this seller?" value={text} onChange={e=>setText(e.target.value)}
                style={{width:'100%',padding:'12px 14px',border:'1.5px solid #e5e7eb',borderRadius:10,fontSize:14,fontFamily:'inherit',resize:'vertical',outline:'none',boxSizing:'border-box'}}
                onFocus={e=>{e.target.style.borderColor='#6d28d9';e.target.style.boxShadow='0 0 0 3px rgba(109,40,217,0.08)'}}
                onBlur={e=>{e.target.style.borderColor='#e5e7eb';e.target.style.boxShadow='none'}}
              />
              <div style={{textAlign:'right',fontSize:12,color:'#9ca3af',marginTop:4,marginBottom:28}}>{text.length} / 500</div>

              <button className="btn-primary" style={{width:'100%',justifyContent:'center',padding:'14px',fontSize:15}} onClick={handleSubmit} disabled={submitting||rating===0}>
                {submitting?'Submitting…':'⭐ Submit Review'}
              </button>
            </div>

            {/* Right panel: session summary */}
            <div style={{display:'flex',flexDirection:'column',gap:16,position:'sticky',top:20}}>
              <div style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:16,padding:'24px'}}>
                <div style={{fontSize:11,fontWeight:700,color:'#9ca3af',textTransform:'uppercase',letterSpacing:1,marginBottom:16}}>Session Summary</div>
                {[['📅','Date',booking.slot_date],['⏰','Time',booking.slot_time?.slice(0,5)],['📍','Location',booking.session_location?.replace(/_/g,' ')],['💰','Amount',`₹${((booking.price_paise??0)/100).toLocaleString('en-IN')}`]].filter(([,,v])=>v).map(([icon,label,value])=>(
                  <div key={label} style={{padding:'10px 0',borderBottom:'1px solid #f3f4f6'}}>
                    <div style={{fontSize:11,color:'#9ca3af',marginBottom:3}}>{icon} {label}</div>
                    <div style={{fontSize:14,fontWeight:600,color:'#111827'}}>{value}</div>
                  </div>
                ))}
              </div>

              <div style={{background:'#f5f3ff',border:'1px solid #ddd6fe',borderRadius:14,padding:'16px 18px'}}>
                <div style={{fontSize:13,fontWeight:600,color:'#6d28d9',marginBottom:8}}>💡 Why reviews matter</div>
                <div style={{fontSize:13,color:'#7c3aed',lineHeight:1.6}}>Your review helps other buyers discover great sellers and helps sellers improve their service.</div>
              </div>

              <div style={{background:'#fff',border:'1px solid #e5e7eb',borderRadius:14,padding:'16px 18px'}}>
                <div style={{fontSize:12,fontWeight:700,color:'#111827',marginBottom:10}}>Rating Guide</div>
                {[5,4,3,2,1].map(s=>(
                  <div key={s} style={{display:'flex',alignItems:'center',gap:10,marginBottom:6}}>
                    <div style={{display:'flex',gap:2}}>{[1,2,3,4,5].map(n=><span key={n} style={{fontSize:14,color:n<=s?RATING_COLOR[s]:'#e5e7eb'}}>★</span>)}</div>
                    <span style={{fontSize:12,color:'#6b7280'}}>{RATING_LABEL[s]}</span>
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
