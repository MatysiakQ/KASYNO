import { useRef, useState } from 'react'
import { WheelArt } from './WheelArt'
import { Link } from 'react-router-dom'
import { ApiError } from '../../shared/api/http'
import { useSession } from '../auth/useSession'
import { formatMoney } from '../wallet/api'
import { betLabel, markets, readTicket, settleRoulette, type Bet, type RouletteRound } from './roulette'

export function RoulettePage() {
  const { token, userId, handleError } = useSession()
  const storageKey = 'roulette-round:' + userId
  const [pending, setPending] = useState(() => readTicket(storageKey))
  const [bets, setBets] = useState<Bet[]>(pending?.bets ?? [])
  const [marketIndex, setMarket] = useState(0)
  const [choiceIndex, setChoice] = useState(0)
  const [stake, setStake] = useState(100)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [round, setRound] = useState<RouletteRound>()
  const lock = useRef(false)
  const market = markets[marketIndex]
  const total = bets.reduce((sum, bet) => sum + bet.stake_grosz, 0)
  const locked = busy || !!pending

  async function submit() {
    if (lock.current || !bets.length) return
    lock.current = true
    setBusy(true)
    setError('')
    try {
      const ticket = pending ?? { key: crypto.randomUUID(), bets }
      sessionStorage.setItem(storageKey, JSON.stringify(ticket))
      setPending(ticket)
      const result = await settleRoulette(token, ticket)
      sessionStorage.removeItem(storageKey)
      setPending(null)
      setBets([])
      setRound(result)
    } catch (cause) {
      handleError(cause)
      if (cause instanceof ApiError && [409, 422].includes(cause.status)) {
        sessionStorage.removeItem(storageKey)
        setPending(null)
        setError(cause.message === 'Insufficient funds' ? 'Brakuje środków na ten kupon.' : 'Kupon został odrzucony. Sprawdź zakłady.')
      } else {
        setError('Nie udało się potwierdzić rundy. Spróbuj ponownie.')
      }
    } finally {
      lock.current = false
      setBusy(false)
    }
  }

  return <section className="arcade roulette">
    <Link to="/games">← Lobby gier</Link>
    <header className="table-heading"><h1>Ruletka europejska</h1><WheelArt /></header>
    <div className="roulette-layout">
      <fieldset disabled={locked} className="bet-builder">
        <legend>Obstaw zakład</legend>
        <label>Rodzaj zakładu<select value={marketIndex} onChange={event => {
          setMarket(Number(event.target.value))
          setChoice(0)
        }}>{markets.map((item, i) => <option key={item.kind} value={i}>{item.title}</option>)}</select></label>
        <label>Pole<select value={choiceIndex} onChange={event => setChoice(Number(event.target.value))}>
          {market.choices.map((item, i) => <option key={item.label} value={i}>{item.label}</option>)}
        </select></label>
        <label>Stawka<select value={stake} onChange={event => setStake(Number(event.target.value))}>
          {[20, 100, 200, 500, 1000].map(value => <option key={value} value={value}>{formatMoney(value)}</option>)}
        </select></label>
        <button className="button button--secondary" disabled={bets.length >= 100} onClick={() => {
          setError('')
          setBets([...bets, { kind: market.kind, selection: market.choices[choiceIndex].selection, stake_grosz: stake }])
        }}>Dodaj do kuponu</button>
        {bets.length >= 100 && <p>Kupon mieści maksymalnie 100 zakładów.</p>}
      </fieldset>
      <section className="ticket"><h2>Twój kupon</h2>
        {!bets.length && <p>Dodaj pierwszy zakład.</p>}
        <ol>{bets.map((bet, i) => <li key={i}><span>{betLabel(bet)} · {formatMoney(bet.stake_grosz)}</span>
          <button aria-label={'Usuń zakład ' + (i + 1)} disabled={locked} onClick={() => setBets(bets.filter((_, n) => n !== i))}>Usuń</button></li>)}</ol>
        <strong>Łączna stawka {formatMoney(total)}</strong>
        <button className="button button--primary" disabled={!bets.length || busy} onClick={submit}>
          {busy ? 'Rozliczanie…' : pending ? 'Sprawdź tę rundę' : 'Obstaw i zakręć'}
        </button>
        {error && <p role="alert">{error}</p>}
      </section>
    </div>
    {round && <section key={round.roundId} className="roulette-result" role="status">
      <b className="winning-number" aria-label={'Wynik ' + round.result.result}>{round.result.result}</b>
      <div><h2>Wynik rundy</h2><p>Stawka {formatMoney(round.bet)} · Wypłata {formatMoney(round.payout)}</p>
      <p>Saldo po rundzie <strong>{formatMoney(round.balance)}</strong></p>
      <Link to={'/wallet?round=' + round.roundId}>Sprawdź rozliczenie w portfelu →</Link></div>
    </section>}
    {!round && <Link to="/wallet">Przejdź do portfela</Link>}
  </section>
}
