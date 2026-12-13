// @vitest-environment jsdom
import { expect, it } from 'vitest'
import { clearPendingRound } from './pendingRound'

it.each(['roulette', 'slot'])('keeps the newer %s round when a delayed response arrives', game => {
  const storageKey = game + '-round:player'
  sessionStorage.setItem(storageKey, JSON.stringify({ key: 'newer' }))
  clearPendingRound(storageKey, 'older')
  expect(JSON.parse(sessionStorage.getItem(storageKey)!)).toEqual({ key: 'newer' })
  clearPendingRound(storageKey, 'newer')
  expect(sessionStorage.getItem(storageKey)).toBeNull()
})
