import { apiRequest, apiRequestJson } from '../../../shared/api/http'
import type { Credentials, TokenRead, UserRead } from '../types'

export const authApi = {
  register(credentials: Credentials): Promise<UserRead> {
    return apiRequestJson<UserRead>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(credentials),
    })
  },

  login(credentials: Credentials): Promise<TokenRead> {
    return apiRequestJson<TokenRead>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    })
  },

  logout(accessToken: string): Promise<Response> {
    return apiRequest('/auth/logout', {
      method: 'POST',
      accessToken,
    })
  },

  getCurrentUser(accessToken: string): Promise<UserRead> {
    return apiRequestJson<UserRead>('/users/me', {
      method: 'GET',
      accessToken,
    })
  },
}
