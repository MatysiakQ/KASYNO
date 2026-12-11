# KASYNO – backend database

> **Status: WERSJA TESTOWA / WSTĘPNA**
>
> Warstwa bazy danych jest na wczesnym etapie produkcji. Nie reprezentuje ona finalnego produktu, lecz ciągle rozwijający się element. 

## 1. Wymagania

Aktualnie baza danych wykorzystuje:

- **Python** – wersja `>=3.14,<3.15`
- **PostgreSQL** – relacyjna baza danych
- **SQLAlchemy 2** – modele i komunikacja z bazą danych
- **Alembic** – zarządzanie migracjami struktury bazy
- **Psycopg 3** – sterownik PostgreSQL
- **Pydantic Settings** – konfiguracja środowiska


## 2. Aktualna struktura bazy danych

Baza obejmuje następujące tabele:

| Tabela | Przeznaczenie |
|---|---|
| `users` | Dane kont użytkowników |
| `login_sessions` | Sesje logowania i ich terminy ważności |
| `user_profiles` | Dodatkowe informacje o profilach użytkowników |
| `wallets` | Salda portfeli użytkowników |
| `wallet_transactions` | Historia operacji na portfelach |
| `payment_transactions` | Rejestr transakcji płatniczych |
| `game_rounds` | Historia rozegranych rund gier |
| `alembic_version` | Techniczna tabela wersji migracji |

### 2.1. Users

Tabela `users` przechowuje podstawowe dane kont użytkowników.

Najważniejsze pola:

- `id` – identyfikator UUID użytkownika.
- `email` – adres e-mail, unikalny w tabeli.
- `password_hash` – hash hasła.
- `is_active` – informacja o aktywności konta.
- `created_at` – data utworzenia konta.

### 2.2. Login Sessions

Tabela `login_sessions` przechowuje informacje o sesjach logowania.

Najważniejsze pola:

- `token_hash` – hash tokenu sesji.
- `user_id` – identyfikator użytkownika.
- `expires_at` – termin wygaśnięcia sesji.

Tabela posiada powiązanie z `users`. Usunięcie użytkownika powoduje usunięcie powiązanych sesji.

### 2.3. User Profiles

Tabela `user_profiles` przechowuje dodatkowe informacje o użytkowniku.

Najważniejsze pola:

- `user_id` – identyfikator użytkownika.
- `display_name` – nazwa wyświetlana.
- `phone` – numer telefonu.
- `phone_verified_at` – data potwierdzenia numeru telefonu.
- `created_at` – data utworzenia profilu.
- `updated_at` – data ostatniej aktualizacji.

### 2.4. Wallets

Tabela `wallets` przechowuje aktualne saldo użytkownika.

Najważniejsze pola:

- `user_id` – identyfikator właściciela portfela.
- `balance_grosz` – aktualne saldo wyrażone w groszach.
- `updated_at` – data ostatniej aktualizacji.

Saldo jest przechowywane jako liczba całkowita w groszach. Tabela posiada ograniczenie uniemożliwiające zapisanie ujemnego salda.

### 2.5. Wallet Transactions

Tabela `wallet_transactions` przechowuje historię operacji finansowych dotyczących portfeli.

Najważniejsze pola:

- `id` – identyfikator transakcji.
- `user_id` – identyfikator użytkownika.
- `type` – typ operacji.
- `amount_grosz` – wartość operacji w groszach.
- `balance_after_grosz` – saldo po wykonaniu operacji.
- `operation_id` – identyfikator operacji.
- `created_at` – data utworzenia wpisu.

Aktualnie obsługiwane typy operacji:

- `signup_bonus`
- `game_stake`
- `game_payout`
- `deposit`
- `deposit_refund`
- `chargeback`
- `admin_adjustment`

### 2.6. Payment Transactions

Tabela `payment_transactions` przechowuje informacje o transakcjach płatniczych.

Najważniejsze pola:

- `id` – identyfikator transakcji.
- `user_id` – identyfikator użytkownika.
- `provider` – dostawca płatności.
- `provider_transaction_id` – identyfikator transakcji u dostawcy.
- `idempotency_key` – klucz idempotencji.
- `amount_grosz` – kwota w groszach.
- `currency` – waluta, aktualnie ograniczona do PLN.
- `status` – status transakcji.
- `created_at` – data utworzenia.
- `updated_at` – data aktualizacji.

### 2.7. Game Rounds

Tabela `game_rounds` przechowuje informacje o rozegranych rundach.

Najważniejsze pola:

- `id` – identyfikator rundy.
- `user_id` – identyfikator użytkownika.
- `game` – identyfikator lub nazwa gry.
- `idempotency_key` – klucz idempotencji.
- `stake_grosz` – wysokość stawki w groszach.
- `payout_grosz` – wysokość wypłaty w groszach.
- `balance_after_grosz` – saldo po zakończeniu rundy.
- `result` – wynik rundy przechowywany w formacie JSON/JSONB.
- `created_at` – data rozegrania rundy.
## 3. Uruchomienie lokalnej bazy PostgreSQL

Do lokalnych testów wykorzystywany jest PostgreSQL 17 uruchomiony w Dockerze.

Przykładowe polecenie:

```bash
docker run --name kasyno-db-test \
  -e POSTGRES_USER=kasyno \
  -e POSTGRES_PASSWORD=local-test-password \
  -e POSTGRES_DB=kasyno_test \
  -p 5433:5432 \
  -v kasyno_postgres_data:/var/lib/postgresql/data \
  -d postgres:17
```

Parametry:

- Nazwa kontenera: `kasyno-db-test`
- Użytkownik: `kasyno`
- Baza danych: `kasyno_test`
- Port hosta: `5433`
- Stały wolumen: `/var/lib/postgresql/data`
- Port PostgreSQL wewnątrz kontenera: `5432`

Powyższe polecenie przedstawia przykładową konfigurację. Nie stanowi docelowej konfiguracji produkcyjnej.

## 4. Migracje Alembic

Projekt wykorzystuje Alembic do kontrolowania zmian struktury bazy danych. 

### Sprawdzenie aktualnej rewizji

```bash
alembic current
```

### Zastosowanie wszystkich migracji

```bash
alembic upgrade head
```

### Cofnięcie ostatniej migracji

```bash
alembic downgrade -1
```