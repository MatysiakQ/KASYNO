import { RoulettePage } from './features/games/RoulettePage'
import { SessionRoutes } from './features/auth/SessionRoutes'
import { SlotPage } from './features/games/SlotPage'
import { WalletPage } from './features/wallet/WalletPage'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from './app/AppShell'
import { GamesLobbyPage } from './features/games/GamesLobbyPage'
import { HomePage } from './features/home/HomePage'
import { LoginPage } from './features/auth/pages/LoginPage'
import { RegisterPage } from './features/auth/pages/RegisterPage'
import { AccountPage } from './features/auth/AccountPage'

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<HomePage />} />
        <Route path="games" element={<GamesLobbyPage />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route element={<SessionRoutes />}>
          <Route path="account" element={<AccountPage />} />
          <Route path="roulette" element={<RoulettePage />} />
          <Route path="slots" element={<SlotPage />} />
          <Route path="wallet" element={<WalletPage />} />
          <Route path="history" element={<WalletPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
