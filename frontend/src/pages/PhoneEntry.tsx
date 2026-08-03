import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { Phone, ArrowRight } from 'lucide-react'
import { requestOtp } from '../api'

export default function PhoneEntry() {
  const navigate = useNavigate()
  const [phone, setPhone] = useState('')

  const mutation = useMutation({
    mutationFn: () => requestOtp(`+91${phone}`),
    onSuccess: () => navigate('/verify', { state: { phone: `+91${phone}` } }),
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Failed to send OTP.'),
  })

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (phone.length !== 10) { toast.error('Enter a valid 10-digit number.'); return }
    mutation.mutate()
  }

  return (
    <div className="min-h-screen flex">
      {/* Left panel */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-brand-700 to-brand-900 flex-col justify-center px-16 text-white">
        <div className="mb-8">
          <span className="text-3xl font-extrabold tracking-tight">
            Skill<span className="text-brand-200">Connect</span>
          </span>
        </div>
        <h1 className="text-4xl font-bold leading-tight mb-4">
          Learn any skill,<br />from anyone nearby.
        </h1>
        <p className="text-brand-200 text-lg leading-relaxed max-w-sm">
          Book one-on-one sessions with local experts — cooking, fitness, music, tutoring, and more.
        </p>
        <div className="mt-12 space-y-4">
          {['🍳 Cooking & Nutrition', '💪 Fitness & Yoga', '🎵 Music & Dance', '📚 Tutoring'].map(item => (
            <div key={item} className="flex items-center gap-3 text-brand-100">
              <div className="w-2 h-2 rounded-full bg-brand-300" />
              <span>{item}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Right panel */}
      <div className="flex-1 flex items-center justify-center px-6 bg-gray-50">
        <div className="w-full max-w-md">
          <div className="lg:hidden mb-8 text-center">
            <span className="text-2xl font-extrabold">Skill<span className="text-brand-700">Connect</span></span>
          </div>

          <div className="bg-white rounded-3xl shadow-card p-8">
            <div className="w-14 h-14 bg-brand-100 rounded-2xl flex items-center justify-center mb-6">
              <Phone size={24} className="text-brand-700" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-1">Welcome back</h2>
            <p className="text-gray-500 text-sm mb-8">Enter your mobile number to continue</p>

            <form onSubmit={handleSubmit}>
              <div className="mb-6">
                <label className="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-2">
                  Mobile Number
                </label>
                <div className="flex rounded-2xl border-2 border-gray-200 focus-within:border-brand-600 focus-within:shadow-[0_0_0_3px_rgba(109,40,217,0.08)] overflow-hidden transition-all">
                  <span className="flex items-center px-4 bg-gray-50 border-r border-gray-200 text-sm font-semibold text-gray-600 select-none">
                    +91
                  </span>
                  <input
                    type="tel"
                    inputMode="numeric"
                    maxLength={10}
                    value={phone}
                    onChange={e => setPhone(e.target.value.replace(/\D/g, '').slice(0, 10))}
                    placeholder="98765 43210"
                    className="flex-1 px-4 py-3.5 text-base outline-none bg-transparent"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={mutation.isPending || phone.length !== 10}
                className="w-full py-4 bg-brand-700 hover:bg-brand-800 text-white font-bold rounded-2xl transition-all disabled:opacity-50 active:scale-[0.99] flex items-center justify-center gap-2"
              >
                {mutation.isPending
                  ? <><span className="w-5 h-5 border-2 border-white/40 border-t-white rounded-full animate-spin" />Sending OTP…</>
                  : <><span>Get OTP</span><ArrowRight size={18} /></>
                }
              </button>
            </form>

            <p className="text-center text-xs text-gray-400 mt-6">
              By continuing you agree to our Terms of Service
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
