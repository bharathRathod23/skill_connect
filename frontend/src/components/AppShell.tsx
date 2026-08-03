import React from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAppDispatch, useAppSelector } from '../store'
import { clearSession } from '../store/slices/authSlice'
import {
  Search, BookOpen, LayoutList, LogOut, LayoutDashboard,
} from 'lucide-react'

interface NavItem {
  path: string
  icon: React.ReactNode
  label: string
  short: string
}

const SELLER_NAV: NavItem[] = [
  { path: '/my-listings',  icon: <LayoutList size={20} />, label: 'My Listings',   short: 'Listings' },
  { path: '/my-bookings',  icon: <BookOpen size={20} />,   label: 'My Bookings',   short: 'Bookings' },
  { path: '/search',       icon: <Search size={20} />,     label: 'Browse Skills', short: 'Browse'   },
]

const BUYER_NAV: NavItem[] = [
  { path: '/search',      icon: <Search size={20} />,   label: 'Browse Skills', short: 'Browse'   },
  { path: '/my-bookings', icon: <BookOpen size={20} />, label: 'My Bookings',   short: 'Bookings' },
]

interface AppShellProps {
  children: React.ReactNode
}

export default function AppShell({ children }: AppShellProps) {
  const dispatch  = useAppDispatch()
  const navigate  = useNavigate()
  const location  = useLocation()
  const { userId, role } = useAppSelector(s => s.auth)

  const navItems  = role === 'seller' ? SELLER_NAV : BUYER_NAV
  const avatarChar = userId ? userId[0].toUpperCase() : 'U'

  function handleLogout() {
    dispatch(clearSession())
    navigate('/login', { replace: true })
  }

  function isActive(path: string) {
    return location.pathname === path || location.pathname.startsWith(path + '/')
  }

  return (
    <div className="flex w-screen min-h-screen bg-gray-50 overflow-x-hidden">

      {/* ── Desktop sidebar ───────────────────────────── */}
      <aside className="hidden md:flex fixed top-0 left-0 w-60 h-screen bg-white border-r border-gray-100 flex-col z-40 shadow-sm">

        {/* Logo */}
        <div className="px-6 py-5 border-b border-gray-100">
          <button
            onClick={() => navigate(role === 'seller' ? '/my-listings' : '/search')}
            className="text-xl font-extrabold text-gray-900 tracking-tight hover:opacity-80 transition-opacity"
          >
            Skill<span className="text-brand-700">Connect</span>
          </button>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
          {navItems.map(item => (
            <button
              key={item.path}
              onClick={() => navigate(item.path)}
              className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 text-left ${
                isActive(item.path)
                  ? 'bg-brand-700 text-white shadow-sm'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              }`}
            >
              <span className={isActive(item.path) ? 'text-white' : 'text-gray-400'}>
                {item.icon}
              </span>
              {item.label}
            </button>
          ))}
        </nav>

        {/* Bottom */}
        <div className="px-3 py-4 border-t border-gray-100">
          <button
            onClick={() => navigate('/dashboard')}
            className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 text-left mb-1 ${
              isActive('/dashboard')
                ? 'bg-gray-100 text-gray-900'
                : 'text-gray-500 hover:bg-gray-50 hover:text-gray-800'
            }`}
          >
            <LayoutDashboard size={18} className="text-gray-400" />
            Dashboard
          </button>

          <div className="flex items-center gap-3 px-3.5 py-2.5 rounded-xl hover:bg-gray-50 transition-colors mt-1">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-600 to-brand-800 text-white text-sm font-bold flex items-center justify-center flex-shrink-0">
              {avatarChar}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-xs font-semibold text-gray-700 truncate">{userId?.slice(0, 16) ?? 'User'}</div>
              <div className="text-xs text-gray-400 capitalize">{role ?? 'buyer'}</div>
            </div>
            <button
              onClick={handleLogout}
              title="Sign out"
              className="p-1.5 rounded-lg text-gray-400 hover:text-red-500 hover:bg-red-50 transition-colors flex-shrink-0"
            >
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>

      {/* ── Main content ─────────────────────────────── */}
      <div className="md:ml-60 flex-1 flex flex-col min-h-screen overflow-x-hidden pb-16 md:pb-0">
        {children}
      </div>

      {/* ── Mobile bottom nav ─────────────────────────── */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 h-16 bg-white border-t border-gray-100 z-50 flex items-stretch shadow-[0_-1px_8px_rgba(0,0,0,0.06)]">
        {navItems.map(item => (
          <button
            key={item.path}
            onClick={() => navigate(item.path)}
            className={`flex-1 flex flex-col items-center justify-center gap-0.5 transition-colors ${
              isActive(item.path) ? 'text-brand-700' : 'text-gray-400'
            }`}
          >
            {item.icon}
            <span className="text-[10px] font-medium">{item.short}</span>
          </button>
        ))}
        <button
          onClick={handleLogout}
          className="w-14 flex flex-col items-center justify-center gap-0.5 text-gray-400 border-l border-gray-100 hover:text-red-500 transition-colors"
        >
          <LogOut size={20} />
          <span className="text-[10px] font-medium">Out</span>
        </button>
      </nav>
    </div>
  )
}
