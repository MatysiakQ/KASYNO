# Integracja gier — Issue #4 i #5

## Zakres i odpowiedzialność

- Issue #4: ruletka europejska.
- Issue #5: pierwszy slot MVP.
- Właściciel modułów gier: JAK-JAR.
- Moduły gier korzystają z kontraktu `WalletPort`; implementacja rzeczywistego portfela, auth, płatności i migracji pozostaje po stronie ich właścicieli.
- Nie tworzymy równoległego salda ani własnego mechanizmu uwierzytelniania.

## Issue #4 — ruletka europejska

### Zaimplementowane

- Walidacja: straight, split, street, corner, six_line, dozen, column, red_black, odd_even, low_high.
- Losowanie 0–36 po stronie backendu przez `secrets.randbelow(37)`.
- Wypłaty brutto w groszach, ze zwrotem wygrywającej stawki.
- Zero przegrywa zakłady zewnętrzne, dozen i column; zakłady obejmujące zero (np. split/street) rozliczane zgodnie z layoutem.
- `play_roulette` waliduje wszystkie zakłady i limit sumy przed wywołaniem portfela, a następnie przekazuje resolver, stawkę i idempotency key do `WalletPort.settle_game`.
- Testy silnika, walidacji, wypłat i delegowania rozliczenia do portfela.

### Granice

Moduł gry nie implementuje transakcji DB. Atomowość, sprawdzenie salda przed uruchomieniem resolvera, idempotencja oraz trwały zapis historii muszą być zapewnione przez rzeczywistą implementację `WalletPort`. Test z FakeWallet potwierdza delegowanie kontraktu, nie dowodzi atomowości bazy.

Limit 10 000 000 groszy jest prowizoryczny i wymaga potwierdzenia.

## Issue #5 — slot MVP

### Zaimplementowane na branchu `feat/slot-paytable-v1`

- Maszyna `classic-3x3`, paytable V1 i jawne wersjonowanie.
- RNG backendowy oparty na `secrets.randbelow`.
- Ewaluacja środkowego payline, kwoty w groszach, wypłata brutto obejmuje zwrot stawki.
- Serwis `play_slot` deleguje rozliczenie do `WalletPort.settle_game` z idempotency key.
- Testy tabeli wypłat, silnika, serwisu z FakeWallet i empirycznego RTP (100 000 symulowanych spinów).

### Granice

Test FakeWallet sprawdza integrację z portem, nie rzeczywisty stan konta ani transakcję DB. Rzeczywisty portfel musi odmówić rozliczenia przed wywołaniem resolvera, jeśli saldo jest niewystarczające, i musi zapewnić idempotencję oraz trwałą historię. Limity stawek slotów 20–10 000 000 groszy są prowizoryczne.

## Kryteria i pozostałe działania

### Issue #4

- [x] Walidacja typów zakładów i layoutów.
- [x] Wynik generowany backendowo.
- [x] Testy wypłat i przypadków brzegowych.
- [x] Serwis gry deleguje rozliczenie do WalletPort.
- [ ] Potwierdzenie limitu stawki/sumy stawek.
- [ ] Rzeczywista implementacja WalletPort: saldo przed resolverem, atomowy debit/credit, rollback.
- [ ] Potwierdzenie idempotencji i trwałego zapisu historii w rzeczywistym portfelu.
- [ ] Pełne testy integracyjne i zielone CI.

### Issue #5

- [x] Wersjonowana maszyna slotowa i tabela wypłat.
- [x] Backendowy RNG i test statystyczny RTP.
- [x] Serwis gry deleguje rozliczenie do WalletPort.
- [ ] Potwierdzenie limitów stawek.
- [ ] Rzeczywista implementacja WalletPort i test spinu przy niewystarczającym saldzie.
- [ ] Potwierdzenie idempotencji i trwałego zapisu historii.
- [ ] Pełne testy integracyjne i zielone CI.

Nie zamykać issue, dopóki brakujące kryteria nie zostaną spełnione i potwierdzone z właścicielem portfela.
