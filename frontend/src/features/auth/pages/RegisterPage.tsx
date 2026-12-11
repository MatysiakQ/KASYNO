import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../useAuth'
import { AuthForm } from '../components/AuthForm'

export function RegisterPage() {
  const { register } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()

  return (
    <section className="auth-panel">
      <p className="eyebrow">Dołącz do KASYNO</p>
      <h1>Utwórz konto</h1>
      <p className="auth-intro">
        Załóż konto, podając adres e-mail i bezpieczne hasło.
      </p>
      <AuthForm
        mode="register"
        onSubmit={async (credentials) => {
          const user = await register(credentials)
          navigate('/login', {
            replace: true,
            state: { registeredEmail: user.email, from: location.state?.from },
          })
        }}
      />
      <p className="auth-switch">
        Masz już konto? <Link to="/login" state={{ from: location.state?.from }}>Zaloguj się</Link>
      </p>
    </section>
  )
}
