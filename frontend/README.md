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

Token jest przechowywany tylko w pamięci aplikacji. Odświeżenie strony wymaga ponownego logowania. Nie ma refresh tokenów ani ciasteczek. Lobby (/games) prowadzi do automatu 3×3. Trasy /slots, /wallet i /history wymagają zalogowania. API gry i portfela jest dostępne na gałęzi backend/site-foundation. Uruchom ten backend na porcie 8000, aby przetestować pełną ścieżkę.

Automat wysyła stawkę w groszach do POST /api/v1/games/slots/spin. Po niepotwierdzonym żądaniu ponawia tę samą rundę z tym samym Idempotency-Key. Karta przeglądarki zachowuje identyfikator nierozstrzygniętego żądania i jego stawkę dla danego użytkownika. Portfel odczytuje saldo i stronicowaną historię z /api/v1/wallet i /api/v1/wallet/transactions. Nowe konto ma domyślnie zerowe saldo. Do testu rozliczenia użyj konta ze środkami w izolowanym środowisku testowym.
Ruletka pod /roulette przyjmuje do 100 zakładów w jednej rundzie. Frontend przekazuje kupon do POST /api/v1/games/roulette/spin i przy ponowieniu zachowuje jego treść oraz Idempotency-Key. Link przy wyniku prowadzi do historii portfela, gdzie wpisy z operation_id równym roundId są wyróżnione.
