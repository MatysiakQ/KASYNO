import { Link } from 'react-router-dom'
import { WheelArt } from './WheelArt'
import './arcade.css'

export function GamesLobbyPage() {
  return <section className="arcade">
    <h1>Lobby gier</h1>
    <div className="game-program">
      <article className="game-print">
        <div className="print-wheel"><WheelArt /></div>
        <div className="print-caption"><h2>Ruletka europejska</h2><p>Obstaw numer, kolor lub układ pól na jednym kuponie.</p>
          <Link to="/roulette">Przejdź do stołu <span aria-hidden="true">↗</span></Link></div>
      </article>
      <article className="game-print slot-print">
        <div className="marquee-art" aria-hidden="true"><i>7</i><i>7</i><i>7</i></div>
        <div className="print-caption"><h2>Owocowy klasyk</h2><p>Traf trzy jednakowe symbole w środkowym rzędzie.</p>
          <Link to="/slots">Otwórz automat <span aria-hidden="true">↗</span></Link></div>
      </article>
    </div>
  </section>
}
