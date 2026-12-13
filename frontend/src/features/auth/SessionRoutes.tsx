import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from './useAuth'

export function SessionRoutes() {
  const { accessToken, user } = useAuth()
  const { pathname, search } = useLocation()
  return accessToken && user
    ? <Outlet key={user.id} context={{ token: accessToken, userId: user.id }} />
    : <Navigate to="/login" replace state={{ from: pathname + search }} />
}
