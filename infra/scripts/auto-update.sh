#!/usr/bin/env bash
# Pobiera nowe commity z gałęzi i wdraża je na serwer testowy (infra/compose.server.yaml).
# Bez nowych commitów i z działającym backendem nic nie robi, więc można go puszczać co kilka minut.
# Commit, którego nie udało się wdrożyć (build, migracja, healthcheck), nie jest ponawiany
# do czasu nowego commita albo uruchomienia z --force.
#
#   DEPLOY_ENV_FILE=/etc/kasyno/server.env infra/scripts/auto-update.sh          # tylko gdy są zmiany
#   DEPLOY_ENV_FILE=/etc/kasyno/server.env infra/scripts/auto-update.sh --force  # przebuduj i tak
#
# Zmienne: DEPLOY_ENV_FILE (wymagana), DEPLOY_BRANCH (domyślnie backend/site-foundation),
# BACKUP_DIR (domyślnie <repo>/backups), KEEP_BACKUPS (domyślnie 14).
#
# Całość siedzi w main(): bash wczytuje funkcję w całości, zanim ją wykona, więc git checkout,
# który podmienia ten plik w trakcie działania, nie psuje bieżącego przebiegu.

main() {
  set -euo pipefail
  local repo branch env_file force
  repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
  branch="${DEPLOY_BRANCH:-backend/site-foundation}"
  env_file="${DEPLOY_ENV_FILE:?Ustaw DEPLOY_ENV_FILE na pełną ścieżkę pliku .env serwera}"
  force="${1:-}"
  cd "$repo"

  # Jeden przebieg naraz (timer + ręczne uruchomienie).
  exec 9>"${XDG_RUNTIME_DIR:-/tmp}/kasyno-auto-update.lock"
  if ! flock -n 9; then
    log "Inne wdrożenie trwa, pomijam."
    return 0
  fi

  if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
    log "BŁĄD: w $repo są niezacommitowane zmiany w śledzonych plikach. Nie nadpisuję ich."
    return 1
  fi

  git fetch --quiet origin "$branch"
  local target deployed failed state_dir
  target="$(git rev-parse FETCH_HEAD)"
  state_dir="$(git rev-parse --absolute-git-dir)"
  deployed="$(cat "$state_dir/kasyno-deployed" 2>/dev/null || true)"
  failed="$(cat "$state_dir/kasyno-failed" 2>/dev/null || true)"

  export GIT_SHA="${deployed:0:12}"
  GIT_SHA="${GIT_SHA:-none}"
  local -a compose=(docker compose --env-file "$env_file" -f infra/compose.server.yaml)
  local running
  running="$("${compose[@]}" ps --status running --quiet backend 2>/dev/null || true)"

  if [[ "$force" != "--force" ]]; then
    if [[ "$target" == "$deployed" && -n "$running" ]]; then
      return 0
    fi
    if [[ "$target" == "$failed" ]]; then
      return 0 # ten commit już się nie wdrożył; czekam na nowy albo --force
    fi
  fi

  log "Wdrażam ${branch}: ${deployed:0:12} -> ${target:0:12}"
  git checkout --quiet --detach "$target"
  export GIT_SHA="${target:0:12}"
  echo "$target" >"$state_dir/kasyno-failed" # zostanie usunięte, gdy wdrożenie się uda

  "${compose[@]}" config --quiet
  "${compose[@]}" build --pull backend
  "${compose[@]}" up -d --wait postgres
  backup "${compose[@]}"
  "${compose[@]}" run --rm --no-deps migrate

  if ! "${compose[@]}" up -d --no-deps --wait --wait-timeout 120 backend; then
    log "BŁĄD: nowy backend nie przeszedł healthchecku."
    "${compose[@]}" logs --tail 50 backend || true
    if [[ -n "$deployed" ]]; then
      log "Wracam do ${deployed:0:12}."
      git checkout --quiet --detach "$deployed"
      export GIT_SHA="${deployed:0:12}"
      # Obraz poprzedniej wersji zwykle jest lokalnie; jeśli nie, zostanie zbudowany.
      "${compose[@]}" up -d --no-deps --wait --build backend || log "BŁĄD: rollback też się nie udał."
    fi
    return 1
  fi

  echo "$target" >"$state_dir/kasyno-deployed"
  rm -f "$state_dir/kasyno-failed"
  "${compose[@]}" up -d --no-deps ngrok
  prune_images "$GIT_SHA" "${deployed:0:12}"
  log "Gotowe: działa ${GIT_SHA} ($(git log -1 --format=%s))"
}

log() {
  printf '%s %s\n' "$(date '+%F %T')" "$*"
}

# Kopia bazy przed migracją. Bez kopii (np. pierwsze uruchomienie, pusta baza) wdrożenie idzie dalej.
backup() {
  local dir="${BACKUP_DIR:-$PWD/backups}" file
  mkdir -p "$dir"
  file="$dir/kasyno-$(date -u +%Y%m%dT%H%M%SZ)-${GIT_SHA}.dump"
  # shellcheck disable=SC2016 # zmienne mają rozwinąć się w kontenerze
  if (umask 077 && "$@" exec -T postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' >"$file.partial"); then
    mv "$file.partial" "$file"
    log "Kopia bazy: $file"
  else
    rm -f "$file.partial"
    log "UWAGA: kopia bazy się nie udała, kontynuuję."
  fi
  find "$dir" -name 'kasyno-*.dump' -type f | sort | head -n "-${KEEP_BACKUPS:-14}" | xargs -r rm -f
}

# Zostawia obraz bieżącej i poprzedniej wersji (do szybkiego rollbacku), resztę usuwa.
prune_images() {
  docker image ls kasyno-backend --format '{{.Tag}}' |
    grep -vxF -e "$1" -e "$2" |
    sed 's/^/kasyno-backend:/' |
    xargs -r docker image rm >/dev/null 2>&1 || true
  docker image prune -f >/dev/null 2>&1 || true
}

main "$@"
exit $?
