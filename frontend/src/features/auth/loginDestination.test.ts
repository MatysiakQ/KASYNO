import { expect, it } from 'vitest'
import { loginDestination } from './loginDestination'

it('preserves the wallet round and only returns to known local routes', () => {
  expect(loginDestination('/wallet?round=r-123')).toBe('/wallet?round=r-123')
  expect(loginDestination('/roulette')).toBe('/roulette')
  expect(loginDestination('//example.com/wallet?round=r-123')).toBe('/account')
})
