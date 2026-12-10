# Współpraca przy projekcie

## Zanim zaczniesz

1. Wybierz issue ze statusu `Ready` na tablicy.
2. Sprawdź kryteria akceptacji i zależności.
3. Przypisz issue sobie i utwórz krótką gałąź roboczą, np. `feat/roulette-bets` albo `fix/wallet-race-condition`.
4. Jeśli zakres jest niejasny, dopisz komentarz do issue zamiast zgadywać.

## Gałęzie i Pull Requesty

- Na gałęziach roboczych i integracyjnych można swobodnie pushować i łączyć pracę; nie zastępują one jednak weryfikacji przed `main`.
- Gdy zmiany są gotowe do włączenia, otwórz PR z gałęzi roboczej lub integracyjnej do `main`.
- PR do `main` powinien opisywać zakres, powiązane issue, sposób testowania i ewentualne migracje.
- Merge do `main` wymaga zatwierdzenia przez inną osobę oraz przejścia wymaganych checków. Po nowych commitach wymagane jest ponowne review, a wątki review muszą być rozwiązane.
- `Done` oznacza merge do `main` po przejściu wymaganej weryfikacji, nie samo zakończenie pracy ani merge do gałęzi integracyjnej.

## Zasady domenowe

- Wynik gry zawsze rozstrzyga backend.
- Frontend nie jest źródłem prawdy dla salda, zakładu ani wypłaty.
- Każda zmiana portfela musi być atomowa i audytowalna.
- Nie dodajemy prawdziwych płatności bez osobnej decyzji zakresowej i analizy prawnej.
