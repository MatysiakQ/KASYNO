import { Link } from 'react-router-dom'

const games = [
  {
    to: '/roulette',
    title: 'Ruletka europejska',
    description: 'Moduł ruletki jest obecnie przygotowywany.',
    mark: 'R',
    style: 'game-card__mark--roulette',
  },
  {
    to: '/slots',
    title: 'Automaty',
    description: 'Moduł automatów jest obecnie przygotowywany.',
    mark: '7',
    style: 'game-card__mark--slots',
  },
]

export function GamesLobbyPage() {
  return (
    <div className="games-lobby">
      <header className="games-lobby__heading">
        <p className="eyebrow">KASYNO · GRY</p>
        <h1>Lobby gier</h1>
        <p>
          Wybierz moduł, aby sprawdzić jego status. Żadna z gier nie jest
          obecnie dostępna do rozgrywki.
        </p>
      </header>

      <section aria-label="Dostępne moduły gier" className="games-grid">
        {games.map((game) => (
          <article className="game-card" key={game.to}>
            <div className={`game-card__mark ${game.style}`} aria-hidden="true">
              {game.mark}
            </div>
            <div className="game-card__content">
              <span className="game-card__category">Moduł gry</span>
              <h2>{game.title}</h2>
              <p>{game.description}</p>
            </div>
            <div className="game-card__footer">
              <span className="status-pill">W przygotowaniu</span>
              <Link className="game-card__link" to={game.to}>
                Zobacz status
                <span aria-hidden="true">→</span>
              </Link>
            </div>
          </article>
        ))}
      </section>
    </div>
  )
}
