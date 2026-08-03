import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import type { UserRole, Session } from '../../types'

const TOKEN_KEY = 'sc_session_token'
const USER_KEY  = 'sc_user_id'
const ROLE_KEY  = 'sc_user_role'

function safeGet(key: string): string | null {
  try { return localStorage.getItem(key) } catch { return null }
}

function loadPersistedSession(): Session {
  return {
    token:  safeGet(TOKEN_KEY),
    userId: safeGet(USER_KEY),
    role:   safeGet(ROLE_KEY) as UserRole | null,
  }
}

const persisted = loadPersistedSession()

interface AuthState extends Session {
  sessionNotice: string
}

const initialState: AuthState = {
  token:         persisted.token,
  userId:        persisted.userId,
  role:          persisted.role,
  sessionNotice: '',
}

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setSession(state, action: PayloadAction<{ token: string; userId: string; role: UserRole }>) {
      const { token, userId, role } = action.payload
      state.token  = token
      state.userId = userId
      state.role   = role
      state.sessionNotice = ''
      try {
        localStorage.setItem(TOKEN_KEY, token)
        localStorage.setItem(USER_KEY,  userId)
        localStorage.setItem(ROLE_KEY,  role)
      } catch { /* storage blocked */ }
    },
    clearSession(state, action: PayloadAction<string | undefined>) {
      state.token  = null
      state.userId = null
      state.role   = null
      state.sessionNotice = action.payload ?? ''
      try {
        localStorage.removeItem(TOKEN_KEY)
        localStorage.removeItem(USER_KEY)
        localStorage.removeItem(ROLE_KEY)
      } catch { /* storage blocked */ }
    },
    updateRole(state, action: PayloadAction<UserRole>) {
      state.role = action.payload
      try { localStorage.setItem(ROLE_KEY, action.payload) } catch { /* storage blocked */ }
    },
    clearNotice(state) {
      state.sessionNotice = ''
    },
  },
})

export const { setSession, clearSession, updateRole, clearNotice } = authSlice.actions
export default authSlice.reducer
