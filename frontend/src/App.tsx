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
        <Route
          path="slots"
          element={
            <FeaturePlaceholderPage
              title="Automat"
              description="Wynik i rozliczenie spinów będą pochodzić wyłącznie z backendu."
            />
          }
        />
        <Route
          path="wallet"
          element={
            <FeaturePlaceholderPage
              title="Portfel"
              description="Saldo i historia operacji będą widoczne po wdrożeniu portfela. Ta strona nie pokazuje danych demonstracyjnych."
            />
          }
        />
        <Route
          path="history"
          element={
            <FeaturePlaceholderPage
              title="Historia"
              description="Historia rund i transakcji pojawi się po udostępnieniu odpowiednich endpointów."
            />
          }
        />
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
