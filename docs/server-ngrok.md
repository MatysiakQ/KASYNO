# Serwer testowy zespołu (Docker + ngrok, auto-aktualizacja z gita)

Pod jednym adresem ngrok działa frontend (React) i API: Caddy serwuje zbudowany frontend, a `/api`, `/docs`, `/openapi.json` i `/health` przekazuje do backendu. Backend bierzemy z `DEPLOY_BRANCH`, frontend z `FRONTEND_BRANCH` (domyślnie ta sama gałąź). Gdy w gałęzi frontendu nie ma `frontend/package.json`, ngrok kieruje prosto do backendu.

Serwer domowy trzyma najnowszą wersję gałęzi `backend/site-foundation` pod stałym publicznym adresem ngrok. Co 2 minuty timer systemd uruchamia `infra/scripts/auto-update.sh`. Jeśli na gałęzi jest nowy commit, skrypt:

1. przełącza kopię repo na ten commit,
2. buduje obraz backendu,
3. robi kopię bazy,
4. uruchamia migracje,
5. podmienia backend i czeka na healthcheck.

Jeśli healthcheck nie przejdzie, wraca do poprzedniej wersji i nie próbuje ponownie tego samego commita. Ponowi dopiero przy nowym commicie albo po uruchomieniu z `--force`. Baza (PostgreSQL) działa w kontenerze obok i nie wymaga osobnej konfiguracji.

To serwer do testów, nie produkcja. Kod z gałęzi trafia na Twój komputer automatycznie, więc pushować na nią powinni tylko członkowie zespołu.

## Jednorazowa konfiguracja

```bash
# 1. Docker z Compose v2 (Linux Mint / Ubuntu); wyloguj się i zaloguj po dodaniu do grupy
sudo apt install docker.io docker-compose-v2
sudo usermod -aG docker "$USER"

# 2. Kopia repo (tylko do odczytu, nie pracuj w niej)
sudo mkdir -p /opt/kasyno && sudo chown "$USER" /opt/kasyno
git clone --branch backend/site-foundation https://github.com/MatysiakQ/KASYNO.git /opt/kasyno
```

3. ngrok: załóż konto i skopiuj authtoken (dashboard.ngrok.com → Your Authtoken). Darmowy plan daje jedną stałą domenę typu `xxx.ngrok-free.app` (zakładka Domains).

4. Plik środowiska poza repo: `sudo mkdir /etc/kasyno && sudo nano /etc/kasyno/server.env`, potem `sudo chown $USER /etc/kasyno/server.env && chmod 600 /etc/kasyno/server.env`:

```env
POSTGRES_USER=kasyno
POSTGRES_PASSWORD=<długie losowe hasło: openssl rand -hex 24>
POSTGRES_DB=kasyno
DATABASE_URL=postgresql+psycopg://kasyno:<to samo hasło>@postgres:5432/kasyno
CORS_ORIGINS=["https://<twoja-domena>.ngrok-free.app"]
STARTING_BALANCE_GROSZ=0
NGROK_AUTHTOKEN=<authtoken>
NGROK_URL=<twoja-domena>.ngrok-free.app
```

5. Pierwsze uruchomienie ręcznie (żeby zobaczyć błędy):

```bash
DEPLOY_ENV_FILE=/etc/kasyno/server.env /opt/kasyno/infra/scripts/auto-update.sh --force
curl https://<twoja-domena>.ngrok-free.app/health/ready   # {"status":"ok"}
```

Dokumentacja API (Swagger) jest pod `https://<twoja-domena>.ngrok-free.app/docs`.

6. Timer, który robi to co 2 minuty:

```bash
sudo cp /opt/kasyno/infra/systemd/kasyno-update.* /etc/systemd/system/
sudo sed -i "s/User=CHANGE_ME/User=$USER/" /etc/systemd/system/kasyno-update.service
sudo systemctl daemon-reload
sudo systemctl enable --now kasyno-update.timer
```

## Na co dzień

- Logi wdrożeń: `journalctl -u kasyno-update -f`
- Stan kontenerów: `cd /opt/kasyno && GIT_SHA=x docker compose --env-file /etc/kasyno/server.env -f infra/compose.server.yaml ps`
- Logi backendu: to samo z `logs -f backend`
- Wymuszenie przebudowy: `sudo systemctl start kasyno-update` nic nie zrobi bez zmian, więc użyj ręcznego polecenia z punktu 5 z `--force`
- Panel ngrok z ruchem na żywo (tylko z serwera): http://localhost:4040
- Kopie bazy: `/opt/kasyno/backups`, zostaje 14 ostatnich

## Ograniczenia

- Darmowy ngrok ma limity miesięczne (ok. 20 tys. zapytań, 1 GB transferu). Przeglądarka przy pierwszym wejściu dostaje stronę ostrzegawczą ngrok. Zapytania z kodu omijają ją nagłówkiem `ngrok-skip-browser-warning: 1`, a frontend z innej domeny będzie musiał go dodawać (wtedy trzeba też dopisać ten nagłówek do CORS w backendzie).
- Logowanie nie ma jeszcze limitu prób, a adres jest publiczny. Nie zakładajcie kont z prawdziwymi hasłami.
- Nie ma prawdziwych pieniędzy: saldo pochodzi tylko z `STARTING_BALANCE_GROSZ` i wyników gier.
