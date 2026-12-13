import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../useAuth'
import { AuthForm } from '../components/AuthForm'

function getRegisteredEmail(state: unknown): string | null {
  if (
    typeof state === 'object' &&
    state !== null &&
    'registeredEmail' in state &&
    typeof state.registeredEmail === 'string'
  ) {
    return state.registeredEmail
  }
  return null
}

export function LoginPage() {
  const { login, expired } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const registeredEmail = getRegisteredEmail(location.state)

  return (
    <section className="auth-panel">
      <p className="eyebrow">Witamy ponownie</p>
      <h1>Zaloguj się</h1>
      <p className="auth-intro">
        Zaloguj się adresem e-mail i hasłem, aby kontynuować.
      </p>
      {expired && <p className="form-message" role="status">Twoja sesja wygasła. Zaloguj się ponownie, aby kontynuować.</p>}
      {registeredEmail && (
        <p className="form-message form-message--success" role="status">
          Konto {registeredEmail} zostało utworzone. Możesz się zalogować.
        </p>
      )}
      <AuthForm
        mode="login"
        onSubmit={async (credentials) => {
          await login(credentials)
          navigate(['/account', '/roulette', '/slots', '/wallet', '/history'].includes(location.state?.from) ? location.state.from : '/account', { replace: true })
        }}
      />
      <p className="auth-switch">
        Nie masz konta? <Link to="/register" state={{ from: location.state?.from }}>Utwórz konto</Link>
      </p>
    </section>
  )
}
