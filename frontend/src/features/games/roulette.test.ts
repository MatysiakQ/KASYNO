// @vitest-environment jsdom
import { afterEach, expect, it, vi } from 'vitest'
import { markets, readTicket, settleRoulette } from './roulette'

const ticket = {
  key: '2a982cfc-71f4-4c9d-b7b1-bb388f924d3c',
  bets: [
    { kind: 'straight', selection: [0], stake_grosz: 20 },
    { kind: 'red_black', selection: 'red', stake_grosz: 100 },
  ],
}

afterEach(() => {
  sessionStorage.clear()
  vi.unstubAllGlobals()
})

it('recovers the exact coupon for the same player and retries with the original key', async () => {
  sessionStorage.setItem('roulette-round:a', JSON.stringify(ticket))
  expect(readTicket('roulette-round:b')).toBeNull()
  const restored = readTicket('roulette-round:a')
  expect(restored).toEqual(ticket)
  const fetchMock = vi.fn().mockResolvedValue(Response.json({}))
  vi.stubGlobal('fetch', fetchMock)
  await settleRoulette('session', restored!)
  const [url, options] = fetchMock.mock.calls[0]
  expect(url).toBe('/api/v1/games/roulette/spin')
  expect(options.headers.get('Idempotency-Key')).toBe(ticket.key)
  expect(options.headers.get('Authorization')).toBe('Bearer session')
  expect(JSON.parse(options.body)).toEqual({ bets: ticket.bets })
})

it('offers the legal inside selections including splits and streets with zero', () => {
  expect(markets.slice(6).map(m => m.choices.length)).toEqual([60, 14, 22, 11])
  expect(markets[0].choices).toHaveLength(37)
  expect(markets[6].choices.map(c => c.selection)).toContainEqual([0, 3])
})
