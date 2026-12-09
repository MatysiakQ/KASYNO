# Frontend

Frontend aplikacji KASYNO oparty na React, TypeScript i Vite. Kod jest dzielony według obszarów aplikacji (`features`), wspólnych elementów (`shared`) i konfiguracji aplikacji (`app`).

## Uruchomienie lokalne

Wymagany Node.js 24 i npm:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

Serwer Vite udostępnia aplikację pod adresem `http://localhost:5173` i przekazuje żądania `/api` do backendu pod `http://localhost:8000`.

## Kontrole jakosci

Uruchamiaj przed otwarciem Pull Requesta:

```powershell
npm run lint
npm run typecheck
npm test
npm run build
```

Te same kontrole frontendu działają w GitHub Actions dla Pull Requestów oraz pushy do gałęzi `frontend/**`. Backendowe kontrole CI pozostają bez zmian.

## Konfiguracja API

`VITE_API_BASE_URL` wskazuje prefiks API i domyślnie ma wartość `/api/v1`. Lokalnie Vite proxy kieruje `/api` do backendu. W innym środowisku ustaw adres API zgodny z konfiguracją CORS backendu.

Klient auth odwzorowuje aktualne kontrakty:

- `POST /auth/register` i `POST /auth/login`: `email`, `password`,
- odpowiedz logowania: `access_token`, `token_type`, `expires_in`,
- `POST /auth/logout`: naglowek `Authorization: Bearer <access_token>`,
- `GET /users/me`: `id`, `email`, `is_active`.

Token jest przechowywany tylko w pamięci aplikacji. Odświeżenie strony wymaga ponownego logowania. Nie ma refresh tokenów ani ciasteczek. Gry, portfel, płatności i panel administratora pozostają niedostępnymi obszarami do implementacji po uzgodnieniu kontraktów backendu.
