import { Link } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'

export function HomePage() {
  const { isAuthenticated } = useAuth()
  return (
    <section className="welcome-panel">
      <h1>Witamy w KASYNO</h1>
      <p className="welcome-copy">Wybierz grę w lobby. Po rundzie możesz sprawdzić wynik i saldo w portfelu.</p>
      <div className="welcome-actions">
        <Link className="button button--primary" to="/games">Przejdź do lobby</Link>
        <Link className="button button--secondary" to={isAuthenticated ? '/wallet' : '/register'}>
          {isAuthenticated ? 'Portfel' : 'Utwórz konto'}
        </Link>
      </div>
    </section>
  )
}
