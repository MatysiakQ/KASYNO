import { Link } from 'react-router-dom'

const features = [
  {
    to: '/roulette',
    label: 'Gra',
    title: 'Ruletka europejska',
    description: 'Jedno zero. Wynik i wypłata rozliczane po stronie serwera.',
  },
  {
    to: '/slots',
    label: 'Gra',
    title: 'Automat 3 x 3',
    description: 'Jeden slot MVP z wynikiem generowanym przez backend.',
  },
  {
    to: '/wallet',
    label: 'Portfel',
    title: 'Saldo i historia',
    description: 'Saldo w PLN i audytowalna historia operacji.',
  },
]

export function HomePage() {
  return (
    <div className="home-page">
      <section className="welcome-panel">
        <p className="eyebrow">Kasyno online · wersja rozwojowa</p>
        <h1>Witamy w KASYNO</h1>
        <p className="welcome-copy">
          Budujemy bezpieczną platformę do gier. Frontend pokazuje stan
          aplikacji, a backend pozostaje źródłem prawdy dla wyniku gry, zakładu
          i salda.
        </p>
        <div className="welcome-actions">
          <Link className="button button--primary" to="/register">
            Utwórz konto
          </Link>
          <Link className="button button--secondary" to="/login">
            Zaloguj się
          </Link>
        </div>
      </section>

      <section aria-labelledby="features-heading">
        <div className="section-heading">
          <h2 id="features-heading">Obszary platformy</h2>
          <p>Funkcje będą włączane po wdrożeniu kontraktów backendu.</p>
        </div>
        <div className="feature-grid">
          {features.map((feature) => (
            <Link className="feature-card" key={feature.to} to={feature.to}>
              <span className="feature-card-label">{feature.label}</span>
              <h3>{feature.title}</h3>
              <p>{feature.description}</p>
              <span className="feature-card-arrow">W przygotowaniu →</span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  )
}
