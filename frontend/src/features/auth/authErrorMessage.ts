import { ApiError } from '../../shared/api/http'

export function authErrorMessage(error: unknown, mode: 'login' | 'register'): string {
  if (error instanceof TypeError) return 'Nie udało się połączyć. Sprawdź połączenie i spróbuj ponownie.'
  if (error instanceof ApiError) {
    if (error.status === 401) return 'Sprawdź adres e-mail i hasło, a następnie spróbuj ponownie.'
    if (error.status === 409 && mode === 'register') return 'Ten adres e-mail jest już zajęty. Spróbuj się zalogować.'
    if (error.status === 422) return 'Sprawdź adres e-mail i długość hasła (12–128 znaków).'
  }
  return 'Nie udało się obsłużyć żądania. Spróbuj ponownie za chwilę.'
}
