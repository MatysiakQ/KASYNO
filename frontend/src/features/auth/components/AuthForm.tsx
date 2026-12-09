import { useState, type FormEvent } from 'react'
import type { Credentials } from '../types'

interface AuthFormProps {
  mode: 'login' | 'register'
  onSubmit(credentials: Credentials): Promise<void>
}

export function AuthForm({ mode, onSubmit }: AuthFormProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setErrorMessage(null)
    setIsSubmitting(true)

    try {
      await onSubmit({ email, password })
    } catch (error) {
      setErrorMessage(
        error instanceof Error
          ? error.message
          : 'Wystąpił nieoczekiwany błąd.',
      )
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <form className="auth-form" onSubmit={handleSubmit}>
      <div className="auth-provider">
        <button
          aria-describedby="google-auth-note"
          className="button button--google"
          disabled
          type="button"
        >
          <span aria-hidden="true" className="auth-provider__icon">
            G
          </span>
          <span>Kontynuuj z Google</span>
          <span className="auth-provider__badge">Wkrótce</span>
        </button>
        <p className="auth-provider__note" id="google-auth-note">
          Ta opcja nie jest jeszcze dostępna.
        </p>
      </div>
      <div aria-hidden="true" className="auth-divider">
        <span>lub przez e-mail</span>
      </div>
      <label className="form-field">
        Adres e-mail
        <input
          autoCapitalize="none"
          autoComplete="email"
          maxLength={254}
          name="email"
          onChange={(event) => setEmail(event.target.value)}
          required
          type="email"
          value={email}
        />
      </label>
      <label className="form-field">
        Hasło
        <input
          autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
          maxLength={128}
          minLength={12}
          name="password"
          onChange={(event) => setPassword(event.target.value)}
          required
          type="password"
          value={password}
        />
        {mode === 'register' && (
          <span className="form-field-hint">Użyj od 12 do 128 znaków.</span>
        )}
      </label>
      {errorMessage && (
        <p className="form-message" role="alert">
          {errorMessage}
        </p>
      )}
      <button
        className="button button--primary"
        disabled={isSubmitting}
        type="submit"
      >
        {isSubmitting
          ? 'Chwileczkę...'
          : mode === 'login'
            ? 'Zaloguj się'
            : 'Utwórz konto'}
      </button>
    </form>
  )
}
