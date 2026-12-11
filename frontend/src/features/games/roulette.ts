import { apiRequestJson } from '../../shared/api/http'

export interface Bet {
  kind: string
  selection: string | number[]
  stake_grosz: number
}

interface Market {
  kind: string
  title: string
  choices: { selection: Bet['selection']; label: string }[]
}

const numbers = Array.from({ length: 37 }, (_, i) => i)
const rows = numbers.filter(n => n % 3 === 1)
const left = numbers.filter(n => n % 3 !== 0)
function inside(kind: string, title: string, layouts: number[][]): Market {
  return { kind, title, choices: layouts.map(selection => ({ selection, label: selection.join(' · ') })) }
}
function outside(kind: string, title: string, pairs: string[][]): Market {
  return { kind, title, choices: pairs.map(([selection, label]) => ({ selection, label })) }
}

export const markets = [
  inside('straight', 'Numer', numbers.map(n => [n])),
  outside('red_black', 'Kolor', [['red', 'Czerwone'], ['black', 'Czarne']]),
  outside('odd_even', 'Parzystość', [['even', 'Parzyste'], ['odd', 'Nieparzyste']]),
  outside('low_high', 'Zakres', [['low', '1–18'], ['high', '19–36']]),
  outside('dozen', 'Tuzin', [['1', '1–12'], ['2', '13–24'], ['3', '25–36']]),
  outside('column', 'Kolumna', [['1', 'Pierwsza'], ['2', 'Druga'], ['3', 'Trzecia']]),
  inside('split', 'Dwa numery', [[0, 1], [0, 2], [0, 3], ...left.map(n => [n, n + 1]),
    ...numbers.slice(1, 34).map(n => [n, n + 3])]),
  inside('street', 'Trzy numery', [[0, 1, 2], [0, 2, 3], ...rows.map(n => [n, n + 1, n + 2])]),
  inside('corner', 'Cztery numery', left.filter(n => n < 34).map(n => [n, n + 1, n + 3, n + 4])),
  inside('six_line', 'Sześć numerów', rows.slice(0, -1).map(n => Array.from({ length: 6 }, (_, i) => n + i))),
]

export const betLabel = (bet: Bet) => {
  const market = markets.find(group => group.kind === bet.kind)
  const choice = market?.choices.find(item => String(item.selection) === String(bet.selection))
  return choice && market ? market.title + ' · ' + choice.label : ''
}

export interface Ticket { key: string; bets: Bet[] }
export interface RouletteRound { roundId: string; bet: number; payout: number; balance: number; result: { result: number } }

export function readTicket(storageKey: string): Ticket | null {
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey) ?? 'null')
    return typeof saved?.key === 'string' && Array.isArray(saved.bets) && saved.bets.length > 0 &&
      saved.bets.length <= 100 && saved.bets.every((b: Bet) => b && Number.isSafeInteger(b.stake_grosz) && b.stake_grosz > 0 && betLabel(b))
      ? saved : null
  } catch { return null }
}

export function settleRoulette(accessToken: string, ticket: Ticket) {
  return apiRequestJson<RouletteRound>('/games/roulette/spin', {
    method: 'POST', accessToken, headers: { 'Idempotency-Key': ticket.key },
    body: JSON.stringify({ bets: ticket.bets }),
  })
}
