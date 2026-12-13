import './slot.css'
import { clearPendingRound } from './pendingRound'
import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ApiError } from '../../shared/api/http'
import { useSession } from '../auth/useSession'
import { formatMoney, spin, type SlotRound } from '../wallet/api'

interface PendingSpin { key: string; stake: number }
const previewGrid = [['bell', 'seven', 'lemon'], ['cherry', 'lemon', 'seven'], ['seven', 'cherry', 'bell']]
const paytable = { cherry: 8, lemon: 10, bell: 18, seven: 20 }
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
  return <section className="slot-room">
    <nav className="slot-nav" aria-label="Nawigacja automatu">
      <Link to="/games">← Lobby gier</Link><Link to="/wallet">Portfel ↗</Link>
    </nav>
    <div className="slot-layout">
      <div className="cabinet">
        <header className="cabinet-sign"><h1>Owocowy <em>klasyk</em></h1></header>
        <div className="slot-window">
          <div className="slot-drums" key={round?.roundId} data-settled={!!round} aria-label={round ? 'Wynik rundy' : 'Podgląd bębnów'}>
            {(round?.result.grid ?? previewGrid).flat().map((symbol, i) =>
              <div className="slot-cell" key={i}><span role="img" aria-label={labels[symbol] ?? symbol}
                className={'fruit fruit-' + symbol}>{symbol === 'seven' ? '7' : ''}</span></div>)}
          </div>
        </div>
        <p className="cabinet-status" role="status">{busy ? 'Rozliczanie rundy…' : pending ? 'Runda czeka na potwierdzenie' :
          round ? 'Ostatnia runda · Wypłata ' + formatMoney(round.payout) : 'Podgląd bębnów · wybierz stawkę'}</p>
        <fieldset className="slot-stakes" disabled={busy || !!pending}><legend>Stawka za obrót</legend>
          {stakes.map(value => <button key={value} aria-pressed={stake === value} onClick={() => setStake(value)}>{formatMoney(value)}</button>)}
        </fieldset>
        <button className="spin-key" disabled={busy} onClick={play}>{busy ? 'Rozliczanie…' : pending ? 'Sprawdź tę rundę' : 'Zakręć'}
          <span aria-hidden="true"> ↻</span></button>
        {error && <p className="form-message" role="alert">{error}</p>}
      </div>
      <aside className="payout-sheet">
        <h2>Tabela wypłat</h2><p>Trzy takie same symbole na środkowej linii. Wypłata obejmuje stawkę.</p>
        <dl>{Object.entries(paytable).map(([symbol, multiplier]) => <div key={symbol}>
          <dt><span className={'fruit fruit-' + symbol} aria-hidden="true">{symbol === 'seven' ? '7' : ''}</span>{labels[symbol]}</dt>
          <dd>×{multiplier}</dd></div>)}</dl>
        {round && <p className="slot-balance">Saldo po rundzie <strong>{formatMoney(round.balance)}</strong></p>}
        <Link to="/wallet">Przejdź do portfela →</Link>
      </aside>
    </div>
  </section>
}
