// @vitest-environment jsdom
import { act } from 'react'
import { createRoot } from 'react-dom/client'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { ApiError } from '../../shared/api/http'
import { AuthProvider } from './AuthProvider'
import { authApi } from './api/authApi'
import { useAuth } from './useAuth'
import { authErrorMessage } from './authErrorMessage'

vi.mock('./api/authApi', () => ({
  authApi: { login: vi.fn(), getCurrentUser: vi.fn(), logout: vi.fn() },
}))

let auth: ReturnType<typeof useAuth>
let root: ReturnType<typeof createRoot>

function ObserveSession() {
  auth = useAuth()
  return null
}

beforeEach(async () => {
  vi.useFakeTimers()
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT', true)
  vi.mocked(authApi.login).mockResolvedValue({ access_token: 'current', token_type: 'bearer', expires_in: 60 })
  vi.mocked(authApi.getCurrentUser).mockResolvedValue({ id: 'player', email: 'player@example.com', is_active: true })
  root = createRoot(document.createElement('div'))
  await act(() => root.render(<AuthProvider><ObserveSession /></AuthProvider>))
  await act(() => auth.login({ email: 'player@example.com', password: 'a-secure-password' }))
})

afterEach(async () => {
  await act(() => root.unmount())
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

it('finishes explicit logout when the server already invalidated the token', async () => {
  vi.mocked(authApi.logout).mockRejectedValueOnce(new ApiError('Unauthorized', 401))
  await act(() => auth.logout())
  expect(auth.isAuthenticated).toBe(false)
  expect(auth.expired).toBe(false)
})

it('keeps the session available to retry a failed logout', async () => {
  vi.mocked(authApi.logout).mockRejectedValueOnce(new TypeError())
  await expect(auth.logout()).rejects.toThrow()
  expect(auth.isAuthenticated).toBe(true)
})

it('expires at the server TTL and ignores an error for an older token', async () => {
  await act(() => auth.expireSession('older'))
  expect(auth.isAuthenticated).toBe(true)
  await act(() => { vi.advanceTimersByTime(60_000) })
  expect(auth.accessToken).toBeNull()
  expect(auth.expired).toBe(true)
})

it('explains validation and network errors without exposing backend detail', () => {
  expect(authErrorMessage(new ApiError('Request failed', 422), 'register')).toContain('Sprawdź adres')
  expect(authErrorMessage(new TypeError('Failed to fetch'), 'login')).toContain('Sprawdź połączenie')
})
