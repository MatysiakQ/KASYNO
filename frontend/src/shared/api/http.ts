const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? '/api/v1'
).replace(/\/+$/, '')

export interface ApiRequestOptions extends RequestInit {
  accessToken?: string
}

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null
}

async function toApiError(response: Response): Promise<ApiError> {
  let message = `Request failed with status ${response.status}.`

  try {
    const body: unknown = await response.json()
    if (isRecord(body) && typeof body.detail === 'string') {
      message = body.detail
    }
  } catch (error) {
    if (!(error instanceof SyntaxError)) {
      throw error
    }
  }

  return new ApiError(message, response.status)
}

export async function apiRequest(
  path: string,
  { accessToken, ...init }: ApiRequestOptions = {},
): Promise<Response> {
  const headers = new Headers(init.headers)
  headers.set('Accept', 'application/json')

  if (init.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }

  if (accessToken) {
    headers.set('Authorization', `Bearer ${accessToken}`)
  }

  const timeout = AbortSignal.timeout(15_000)
  const signal = init.signal ? AbortSignal.any([init.signal, timeout]) : timeout
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    signal,
    headers,
  })

  if (!response.ok) {
    throw await toApiError(response)
  }

  return response
}

export async function apiRequestJson<T>(
  path: string,
  options?: ApiRequestOptions,
): Promise<T> {
  const response = await apiRequest(path, options)
  return (await response.json()) as T
}
