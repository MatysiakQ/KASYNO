import { Link } from 'react-router-dom'
import { Ledger } from '../wallet/WalletPage'
import { useAuth } from './useAuth'

export function AccountPage() {
  const { user } = useAuth()
  if (!user) return null

  return <section className="arcade account">
    <h1>Panel gracza</h1>
    <div className="account-layout">
      <aside className="account-profile">
        <span className="profile-seal" aria-hidden="true">♠</span>
        <h2>Mój profil</h2>
        <dl>
          <dt>Adres e-mail</dt><dd>{user.email}</dd>
          <dt>Status konta</dt><dd>{user.is_active ? 'Aktywne' : 'Nieaktywne'}</dd>
        </dl>
        <Link className="button button--primary" to="/games">Przejdź do lobby ↗</Link>
      </aside>
      <section className="account-ledger" aria-label="Podsumowanie portfela">
        <Ledger />
        <Link to="/wallet">Portfel i pełna historia →</Link>
      </section>
    </div>
  </section>
}
