# Integracja gier — Issue #4 i #5

## Zakres i odpowiedzialność

Ten dokument opisuje stan modułów gier oraz granice integracji. Nie przenosi odpowiedzialności za portfel, uwierzytelnianie, płatności ani migracje na właściciela modułów gier.

- Issue #4: ruletka europejska.
- Issue #5: pierwszy slot MVP.
- Właściciel modułów gier: JAK-JAR.
- Implementacja portfela i kontrakt rozliczeń: do uzgodnienia z właścicielem portfela.
- Użytkownik gry powinien pochodzić ze wspólnego mechanizmu uwierzytelniania backendu; moduły gier nie implementują własnego auth.

## Issue #4 — ruletka europejska

### Zaimplementowane w branchu

- Walidacja zakładów: straight, split, street, corner, six_line, dozen, column, red_black, odd_even, low_high.
- Wynik 0–36 generowany przez `secrets.randbelow(37)`.
- Wypłaty brutto w całkowitych groszach, ze zwrotem stawki.
- Zero przegrywa red/black, odd/even, low/high, dozen i column.
- Serwis domenowy waliduje wszystkie zakłady przed losowaniem i wylicza stawkę, wypłatę brutto oraz wynik netto.
- Testy jednostkowe wypłat, walidacji i serwisu.

### Granice obecnej implementacji

`play_round` jest serwisem domenowym, a nie transakcją portfela. Nie pobiera stawki, nie sprawdza salda, nie zapisuje historii i nie wypłaca środków. Samo obliczenie wyniku nie spełnia kryterium atomowego rozliczenia z Issue #4.

### Warunki integracji z portfelem

Przed implementacją adaptera należy uzgodnić z właścicielem portfela:

1. Jak identyfikowany jest użytkownik (typ i źródło user ID).
2. Czy portfel udostępnia jedną operację rozliczenia rundy, czy rezerwację stawki i finalizację.
3. Jak przekazywane są: kwota stawki, wypłata brutto, identyfikator gry i identyfikator rundy.
4. Jak działa idempotency key i jaki jest zakres jego unikalności.
5. Jak portfel gwarantuje atomowość: sprawdzenie salda, obciążenie i ewentualna wypłata.
6. Jak zwracane są błędy: brak środków, powtórzony klucz, konflikt, niedostępność portfela.
7. Czy i gdzie zapisywana jest historia gry oraz kto jest właścicielem jej schematu.

Nie należy implementować tych zachowań lokalnie w module gry ani tworzyć równoległego salda.

## Issue #5 — slot MVP

### Stan znany z dotychczasowej pracy

Branch `feat/slot-paytable-v1` zawiera maszynę `classic-3x3`, paytable V1, RNG oparty na `secrets.randbelow`, ewaluację środkowego rzędu, kwoty w groszach oraz serwis korzystający z abstrakcji portfela i testów z FakeWallet.

### Pozostałe warunki

- Potwierdzić biznesowe limity stawek; obecne 20–10 000 000 groszy są prowizoryczne.
- Uzgodnić i wdrożyć adapter do rzeczywistego portfela, bez przejmowania jego implementacji.
- Zagwarantować, że spin nie rozpocznie się bez środków.
- Uzgodnić zapis historii rund i idempotencję.
- Zachować wersjonowanie paytable: zmiana wag lub mnożników oznacza nową wersję.
- Zachować test statystyczny RNG/RTP i opisać metodę oraz tolerancję.

## Kryteria przed zamknięciem issue

### Issue #4

- [x] Walidacja i wypłaty w logice domenowej.
- [x] Wynik ruletki generowany po stronie backendu.
- [x] Testy logiki wypłat i przypadków granicznych dodane.
- [ ] Integracja z rzeczywistym portfelem.
- [ ] Atomowe rozliczenie z idempotency key.
- [ ] Trwały zapis historii rund, jeśli wymagany przez uzgodniony kontrakt.
- [ ] Pełne testy integracyjne i CI.

### Issue #5

- [x] Pierwsza wersja logiki slotów i paytable dodana na osobnym branchu.
- [x] Testy jednostkowe oraz test statystyczny dodane.
- [ ] Potwierdzenie limitów stawek.
- [ ] Integracja z rzeczywistym portfelem.
- [ ] Udowodnienie blokady spinu bez środków na rzeczywistym portfelu.
- [ ] Idempotencja i zapis historii zgodnie z kontraktem.
- [ ] Pełne testy integracyjne i CI.

## Zasady pracy

- Nie modyfikować modułów auth, payments, wallet ani migracji bez uzgodnienia z ich właścicielami.
- Nie nadpisywać cudzych plików; sprawdzać aktualny branch i historię przed zmianą.
- Moduły gier powinny zależeć od jawnego portu/interfejsu, a nie implementacji portfela.
- Nie zamykać Issue #4 ani #5, dopóki wszystkie kryteria akceptacji nie są spełnione.
- Testy lokalne i CI raportować oddzielnie; nie deklarować wyniku testów bez faktycznego uruchomienia.
