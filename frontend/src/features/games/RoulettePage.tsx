import { clearPendingRound } from './pendingRound'
import { useRef, useState } from 'react'
import { WheelArt } from './WheelArt'
import { Link } from 'react-router-dom'
import { ApiError } from '../../shared/api/http'
import { useSession } from '../auth/useSession'
import { formatMoney } from '../wallet/api'
import { betLabel, markets, readTicket, settleRoulette, type Bet, type RouletteRound } from './roulette'

const redNumbers = new Set([1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36])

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

  function addBet(selection: Bet['selection']) {
    if (locked) return
    setError('')
    const bet = { kind: market.kind, selection, stake_grosz: stake }
    setBets(current => current.length < 100 ? [...current, bet] : current)
  }

  async function submit() {
    if (lock.current || !bets.length) return
    lock.current = true
    setBusy(true)
    setError('')
    const ticket = pending ?? { key: crypto.randomUUID(), bets }
    try {
      sessionStorage.setItem(storageKey, JSON.stringify(ticket))
      setPending(ticket)
      const result = await settleRoulette(token, ticket)
      clearPendingRound(storageKey, ticket.key)
      setPending(null)
      setBets([])
      setRound(result)
    } catch (cause) {
      handleError(cause)
      if (cause instanceof ApiError && [409, 422].includes(cause.status)) {
        clearPendingRound(storageKey, ticket.key)
        setPending(null)
        setError(cause.message === 'Insufficient funds' ? 'Brakuje środków na ten kupon.' : 'Kupon został odrzucony. Sprawdź zakłady.')
      } else {
        setError(cause instanceof DOMException && cause.name === 'TimeoutError'
        ? 'Serwer nie potwierdził rundy na czas. Sprawdź tę samą rundę ponownie.'
        : 'Nie udało się potwierdzić rundy. Spróbuj ponownie.')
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
        <div className="chip-tray" role="group" aria-label="Wartość żetonu">
          {[20, 100, 200, 500, 1000].map(value =>
            <button type="button" key={value} aria-pressed={stake === value} onClick={() => setStake(value)}>
              {formatMoney(value)}
            </button>)}
        </div>
        {market.kind === 'straight' ? <>
          <p>Wybierz żeton i kliknij numer, aby dodać zakład.</p>
          <div className="number-table" role="group" aria-label="Numery ruletki">
            {market.choices.map(({ selection, label }) => {
              const number = Number(label)
              const placed = bets.some(bet => bet.kind === 'straight' && bet.selection[0] === number)
              return <button key={number} type="button" disabled={bets.length >= 100}
                data-color={number === 0 ? 'green' : redNumbers.has(number) ? 'red' : 'black'}
                data-placed={placed || undefined} aria-label={'Obstaw numer ' + number}
                onClick={() => addBet(selection)}>{number}</button>
            })}
          </div>
        </> : <>
          <label>Pole<select value={choiceIndex} onChange={event => setChoice(Number(event.target.value))}>
            {market.choices.map((item, i) => <option key={item.label} value={i}>{item.label}</option>)}
          </select></label>
          <button type="button" className="button button--secondary" disabled={bets.length >= 100}
            onClick={() => addBet(market.choices[choiceIndex].selection)}>Dodaj do kuponu</button>
        </>}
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
