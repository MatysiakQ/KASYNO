import { Link } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'
import './arcade.css'

export function GamesLobbyPage() {
  const { isAuthenticated } = useAuth()
  return (
    <section className="arcade">
      <h1>Lobby gier</h1>
      <article className="marquee">
        <div className="marquee-art" aria-hidden="true"><i>7</i><i>7</i><i>7</i></div>
        <div className="marquee-copy">
          <h2>Owocowy klasyk</h2>
          <p>Trzy bębny, jedna linia. Traf trzy takie same symbole w środkowym rzędzie.</p>
          <Link className="button button--primary" to="/slots">{isAuthenticated ? 'Otwórz automat' : 'Zaloguj się i zagraj'} →</Link>
        </div>
      </article>
      <div className="upcoming"><h2>Ruletka europejska</h2><Link className="button button--secondary" to="/roulette">Przejdź do stołu →</Link></div>
    </section>
  )
}
