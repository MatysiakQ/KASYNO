import { SessionRoutes } from './features/auth/SessionRoutes'
import { SlotPage } from './features/games/SlotPage'
import { WalletPage } from './features/wallet/WalletPage'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from './app/AppShell'
import { GamesLobbyPage } from './features/games/GamesLobbyPage'
import { HomePage } from './features/home/HomePage'
import { LoginPage } from './features/auth/pages/LoginPage'
import { RegisterPage } from './features/auth/pages/RegisterPage'
import { FeaturePlaceholderPage } from './shared/components/FeaturePlaceholderPage'

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<HomePage />} />
        <Route path="games" element={<GamesLobbyPage />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route
          path="roulette"
          element={
            <FeaturePlaceholderPage
              title="Ruletka"
              description="Ruletka europejska zostanie podłączona po przygotowaniu kontraktu gry po stronie backendu."
            />
          }
        />
        <Route element={<SessionRoutes />}>
          <Route path="slots" element={<SlotPage />} />
          <Route path="wallet" element={<WalletPage />} />
          <Route path="history" element={<WalletPage />} />
        </Route>
        <Route
          path="account"
          element={
            <FeaturePlaceholderPage
              title="Konto"
              description="Ustawienia konta będą dostępne po ustaleniu i wdrożeniu ich kontraktu backendowego."
            />
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
