import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useSession } from '../auth/useSession'
import { ApiError } from '../../shared/api/http'
import { formatMoney, pageSize, readBalance, readHistory, type Transaction } from './api'

const names: Record<string, string> = {
  deposit: 'Wpłata', signup_bonus: 'Saldo początkowe', game_stake: 'Stawka za grę', game_payout: 'Wypłata z gry',
}

export function WalletPage() {
  const [offset, setOffset] = useState(0)
  return <section className="arcade">
    <h1>Portfel</h1>
    <Ledger key={offset} offset={offset} move={setOffset} />
    <Link to="/games">Wróć do lobby</Link>
  </section>
}

export function Ledger({ offset = 0, move }: { offset?: number; move?(offset: number): void }) {
  const [params] = useSearchParams()
  const selectedRound = params.get('round')
  const { token, expireSession } = useSession()
  const [data, setData] = useState<{ balance: number; rows: Transaction[] }>()
  const [failed, setFailed] = useState(false)
  const [attempt, retry] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    Promise.all([readBalance(token, controller.signal), readHistory(token, offset, controller.signal)])
      .then(([wallet, rows]) => {
        if (!controller.signal.aborted) setData({ balance: wallet.balance_grosz, rows })
      })
      .catch(error => {
        if (controller.signal.aborted) return
        if (error instanceof ApiError && error.status === 401) expireSession(token)
        else setFailed(true)
      })
    return () => controller.abort()
  }, [token, offset, attempt, expireSession])
  if (failed) return <div role="alert">Nie udało się pobrać portfela. <button onClick={() => { setFailed(false); retry(attempt + 1) }}>Spróbuj ponownie</button></div>
  if (!data) return <p role="status">Pobieranie portfela…</p>
  return <>
    <div className="wallet-total">Dostępne saldo<strong>{formatMoney(data.balance)}</strong></div>
    <h2>{move ? 'Historia operacji' : 'Ostatnie operacje'}</h2>
    {!data.rows.length && <p>Brak operacji na tej stronie.</p>}
    <ul className="ledger">{data.rows.slice(0, move ? pageSize : 3).map(row =>
      <li key={row.id}><div><strong>{names[row.type] ?? row.type}</strong>
        {row.operation_id === selectedRound && <small className="round-marker">Wybrana runda ruletki</small>}
        <small>{new Date(row.created_at).toLocaleString('pl-PL')}</small></div>
        <div><strong>{formatMoney(row.amount_grosz)}</strong><small>Saldo po operacji {formatMoney(row.balance_after_grosz)}</small></div></li>
    )}</ul>
    {move && (offset > 0 || data.rows.length > pageSize) && <nav aria-label="Strony historii" className="welcome-actions">
      <button disabled={!offset} onClick={() => move(offset - pageSize)}>Poprzednia</button>
      <button disabled={data.rows.length <= pageSize} onClick={() => move(offset + pageSize)}>Następna</button>
    </nav>}
  </>
}
