import { apiRequestJson } from '../../shared/api/http'

export const formatMoney = (grosz: number) =>
  (grosz / 100).toLocaleString('pl-PL', { style: 'currency', currency: 'PLN' })

export interface Transaction {
  id: string
  type: string
  operation_id: string
  amount_grosz: number
  balance_after_grosz: number
  created_at: string
}

export const pageSize = 10

export function readBalance(accessToken: string, signal?: AbortSignal) {
  return apiRequestJson<{ balance_grosz: number }>('/wallet', { accessToken, signal })
}

export function readHistory(accessToken: string, offset: number, signal?: AbortSignal) {
  return apiRequestJson<Transaction[]>(`/wallet/transactions?limit=${pageSize + 1}&offset=${offset}`, { accessToken, signal })
}

export interface SlotRound {
  roundId: string
  balance: number
  payout: number
  result: { grid: string[][] }
}

export function spin(accessToken: string, stake: number, key: string) {
  return apiRequestJson<SlotRound>('/games/slots/spin', {
    method: 'POST', accessToken, headers: { 'Idempotency-Key': key },
    body: JSON.stringify({ stake_grosz: stake }),
  })
}
