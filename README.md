# KASYNO — backend strony

Branch `backend/site-foundation` obejmuje backend Łukasza i infrastrukturę. Nie zawiera zasad ruletki, automatu, losowania wyników ani kodu frontendu.

## Start lokalny

Wymagane Docker i Docker Compose v2:

```bash
cp .env.example .env
docker compose up --build -d --wait
```

API: http://localhost:8000/docs. Schemat: http://localhost:8000/openapi.json.
Migracje wykonuje osobny kontener przed startem API. Lokalne dane demonstracyjne połączenia nie nadają się na serwer publiczny.

## Działające funkcje

- `POST /api/v1/auth/register` — JSON email, password (12–128 znaków).
- `POST /api/v1/auth/login` — ten sam JSON; zwraca losowy token Bearer ważny domyślnie godzinę.
- `POST /api/v1/auth/logout` — unieważnia bieżący token.
- `GET /api/v1/users/me` — dane zalogowanego użytkownika.
- `GET /api/v1/wallet` — saldo zalogowanego gracza w groszach (`{"balance_grosz": 0, "currency": "PLN"}`).
- `GET /api/v1/wallet/transactions?limit=50&offset=0` — historia operacji portfela, od najnowszej.
- `POST /api/v1/games/roulette/spin` — `{"bets": [{"kind": "straight", "selection": [7], "stake_grosz": 100}, {"kind": "red_black", "selection": "red", "stake_grosz": 50}]}`.
- `POST /api/v1/games/slots/spin` — `{"stake_grosz": 100}` (min. 20).
- Oba wymagają logowania i nagłówka `Idempotency-Key: <UUID>` (nowy na każdy spin, ten sam przy ponowieniu). Odpowiedź: `roundId`, `game`, `bet`, `result`, `payout`, `balance`, `createdAt`. Błędy: 409 brak środków lub klucz użyty do innego zakładu, 422 nieprawidłowy zakład lub stawka.
- `GET /health/live` i `/health/ready` — stan procesu i połączenia z bazą.

Do chronionych endpointów przekazuj `Authorization: Bearer <access_token>`. Token przechowuj w pamięci frontendu; odświeżenie strony wymaga ponownego logowania. Brak refresh tokenów i cookies. Baza zawiera tylko SHA-256 tokena i hasło haszowane Argon2. Sesje mają stały czas ważności i sprawdzają aktywność konta.

## Portfel (Issue #2)

- Kwoty są liczbami całkowitymi w groszach. Rejestracja zakłada portfel z saldem `STARTING_BALANCE_GROSZ` (domyślnie 0, kwota do ustalenia); dodatnie saldo startowe trafia do historii jako `signup_bonus`.
- Tabele: `wallets` (bieżące saldo, `CHECK balance_grosz >= 0`), `wallet_transactions` (historia tylko do dopisywania: typ, kwota ze znakiem, saldo po operacji, `operation_id`), `game_rounds` (rozliczone rundy z wynikiem i kluczem idempotencji).
- `SqlWallet` implementuje `WalletPort.settle_game` z `app/modules/games/wallet_port.py`: blokuje wiersz portfela (`SELECT ... FOR UPDATE`), odrzuca brak środków **przed** `resolve()`, zapisuje stawkę, wypłatę i rundę w jednej transakcji, a przy dowolnym błędzie wycofuje całość.
- Ponowienie z tym samym `idempotency_key`, grą i stawką zwraca zapisany wynik bez obciążenia i bez ponownego losowania. Ten sam klucz z inną grą lub stawką zgłasza `DuplicateGameRequest`.
- Odpowiedź rundy: `roundId`, `game`, `bet`, `result`, `payout`, `balance`, `createdAt` (zgodnie z wiki).
- Routery gier pobierają portfel zależnością `WalletDep` z `app.modules.wallet.router` i przekazują go do `play_roulette` / `play_slot`.

## Zakres i ograniczenia

To fundament do pracy zespołu, nie gotowy system produkcyjny. Płatności i panel admina mają tylko katalogi z opisem planowanej integracji. Nie ma wpłat ani prawdziwych pieniędzy; saldo zmieniają tylko saldo startowe i rozliczenia gier.

Przed publicznym uruchomieniem trzeba dodać rozproszony limit prób logowania/rejestracji, weryfikację emaila, odzyskiwanie konta, role administratorów, czyszczenie wygasłych sesji i audyt działań. Brak automatycznej dezaktywacji kont. Nie wdrażać publicznie bez tych prac. Plik produkcyjny jest szablonem środowiska do skonfigurowania.

## Podział kodu

- Łukasz: `backend/app/modules/auth`, `users`, przyszłe `payments`, `infra`, CI.
- Kacper: uzgadnianie modeli i wspólnej historii `backend/migrations`.
- Dzeju: późniejszy moduł gier; korzysta ze wspólnego `get_current_user`, bez osobnego uwierzytelniania.
- Adam: `frontend` i dokumentacja projektu.
- Łukasz: implementacja portfela (`backend/app/modules/wallet`) i `WalletPort`; Dzeju: kontrakt po stronie gier (`backend/app/modules/games`).

Instrukcje: [praca lokalna](docs/local-development.md), [wdrażanie](docs/deployment.md), [backup](docs/backup-restore.md).
