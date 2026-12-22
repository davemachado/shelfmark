#!/usr/bin/env bash
# Run what .github/workflows/ci.yml runs, on this machine. Needs only Docker.
#   scripts/local-checks.sh            all checks
#   scripts/local-checks.sh python     Python lint, format, types, dead code, tests
#   scripts/local-checks.sh frontend   frontend lint, format, types, tests
# Dependencies live in the shelfmark-checks-* Docker volumes, not in the checkout.
set -euo pipefail
cd "$(dirname "$0")/.."
what=${1:-all}

UV_IMAGE=ghcr.io/astral-sh/uv:0.13.14-python3.14-trixie
NODE_IMAGE=node:24-trixie

run_python() {
  # The permission tests fail as root, so the checks run as an ordinary user.
  docker run --rm -v "$PWD:/src:ro" -v shelfmark-checks-py:/cache "$UV_IMAGE" bash -euo pipefail -c '
    mkdir -p /work /cache/venv /var/log/shelfmark && cd /src && tar --exclude=node_modules --exclude=.venv -cf - . | tar -xf - -C /work
    ln -s /cache/venv /work/.venv
    chown -R 1000:1000 /work /cache /var/log/shelfmark
    cd /work
    export HOME=/tmp/home UV_CACHE_DIR=/cache/uv UV_LINK_MODE=copy
    exec setpriv --reuid=1000 --regid=1000 --clear-groups bash -euo pipefail -c "
      mkdir -p /tmp/home
      uv sync --quiet --locked --extra browser
      uv run ruff check shelfmark tests
      uv run ruff format --check shelfmark tests
      uv run basedpyright
      uv run basedpyright tests --skipunannotated
      uv run vulture shelfmark
      uv run python scripts/generate_env_docs.py --output /tmp/env.md >/dev/null
      diff -u docs/environment-variables.md /tmp/env.md
      uv run pytest tests/ --tb=short -q -m \"not integration and not e2e\""'
}

run_frontend() {
  docker run --rm -v "$PWD:/src:ro" -v shelfmark-checks-npm:/root/.npm "$NODE_IMAGE" bash -euo pipefail -c '
    mkdir -p /work && cd /src && tar --exclude=node_modules --exclude=.venv -cf - . | tar -xf - -C /work
    cd /work/src/frontend
    npm ci --no-audit --no-fund
    npm run lint && npm run format:check && npm run typecheck && npm run test:unit'
}

case $what in
  python) run_python ;;
  frontend) run_frontend ;;
  all) run_python; run_frontend ;;
  *) echo "usage: $0 [all|python|frontend]" >&2; exit 2 ;;
esac
echo "local checks passed: $what"
