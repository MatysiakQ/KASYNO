import { useEffect, useState, type FormEvent } from 'react'
import type { Credentials } from '../types'
import type { PasswordStrengthResult } from '../passwordStrength'

const passwordStrengthLabels = [
  'Bardzo słabe',
  'Słabe',
  'Umiarkowane',
  'Silne',
  'Bardzo silne',
] as const

type PasswordStrengthState =
  | { status: 'idle' | 'checking' | 'error' }
  | { status: 'ready'; result: PasswordStrengthResult }

interface AuthFormProps {
  mode: 'login' | 'register'
  onSubmit(credentials: Credentials): Promise<void>
}

export function AuthForm({ mode, onSubmit }: AuthFormProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [strengthState, setStrengthState] = useState<PasswordStrengthState>({
    status: 'idle',
  })

  const passwordIsTooShort =
    mode === 'register' && password.length > 0 && password.length < 12
  const passwordsDoNotMatch =
    mode === 'register' &&
    confirmPassword.length > 0 &&
    password !== confirmPassword

  useEffect(() => {
    if (mode !== 'register' || password.length === 0) {
      setStrengthState({ status: 'idle' })
      return
    }

    let cancelled = false
    setStrengthState({ status: 'checking' })
    const timeout = setTimeout(() => {
      void import('../passwordStrength')
        .then(({ checkPasswordStrength }) => {
          if (!cancelled) {
            setStrengthState({
              status: 'ready',
              result: checkPasswordStrength(password, email ? [email] : []),
            })
          }
        })
        .catch(() => {
          if (!cancelled) {
            setStrengthState({ status: 'error' })
          }
        })
    }, 250)

    return () => {
      cancelled = true
      clearTimeout(timeout)
    }
  }, [email, mode, password])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setErrorMessage(null)
    if (mode === 'register' && password !== confirmPassword) {
      return
    }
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
      <label className="form-field">
        Adres e-mail
        <input
          autoCapitalize="none"
          autoComplete="email"
          maxLength={254}
          name="email"
          onChange={(event) => {
            setEmail(event.target.value)
            setErrorMessage(null)
          }}
          required
          type="email"
          value={email}
        />
      </label>
      <label className="form-field">
        Hasło
        <input
          autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
          aria-describedby={passwordIsTooShort ? 'password-length-hint' : undefined}
          aria-invalid={passwordIsTooShort}
          maxLength={128}
          minLength={12}
          name="password"
          onChange={(event) => {
            setPassword(event.target.value)
            setErrorMessage(null)
          }}
          required
          type="password"
          value={password}
        />
        {passwordIsTooShort && (
          <span className="form-field-hint" id="password-length-hint">
            Hasło musi mieć co najmniej 12 znaków.
          </span>
        )}
      </label>
      {mode === 'register' && password.length > 0 && (
        <div className="password-strength-container">
          {strengthState.status === 'checking' && (
            <p className="password-strength__status" role="status">
              Sprawdzam siłę hasła...
            </p>
          )}
          {strengthState.status === 'error' && (
            <p className="password-strength__status" role="status">
              Nie udało się ocenić siły hasła. Możesz nadal kontynuować.
            </p>
          )}
          {strengthState.status === 'ready' &&
            (() => {
              const { result } = strengthState
              const label = passwordStrengthLabels[result.score]
              const feedback = result.warning ?? result.suggestions[0]

              return (
                <div
                  className={`password-strength password-strength--${result.score}`}
                >
                  <div
                    aria-label="Siła hasła"
                    aria-valuemax={4}
                    aria-valuemin={0}
                    aria-valuenow={result.score}
                    aria-valuetext={label}
                    className="password-strength__meter"
                    role="meter"
                  >
                    {passwordStrengthLabels.map((_, index) => (
                      <span
                        className={
                          index <= result.score
                            ? 'password-strength__segment is-filled'
                            : 'password-strength__segment'
                        }
                        key={index}
                      />
                    ))}
                  </div>
                  <p aria-live="polite" className="password-strength__summary">
                    <span>Siła hasła</span>
                    <strong>{label}</strong>
                  </p>
                  {feedback && (
                    <p className="password-strength__feedback">{feedback}</p>
                  )}
                </div>
              )
            })()}
        </div>
      )}
      {mode === 'register' && (
        <label className="form-field">
          Potwierdź hasło
          <input
            aria-describedby={
              passwordsDoNotMatch ? 'password-confirmation-error' : undefined
            }
            aria-invalid={passwordsDoNotMatch}
            autoComplete="new-password"
            maxLength={128}
            name="confirmPassword"
            onChange={(event) => {
              setConfirmPassword(event.target.value)
              setErrorMessage(null)
            }}
            required
            type="password"
            value={confirmPassword}
          />
          {passwordsDoNotMatch && (
            <span
              className="form-field-hint form-field-hint--error"
              id="password-confirmation-error"
            >
              Hasła nie są identyczne.
            </span>
          )}
        </label>
      )}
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
      <div aria-hidden="true" className="auth-divider">
        <span>albo</span>
      </div>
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
    </form>
  )
}
