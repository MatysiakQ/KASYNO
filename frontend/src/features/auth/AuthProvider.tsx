import {
  useCallback,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { authApi } from './api/authApi'
import { AuthContext, type Session } from './authContext'
import type { Credentials } from './types'

interface AuthProviderProps {
  children: ReactNode
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [session, setSession] = useState<Session | null>(null)

  const login = useCallback(async (credentials: Credentials) => {
    const token = await authApi.login(credentials)
    const user = await authApi.getCurrentUser(token.access_token)
    setSession({ accessToken: token.access_token, user })
  }, [])

  const register = useCallback((credentials: Credentials) => {
    return authApi.register(credentials)
  }, [])

  const logout = useCallback(async () => {
    if (session) {
      await authApi.logout(session.accessToken)
    }
    setSession(null)
  }, [session])

  const value = useMemo(
    () => ({
      accessToken: session?.accessToken ?? null,
      expireSession: (token: string) => setSession(current => current?.accessToken === token ? null : current),
      isAuthenticated: session !== null,
      user: session?.user ?? null,
      login,
      register,
      logout,
    }),
    [login, logout, register, session],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
