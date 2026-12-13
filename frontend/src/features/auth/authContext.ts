import { createContext } from 'react'
import type { Credentials, UserRead } from './types'

export interface Session {
  expiresAt: number
  accessToken: string
  user: UserRead
}

export interface AuthContextValue {
  expired: boolean
  accessToken: string | null
  expireSession(token: string): void
  isAuthenticated: boolean
  user: UserRead | null
  login(credentials: Credentials): Promise<void>
  register(credentials: Credentials): Promise<UserRead>
  logout(): Promise<void>
}

export const AuthContext = createContext<AuthContextValue | null>(null)
