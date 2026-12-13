import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { ApiError } from '../../shared/api/http'
import { authApi } from './api/authApi'
import { AuthContext, type Session } from './authContext'
import type { Credentials } from './types'

interface AuthProviderProps {
  children: ReactNode
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [session, setSession] = useState<Session | 'expired' | null>(null)
  const active = session && session !== 'expired' ? session : null
  const expireSession = useCallback((token: string) => {
    setSession(current => current && current !== 'expired' && current.accessToken === token ? 'expired' : current)
  }, [])

  useEffect(() => {
    if (!active) return
    const timer = window.setTimeout(() => expireSession(active.accessToken), Math.max(0, active.expiresAt - Date.now()))
    return () => window.clearTimeout(timer)
  }, [active, expireSession])

  const login = useCallback(async (credentials: Credentials) => {
    const token = await authApi.login(credentials)
    const expiresAt = Date.now() + token.expires_in * 1000
    const user = await authApi.getCurrentUser(token.access_token)
    setSession({ accessToken: token.access_token, expiresAt, user })
  }, [])

  const register = useCallback((credentials: Credentials) => {
    return authApi.register(credentials)
  }, [])

  const logout = useCallback(async () => {
    if (!active) return
    try {
      await authApi.logout(active.accessToken)
    } catch (error) {
      if (!(error instanceof ApiError && error.status === 401)) throw error
    }
    setSession(current => current === active || current === 'expired' ? null : current)
  }, [active])

  const value = useMemo(
    () => ({
      accessToken: active?.accessToken ?? null,
      expireSession,
      expired: session === 'expired',
      isAuthenticated: active !== null,
      user: active?.user ?? null,
      login,
      register,
      logout,
    }),
    [active, expireSession, login, logout, register, session],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
