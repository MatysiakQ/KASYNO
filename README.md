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


Baza danych obejmuje następujące tabele:

| Tabela | Przeznaczenie |
|---|---|
| `users` | Podstawowe dane kont użytkowników |
| `login_sessions` | Sesje logowania, ich aktywność i terminy ważności |
| `user_profiles` | Dodatkowe informacje o profilach użytkowników |
| `wallets` | Aktualne salda portfeli użytkowników |
| `wallet_transactions` | Historia operacji na portfelach |
| `payment_transactions` | Rejestr transakcji płatniczych |
| `game_rounds` | Historia rozegranych rund gier |
| `alembic_version` | Techniczna tabela przechowująca aktualną wersję migracji |

### 2.1. Users

Tabela `users` przechowuje podstawowe dane kont użytkowników.

Najważniejsze pola:

- `id` – identyfikator UUID użytkownika.
- `email` – adres e-mail, unikalny w tabeli.
- `password_hash` – hash hasła użytkownika.
- `is_active` – informacja o aktywności konta.
- `created_at` – data utworzenia konta.

### 2.2. Login Sessions

Tabela `login_sessions` przechowuje informacje o sesjach logowania użytkowników.

Najważniejsze pola:

- `token_hash` – hash tokenu sesji, będący kluczem głównym tabeli.
- `user_id` – identyfikator użytkownika, do którego należy sesja.
- `created_at` – data utworzenia sesji.
- `expires_at` – termin wygaśnięcia sesji.
- `last_used_at` – data ostatniego użycia sesji; pole opcjonalne.

### 2.3. User Profiles

Tabela `user_profiles` przechowuje dodatkowe informacje o użytkownikach.

Najważniejsze pola:

- `user_id` – identyfikator użytkownika, będący jednocześnie kluczem głównym profilu.
- `display_name` – wymagana nazwa wyświetlana użytkownika.
- `phone` – numer telefonu; pole opcjonalne.
- `phone_verified_at` – data potwierdzenia numeru telefonu; pole opcjonalne.
- `created_at` – data utworzenia profilu.
- `updated_at` – data ostatniej aktualizacji profilu.


### 2.4. Wallets

Tabela `wallets` przechowuje aktualne saldo użytkownika.

Najważniejsze pola:

- `user_id` – identyfikator właściciela portfela, będący kluczem głównym tabeli.
- `balance_grosz` – aktualne saldo wyrażone w groszach.
- `updated_at` – data ostatniej aktualizacji salda.


### 2.5. Wallet Transactions

Tabela `wallet_transactions` przechowuje historię operacji finansowych dotyczących portfeli.

Najważniejsze pola:

- `id` – identyfikator transakcji UUID.
- `user_id` – identyfikator użytkownika, którego portfela dotyczy operacja.
- `type` – typ operacji.
- `amount_grosz` – wartość operacji w groszach.
- `balance_after_grosz` – saldo portfela po wykonaniu operacji.
- `operation_id` – identyfikator powiązanej operacji.
- `created_at` – data utworzenia wpisu.


### 2.6. Payment Transactions

Tabela `payment_transactions` przechowuje informacje o transakcjach płatniczych.

Najważniejsze pola:

- `id` – identyfikator transakcji UUID.
- `user_id` – identyfikator użytkownika.
- `provider` – nazwa dostawcy płatności.
- `provider_transaction_id` – identyfikator transakcji u dostawcy; pole opcjonalne.
- `idempotency_key` – unikalny klucz idempotencji.
- `amount_grosz` – kwota transakcji w groszach.
- `currency` – waluta transakcji, aktualnie ograniczona do PLN.
- `status` – aktualny status transakcji.
- `created_at` – data utworzenia transakcji.
- `updated_at` – data ostatniej aktualizacji.
- `paid_at` – data opłacenia transakcji; pole opcjonalne.

Obsługiwane statusy transakcji:

- `pending` – oczekująca.
- `processing` – w trakcie przetwarzania.
- `succeeded` – zakończona powodzeniem.
- `failed` – zakończona niepowodzeniem.
- `cancelled` – anulowana.
- `refunded` – zwrócona.

### 2.7. Game Rounds

Tabela `game_rounds` przechowuje informacje o rozegranych rundach gier.

Najważniejsze pola:

- `id` – identyfikator rundy UUID.
- `user_id` – identyfikator użytkownika, którego portfela dotyczy runda.
- `game` – identyfikator lub nazwa gry.
- `idempotency_key` – klucz idempotencji rundy.
- `stake_grosz` – wysokość stawki w groszach.
- `payout_grosz` – wysokość wypłaty w groszach.
- `balance_after_grosz` – saldo po zakończeniu rundy.
- `result` – wynik rundy przechowywany w formacie JSON, a w PostgreSQL jako JSONB.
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