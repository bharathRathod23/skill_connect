import { useState, useRef } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ShieldCheck } from 'lucide-react'
import { verifyOtp } from '../api'
import { useAppDispatch } from '../store'
import { setSession } from '../store/slices/authSlice'
import type { UserRole } from '../types'

export default function OtpVerify() {
  const navigate   = useNavigate()
  const location   = useLocation()
  const dispatch   = useAppDispatch()
  const phone: string = (location.state as { phone?: string })?.phone ?? ''

  const [digits, setDigits]   = useState(['', '', '', '', '', ''])
  const [role, setRole]       = useState<UserRole>('buyer')
  const inputRefs             = useRef<(HTMLInputElement | null)[]>([])

  const otp = digits.join('')

  const mutation = useMutation({
    mutationFn: () => verifyOtp(phone, otp, role),
    onSuccess: data => {
      dispatch(setSession({ token: data.session_token, userId: data.user_id, role: data.role }))
      navigate(data.role === 'seller' ? '/my-listings' : '/search', { replace: true })
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Invalid OTP.'),
  })

  function handleDigit(index: number, value: string) {
    const v = value.replace(/\D/g, '').slice(-1)
    const next = [...digits]
    next[index] = v
    setDigits(next)
    if (v && index < 5) inputRefs.current[index + 1]?.focus()
  }

  function handleKeyDown(index: number, e: React.KeyboardEvent) {
    if (e.key === 'Backspace' && !digits[index] && index > 0) {
      inputRefs.current[index - 1]?.focus()
    }
  }

  function handlePaste(e: React.ClipboardEvent) {
    const text = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6)
    if (text.length === 6) {
      setDigits(text.split(''))
      inputRefs.current[5]?.focus()
    }
    e.preventDefault()
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (otp.length !== 6) { toast.error('Enter all 6 digits.'); return }
    mutation.mutate()
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-6">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <span className="text-2xl font-extrabold">Skill<span className="text-brand-700">Connect</span></span>
        </div>

        <div className="bg-white rounded-3xl shadow-card p-8">
          <div className="w-14 h-14 bg-green-100 rounded-2xl flex items-center justify-center mb-6">
            <ShieldCheck size={24} className="text-green-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-1">Verify OTP</h2>
          <p className="text-gray-500 text-sm mb-8">
            Enter the 6-digit code sent to <span className="font-semibold text-gray-700">{phone}</span>
            <span className="block text-xs text-gray-400 mt-1">Sandbox OTP: 654321</span>
          </p>

          <form onSubmit={handleSubmit}>
            {/* OTP cells */}
            <div className="flex gap-2 mb-6 justify-center" onPaste={handlePaste}>
              {digits.map((d, i) => (
                <input
                  key={i}
                  ref={el => { inputRefs.current[i] = el }}
                  type="text"
                  inputMode="numeric"
                  maxLength={1}
                  value={d}
                  onChange={e => handleDigit(i, e.target.value)}
                  onKeyDown={e => handleKeyDown(i, e)}
                  className={`w-11 h-14 text-center text-xl font-bold rounded-xl border-2 outline-none transition-all ${
                    d ? 'border-brand-600 bg-brand-50 text-brand-900' : 'border-gray-200 text-gray-900'
                  } focus:border-brand-600 focus:shadow-[0_0_0_3px_rgba(109,40,217,0.08)]`}
                />
              ))}
            </div>

            {/* Role selection */}
            <div className="mb-6">
              <p className="text-xs font-bold text-gray-700 uppercase tracking-wider mb-3">I want to</p>
              <div className="grid grid-cols-2 gap-3">
                {(['buyer', 'seller'] as UserRole[]).map(r => (
                  <button
                    key={r}
                    type="button"
                    onClick={() => setRole(r)}
                    className={`py-3 px-4 rounded-2xl border-2 text-sm font-semibold transition-all ${
                      role === r
                        ? 'border-brand-600 bg-brand-50 text-brand-800'
                        : 'border-gray-200 text-gray-600 hover:border-gray-300'
                    }`}
                  >
                    {r === 'buyer' ? '🛒 Book sessions' : '🛠 Offer sessions'}
                  </button>
                ))}
              </div>
            </div>

            <button
              type="submit"
              disabled={mutation.isPending || otp.length !== 6}
              className="w-full py-4 bg-brand-700 hover:bg-brand-800 text-white font-bold rounded-2xl transition-all disabled:opacity-50 active:scale-[0.99] flex items-center justify-center gap-2"
            >
              {mutation.isPending
                ? <><span className="w-5 h-5 border-2 border-white/40 border-t-white rounded-full animate-spin" />Verifying…</>
                : '✓ Verify & Continue'
              }
            </button>
          </form>

          <button
            onClick={() => navigate('/login')}
            className="w-full text-center text-sm text-gray-400 hover:text-gray-600 mt-4 transition-colors"
          >
            ← Back to phone entry
          </button>
        </div>
      </div>
    </div>
  )
}
