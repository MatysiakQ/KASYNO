import { useState } from 'react'
import { Link, NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../features/auth/useAuth'

const navigation = [
  { to: '/games', label: 'Lobby' },
  { to: '/roulette', label: 'Ruletka' },
  { to: '/slots', label: 'Automat' },
  { to: '/wallet', label: 'Portfel' },
  { to: '/history', label: 'Historia' },
]

export function AppShell() {
  const { isAuthenticated, logout, user } = useAuth()
  const [logoutError, setLogoutError] = useState<string | null>(null)

  async function handleLogout() {
    setLogoutError(null)
    try {
      await logout()
    } catch (error) {
      setLogoutError(
        error instanceof Error ? error.message : 'Nie udało się wylogować.',
      )
    }
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="header-inner">
          <Link className="brand" to="/" aria-label="KASYNO - strona główna">
            <span className="brand-mark" aria-hidden="true">
              K
            </span>
            <span>KASYNO</span>
          </Link>
          <nav className="main-nav" aria-label="Nawigacja główna">
            {navigation.map((item) => (
              <NavLink
                className={({ isActive }) =>
                  isActive ? 'nav-link active' : 'nav-link'
                }
                key={item.to}
                to={item.to}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
          <div className="header-actions">
            {isAuthenticated ? (
              <>
                <span className="header-user">{user?.email}</span>
                <Link className="header-link" to="/account">
                  Konto
                </Link>
                <button
                  className="button button--quiet"
                  onClick={handleLogout}
                  type="button"
                >
                  Wyloguj
                </button>
              </>
            ) : (
              <>
                <Link className="header-link" to="/login">
                  Zaloguj
                </Link>
                <Link className="button button--primary" to="/register">
                  Utwórz konto
                </Link>
              </>
            )}
          </div>
        </div>
      </header>
      <main className="page-container">
        {logoutError && (
          <p className="form-message" role="alert">
            {logoutError}
          </p>
        )}
        <Outlet />
      </main>
      <footer className="site-footer">
        <div className="footer-inner">
          <span>KASYNO · Aplikacja w trakcie tworzenia</span>
          <span className="footer-note">Wyniki gier rozstrzyga backend</span>
        </div>
      </footer>
    </div>
  )
}
