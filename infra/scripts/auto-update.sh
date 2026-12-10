#!/usr/bin/env bash
# Pobiera nowe commity z gita i wdraża je na serwer testowy (infra/compose.server.yaml).
# Bez nowych commitów i z działającymi kontenerami nic nie robi, więc można go puszczać co kilka minut.
# Wersja, której nie udało się wdrożyć (build, migracja, healthcheck), nie jest ponawiana
# do czasu nowego commita albo uruchomienia z --force.
#
#   DEPLOY_ENV_FILE=/etc/kasyno/server.env infra/scripts/auto-update.sh          # tylko gdy są zmiany
#   DEPLOY_ENV_FILE=/etc/kasyno/server.env infra/scripts/auto-update.sh --force  # przebuduj i tak
#
# Zmienne:
#   DEPLOY_ENV_FILE  (wymagana) plik .env serwera
#   DEPLOY_BRANCH    gałąź z backendem i infrastrukturą (domyślnie backend/site-foundation)
#   FRONTEND_BRANCH  gałąź, z której brać katalog frontend/ (domyślnie ta sama co DEPLOY_BRANCH);
#                    jeśli w wybranej gałęzi nie ma frontend/package.json, strona działa bez frontendu
#   BACKUP_DIR (domyślnie <repo>/backups), KEEP_BACKUPS (domyślnie 14)
#
# Całość siedzi w main(): bash wczytuje funkcję w całości, zanim ją wykona, więc git checkout,
# który podmienia ten plik w trakcie działania, nie psuje bieżącego przebiegu.

main() {
  set -euo pipefail
  local repo branch frontend_branch env_file force
  repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
  branch="${DEPLOY_BRANCH:-backend/site-foundation}"
  frontend_branch="${FRONTEND_BRANCH:-$branch}"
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

  local target front state_dir deployed failed
  git fetch --quiet origin "$branch"
  target="$(git rev-parse FETCH_HEAD)"
  front="$target"
  if [[ "$frontend_branch" != "$branch" ]]; then
    git fetch --quiet origin "$frontend_branch"
    front="$(git rev-parse FETCH_HEAD)"
  fi
  if ! git cat-file -e "$front:frontend/package.json" 2>/dev/null; then
    front="-" # brak frontendu: ngrok kieruje prosto do backendu
  fi
  state_dir="$(git rev-parse --absolute-git-dir)"
  deployed="$(cat "$state_dir/kasyno-deployed" 2>/dev/null || true)"
  failed="$(cat "$state_dir/kasyno-failed" 2>/dev/null || true)"
  local wanted="$target $front"
  local old_backend="${deployed%% *}"

  export GIT_SHA="${old_backend:0:12}" WEB_SHA="none" WEB_CONTEXT="$state_dir/kasyno-web-build"
  GIT_SHA="${GIT_SHA:-none}"
  local -a compose=(docker compose --env-file "$env_file" -f infra/compose.server.yaml)
  if [[ "$front" != "-" ]]; then
    compose+=(--profile frontend)
  fi
  local missing=""
  [[ -n "$("${compose[@]}" ps --status running --quiet backend 2>/dev/null || true)" ]] || missing=backend
  if [[ "$front" != "-" && -z "$("${compose[@]}" ps --status running --quiet web 2>/dev/null || true)" ]]; then
    missing="$missing web"
  fi

  if [[ "$force" != "--force" ]]; then
    if [[ "$wanted" == "$deployed" && -z "$missing" ]]; then
      return 0
    fi
    if [[ "$wanted" == "$failed" ]]; then
      return 0 # ta wersja już się nie wdrożyła; czekam na nowy commit albo --force
    fi
  fi

  log "Wdrażam backend ${branch}@${target:0:12}, frontend ${frontend_branch}@${front:0:12} (było: $(sed -E 's/([0-9a-f]{12})[0-9a-f]+/\1/g' <<<"${deployed:-nic}"))"
  git checkout --quiet --detach "$target"
  export GIT_SHA="${target:0:12}"
  echo "$wanted" >"$state_dir/kasyno-failed" # zostanie usunięte, gdy wdrożenie się uda

  # Wszystko budujemy przed podmianą czegokolwiek: błąd kompilacji nie rusza działającej strony.
  "${compose[@]}" config --quiet
  "${compose[@]}" build --pull backend
  if [[ "$front" != "-" ]]; then
    export WEB_SHA="${front:0:12}"
    rm -rf "$WEB_CONTEXT" && mkdir -p "$WEB_CONTEXT"
    git archive "$front" frontend | tar -x -C "$WEB_CONTEXT"
    cp infra/web/Dockerfile infra/web/Caddyfile "$WEB_CONTEXT/"
    "${compose[@]}" build --pull web
  fi

  "${compose[@]}" up -d --wait postgres
  backup "${compose[@]}"
  "${compose[@]}" run --rm --no-deps migrate

  if ! "${compose[@]}" up -d --no-deps --wait --wait-timeout 120 backend; then
    log "BŁĄD: nowy backend nie przeszedł healthchecku."
    "${compose[@]}" logs --tail 50 backend || true
    if [[ -n "$old_backend" ]]; then
      log "Wracam do backendu ${old_backend:0:12}."
      git checkout --quiet --detach "$old_backend"
      export GIT_SHA="${old_backend:0:12}"
      # Obraz poprzedniej wersji zwykle jest lokalnie; jeśli nie, zostanie zbudowany.
      "${compose[@]}" up -d --no-deps --wait --build backend || log "BŁĄD: rollback też się nie udał."
    fi
    return 1
  fi

  if [[ "$front" != "-" ]]; then
    "${compose[@]}" up -d --no-deps --wait --wait-timeout 60 web
    export NGROK_TARGET="web:80"
  else
    "${compose[@]}" stop web 2>/dev/null || true
    export NGROK_TARGET="backend:8000"
  fi
  "${compose[@]}" up -d --no-deps ngrok

  echo "$wanted" >"$state_dir/kasyno-deployed"
  rm -f "$state_dir/kasyno-failed"
  local old_front="${deployed#* }"
  prune_images kasyno-backend "$GIT_SHA" "${old_backend:0:12}"
  prune_images kasyno-web "$WEB_SHA" "${old_front:0:12}"
  log "Gotowe: backend ${GIT_SHA} ($(git log -1 --format=%s)), frontend ${WEB_SHA}"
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
  docker image ls "$1" --format '{{.Tag}}' |
    grep -vxF -e "$2" -e "$3" |
    sed "s|^|$1:|" |
    xargs -r docker image rm >/dev/null 2>&1 || true
  docker image prune -f >/dev/null 2>&1 || true
}

main "$@"
exit $?
