import { clearPendingRound } from './pendingRound'
import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ApiError } from '../../shared/api/http'
import { useSession } from '../auth/useSession'
import { formatMoney, spin, type SlotRound } from '../wallet/api'

interface PendingSpin { key: string; stake: number }
const symbols: Record<string, string> = { cherry: '🍒', lemon: '🍋', bell: '🔔', seven: '7' }
const labels: Record<string, string> = { cherry: 'Wiśnie', lemon: 'Cytryna', bell: 'Dzwonek', seven: 'Siódemka' }
const stakes = [20, 100, 200, 500, 1000]

function recover(storageKey: string): PendingSpin | null {
  try {
    const pending = JSON.parse(sessionStorage.getItem(storageKey) ?? 'null')
    return pending && typeof pending.key === 'string' && stakes.includes(pending.stake) ? pending : null
  } catch { return null }
}

export function SlotPage() {
  const { token, userId, handleError } = useSession()
  const storageKey = 'slot-round:' + userId
  const [pending, setPending] = useState(() => recover(storageKey))
  const [stake, setStake] = useState(pending?.stake ?? stakes[0])
  const [round, setRound] = useState<SlotRound>()
  const [busy, setBusy] = useState(false)
  const lock = useRef(false)
  const [error, setError] = useState('')
  async function play() {
    if (lock.current) return
    lock.current = true
    setBusy(true)
    setError('')
    const request = pending ?? { key: crypto.randomUUID(), stake }
    try {
      sessionStorage.setItem(storageKey, JSON.stringify(request))
      setPending(request)
      const settled = await spin(token, request.stake, request.key)
      setRound(settled)
      clearPendingRound(storageKey, request.key)
      setPending(null)
    } catch (cause) {
      handleError(cause)
      if (cause instanceof ApiError && [409, 422].includes(cause.status)) {
        clearPendingRound(storageKey, request.key)
        setPending(null)
        setError(cause.message === 'Insufficient funds' ? 'Saldo jest za niskie na ten zakład.' : 'Nie można rozliczyć tej stawki. Sprawdź portfel.')
      } else setError(cause instanceof DOMException && cause.name === 'TimeoutError'
        ? 'Serwer nie potwierdził rundy na czas. Sprawdź tę samą rundę ponownie.'
        : 'Nie udało się potwierdzić rundy. Spróbuj ponownie.')
    } finally { lock.current = false; setBusy(false) }
  }
  return <section className="arcade slot-panel">
    <Link to="/games">← Lobby gier</Link>
    <h1>Owocowy klasyk</h1>
    <p>Wygrywają trzy jednakowe symbole w środkowym rzędzie.</p>
    <div key={round?.roundId} data-settled={round ? true : undefined} className="reels" aria-label="Bębny automatu">
      {(round?.result.grid ?? Array.from({ length: 3 }, () => ['', '', ''])).flat().map((symbol, i) =>
        <span key={i} aria-label={labels[symbol] ?? 'Puste pole'}>{symbols[symbol] ?? '—'}</span>)}
    </div>
    <div className="spin-controls"><label>Stawka <select value={stake} disabled={busy || !!pending} onChange={event => setStake(Number(event.target.value))}>
      {stakes.map(value => <option key={value} value={value}>{formatMoney(value)}</option>)}
    </select></label>
    <button className="button button--primary" onClick={play} disabled={busy}>{busy ? 'Rozliczanie…' : pending ? 'Sprawdź tę rundę' : 'Zakręć'}</button></div>
    {error && <p role="alert">{error}</p>}
    {pending && !busy && <p>Poprzednia runda czeka na potwierdzenie. Możesz sprawdzić jej wynik.</p>}
    {round && <p role="status">Ostatnia runda · Wypłata {formatMoney(round.payout)} · Saldo {formatMoney(round.balance)}</p>}
    <Link to="/wallet">Przejdź do portfela →</Link>
  </section>
}
