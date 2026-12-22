# Handoff: Shelfmark fork

Dave's own fork of [calibrain/shelfmark](https://github.com/calibrain/shelfmark). Changes are made
here for this fork; nothing is sent upstream.

## State (2026-12-22)

- Started from upstream `main` at `67fc64d`, which is 49 commits past the v1.8.0 release.
- Done: **Shelves to sync** (`HARDCOVER_SYNC_STATUSES`) is a multi-select dropdown. It loads a list
  (`["1", "2"]`), the old single value (`"2"`) and a comma-separated string, and saves a list.
  Saving no shelves is refused, because the sync reads an empty list as "Want to Read".
- It covers Hardcover's four reading statuses only. Custom lists made on Hardcover cannot be synced.
- Checked: `scripts/local-checks.sh`, and load, save and reload in a real browser against a locally
  built `shelfmark-lite` image. Not checked: a sync against a real Hardcover account.
- No image has been published and Dave's server has not been changed.

## Rules

- **GitHub workflows run only when Dave starts them by hand** from the Actions tab. All of them are
  `workflow_dispatch` only, and `dev-image-debounce.yml` (it only reacted to pushes) is deleted. After
  merging from upstream, check that no `push`, `pull_request` or `schedule` trigger came back.
- Do not push upstream's tags or old branches here: a pushed `v*` tag runs the workflow file of its own
  commit, and upstream's builds images.
- Run tests and image builds on the build machine.
- No mention of AI tools in commit messages.
- Keep this file current at each milestone and before stopping.

## Working here

- `origin` is the fork (SSH). `upstream` is fetch-only; its push URL is disabled.
- `scripts/local-checks.sh [all|python|frontend]` runs what `ci.yml` runs, in Docker, plus a check that
  `docs/environment-variables.md` is current. Python takes about 9 minutes, frontend about 1.
- After changing a setting, regenerate that file with `scripts/generate_env_docs.py`.
- Build an image: `docker build --target shelfmark -t shelfmark:fork-dev .` (`shelfmark-lite` is the
  smaller one without the built-in browser).
- To take upstream changes: `git fetch upstream && git merge upstream/main`.

## Next

Nothing in progress. Open with Dave: how the fork's image gets to the server.
