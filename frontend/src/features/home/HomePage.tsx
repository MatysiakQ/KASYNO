import { Link } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'
import { WheelArt } from '../games/WheelArt'

export function HomePage() {
  const { isAuthenticated } = useAuth()
  return <div className="house-home">
    <section className="house-poster">
      <WheelArt />
      <div className="poster-copy">
        <h1>Przy zielonym<br /><em>stole.</em></h1>
        <p>Ruletka europejska i klasyczny automat na trzy bębny.</p>
        <div className="poster-actions">
          <Link className="button button--primary" to="/games">Wejdź do lobby <span aria-hidden="true">↗</span></Link>
          <Link to={isAuthenticated ? '/wallet' : '/register'}>{isAuthenticated ? 'Mój portfel' : 'Utwórz konto'}</Link>
        </div>
      </div>
    </section>
    <section className="house-program" aria-label="Wybór gry">
      <Link to="/roulette"><span className="program-mark" aria-hidden="true">◎</span><span>Ruletka europejska<small>37 pól · jedno zero</small></span><i aria-hidden="true">↗</i></Link>
      <Link to="/slots"><span className="program-mark red-ink" aria-hidden="true">7</span><span>Owocowy klasyk<small>3 bębny · jedna linia</small></span><i aria-hidden="true">↗</i></Link>
    </section>
  </div>
}
