import { useOutletContext } from 'react-router-dom'
import { useAuth } from './useAuth'
import { ApiError } from '../../shared/api/http'

export function useSession() {
  const { token, userId } = useOutletContext<{ token: string; userId: string }>()
  const { expireSession } = useAuth()
  function handleError(error: unknown) {
    if (error instanceof ApiError && error.status === 401) expireSession(token)
  }
  return { token, userId, handleError, expireSession }
}
