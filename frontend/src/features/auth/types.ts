export interface Credentials {
  email: string
  password: string
}

export interface UserRead {
  id: string
  email: string
  is_active: boolean
}

export interface TokenRead {
  access_token: string
  token_type: 'bearer'
  expires_in: number
}
