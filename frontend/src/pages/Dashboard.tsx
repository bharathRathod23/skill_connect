import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ArrowLeft, RefreshCw } from 'lucide-react'
import { getUser, patchRole } from '../api'
import AppShell from '../components/AppShell'
import { useAppDispatch, useAppSelector } from '../store'
import { updateRole } from '../store/slices/authSlice'
import type { UserRole } from '../types'

export default function Dashboard() {
  const navigate    = useNavigate()
  const dispatch    = useAppDispatch()
  const queryClient = useQueryClient()
  const { userId, role } = useAppSelector(s => s.auth)

  const { data: user, isLoading } = useQuery({
    queryKey: ['user', userId],
    queryFn:  () => getUser(userId!),
    enabled:  !!userId,
  })

  const roleMutation = useMutation({
    mutationFn: (newRole: UserRole) => patchRole(userId!, newRole),
    onSuccess: data => {
      dispatch(updateRole(data.role))
      queryClient.invalidateQueries({ queryKey: ['user', userId] })
      toast.success(`Switched to ${data.role} mode.`)
    },
    onError: (err: unknown) => toast.error((err as { detail?: string }).detail ?? 'Failed to switch role.'),
  })

  const otherRole: UserRole = role === 'seller' ? 'buyer' : 'seller'

  return (
    <AppShell>
      <div className="sticky top-0 z-10 bg-white border-b border-gray-100 px-6 md:px-8 h-14 flex items-center gap-3">
        <button onClick={() => navigate(-1)} className="p-2 rounded-xl hover:bg-gray-100 text-gray-500 transition-colors">
          <ArrowLeft size={18} />
        </button>
        <div>
          <p className="font-bold text-gray-900 text-base">Dashboard</p>
          <p className="text-xs text-gray-400">Your account overview</p>
        </div>
      </div>

      <div className="px-4 md:px-8 py-6 max-w-2xl">
        {isLoading ? (
          <div className="space-y-4">
            {[1, 2].map(i => <div key={i} className="skeleton h-24 rounded-2xl" />)}
          </div>
        ) : (
          <div className="space-y-4">
            {/* Profile card */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-6">
              <div className="flex items-center gap-4 mb-6">
                <div className="w-16 h-16 rounded-full bg-gradient-to-br from-brand-600 to-brand-800 text-white text-2xl font-bold flex items-center justify-center">
                  {userId?.[0]?.toUpperCase() ?? 'U'}
                </div>
                <div>
                  <p className="font-bold text-gray-900 text-lg">{user?.phone ?? userId}</p>
                  <span className={`inline-block text-xs font-semibold px-2.5 py-0.5 rounded-full capitalize mt-1 ${
                    role === 'seller' ? 'bg-amber-100 text-amber-700' : 'bg-blue-100 text-blue-700'
                  }`}>{role}</span>
                </div>
              </div>

              <div className="space-y-3">
                {[
                  ['User ID', userId ?? '—'],
                  ['Phone', user?.phone ?? '—'],
                  ['Role', role ?? '—'],
                  ['Member since', user?.created_at ? new Date(user.created_at).toLocaleDateString('en-IN') : '—'],
                ].map(([label, value]) => (
                  <div key={label} className="flex justify-between py-2.5 border-b border-gray-50 last:border-0">
                    <span className="text-xs text-gray-500">{label}</span>
                    <span className="text-xs font-semibold text-gray-800 capitalize">{value}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Switch role */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-6">
              <p className="text-sm font-bold text-gray-900 mb-1">Switch Role</p>
              <p className="text-xs text-gray-500 mb-4">
                Currently in <span className="font-semibold capitalize">{role}</span> mode.
                Switch to {otherRole} mode to {otherRole === 'seller' ? 'offer' : 'book'} sessions.
              </p>
              <button
                onClick={() => roleMutation.mutate(otherRole)}
                disabled={roleMutation.isPending}
                className="flex items-center gap-2 px-4 py-2.5 bg-brand-700 hover:bg-brand-800 text-white text-sm font-semibold rounded-xl transition-all disabled:opacity-50"
              >
                <RefreshCw size={14} className={roleMutation.isPending ? 'animate-spin' : ''} />
                Switch to {otherRole}
              </button>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  )
}
