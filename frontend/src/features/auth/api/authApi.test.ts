import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { authApi } from './authApi'
import { ApiError } from '../../../shared/api/http'

const fetchMock = vi.fn<typeof fetch>()

describe('authApi', () => {
  beforeEach(() => {
    fetchMock.mockReset()
    vi.stubGlobal('fetch', fetchMock)
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('sends login credentials and preserves the backend token field names', async () => {
    const token = {
      access_token: 'session-token',
      token_type: 'bearer',
      expires_in: 3600,
    }
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify(token), { status: 200 }),
    )

    await expect(
      authApi.login({ email: 'player@example.com', password: 'a-secure-password' }),
    ).resolves.toEqual(token)

    expect(fetchMock).toHaveBeenCalledWith(
      '/api/v1/auth/login',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({
          email: 'player@example.com',
          password: 'a-secure-password',
        }),
      }),
    )
  })

  it('uses the bearer token for the current-user endpoint and logout', async () => {
    fetchMock
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            id: 'user-id',
            email: 'player@example.com',
            is_active: true,
          }),
          { status: 200 },
        ),
      )
      .mockResolvedValueOnce(new Response(null, { status: 204 }))

    await expect(authApi.getCurrentUser('session-token')).resolves.toEqual({
      id: 'user-id',
      email: 'player@example.com',
      is_active: true,
    })
    await expect(authApi.logout('session-token')).resolves.toBeInstanceOf(
      Response,
    )

    expect(fetchMock.mock.calls[0]?.[0]).toBe('/api/v1/users/me')
    expect(
      new Headers(fetchMock.mock.calls[0]?.[1]?.headers).get('Authorization'),
    ).toBe('Bearer session-token')
    expect(fetchMock.mock.calls[1]?.[0]).toBe('/api/v1/auth/logout')
    expect(fetchMock.mock.calls[1]?.[1]?.method).toBe('POST')
    expect(
      new Headers(fetchMock.mock.calls[1]?.[1]?.headers).get('Authorization'),
    ).toBe('Bearer session-token')
  })

  it('surfaces backend errors with their status and detail', async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: 'Invalid credentials' }), {
        status: 401,
      }),
    )

    await expect(
      authApi.login({ email: 'player@example.com', password: 'a-secure-password' }),
    ).rejects.toMatchObject({
      name: ApiError.name,
      message: 'Invalid credentials',
      status: 401,
    })
  })
})
