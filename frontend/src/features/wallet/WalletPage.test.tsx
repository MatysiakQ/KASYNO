// @vitest-environment jsdom
import { act } from 'react'
import { createRoot } from 'react-dom/client'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { WalletPage } from './WalletPage'
import { formatMoney, spin } from './api'

const expireSession = vi.hoisted(() => vi.fn())
vi.mock('../auth/useSession', () => ({
  useSession: () => ({ token: 'test-session', expireSession }),
}))

const fetchMock = vi.fn<typeof fetch>()
let host: HTMLDivElement
let root: ReturnType<typeof createRoot>

beforeEach(() => {
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT', true)
  vi.stubGlobal('fetch', fetchMock.mockReset())
  expireSession.mockReset()
  host = document.createElement('div')
  root = createRoot(host)
})
afterEach(async () => {
  await act(() => root.unmount())
  vi.unstubAllGlobals()
})

async function renderWallet() {
  await act(() => root.render(<MemoryRouter><WalletPage /></MemoryRouter>))
}

it('reads the authorized balance and distinguishes empty history', async () => {
  fetchMock.mockResolvedValueOnce(Response.json({ balance_grosz: 1234 }))
    .mockResolvedValueOnce(Response.json([]))
  await renderWallet()
  expect(host.textContent).toContain(formatMoney(1234))
  expect(host.textContent).toContain('Brak operacji')
  expect(fetchMock.mock.calls.map(([url]) => url)).toEqual([
    '/api/v1/wallet', '/api/v1/wallet/transactions?limit=11&offset=0',
  ])
  expect(new Headers(fetchMock.mock.calls[0][1]?.headers).get('Authorization')).toBe('Bearer test-session')
})

it('expires a rejected session without displaying a zero balance', async () => {
  fetchMock.mockImplementation(async () => Response.json({}, { status: 401 }))
  await renderWallet()
  expect(expireSession).toHaveBeenCalledWith('test-session')
  expect(host.textContent).not.toContain('Dostępne saldo')
})

it('offers a retry when the ledger is unavailable', async () => {
  fetchMock.mockRejectedValue(new Error('Offline'))
  await renderWallet()
  expect(host.querySelector('[role=alert]')?.textContent).toContain('Spróbuj ponownie')
})

it('reuses the supplied key and integer stake on a retry', async () => {
  fetchMock.mockImplementation(async () => Response.json({}))
  await spin('token', 20, 'same-round')
  await spin('token', 20, 'same-round')
  for (const [url, options] of fetchMock.mock.calls) {
    expect(url).toBe('/api/v1/games/slots/spin')
    expect(new Headers(options?.headers).get('Idempotency-Key')).toBe('same-round')
    expect(options?.body).toBe('{"stake_grosz":20}')
  }
})
