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
- Published 2026-12-22: `ghcr.io/davemachado/shelfmark:latest`, the full image, amd64 only, built from
  `3204452` (digest `sha256:c0ab9866...`). The package is private. Dave's server has not been changed.

## Upstream watch (since 2026-12-23)

One session looks at calibrain/shelfmark every day. Security fixes are merged, checked and published the
same day; everything else is merged with upstream's next release. How it works, for this fork and for
Tome and Sheaf, is in one place on the build machine:

- the procedure: `/home/claude/claude/upstream-watch/PROCEDURE.md`
- the state (the last upstream commit and release looked at, what waits, what was published and when):
  `/home/claude/claude/upstream-watch/state.json`, with one line per run in `RUNS.md` beside it

For this fork: the image is published only through `upstream-watch/publish.sh shelfmark`, which checks
that every workflow is still `workflow_dispatch` only, runs `scripts/local-checks.sh all`, builds the full
image, starts it on a copy of a config folder the image before it wrote (with two shelves chosen under
**Shelves to sync**) and checks that both are still chosen, tags the image it replaces as
`ghcr.io/davemachado/shelfmark:previous`, and publishes at most once a day. To go back: pull `:previous`.

First run (2026-12-23): no release after v1.8.0. Two new commits upstream (`a887e54`, `cd6d608`), neither
a security fix; they wait for the release and would merge cleanly today. Nothing merged, nothing
published. Upstream's open pull request 1872 (syncing several shelves) will overlap **Shelves to sync**
when it is merged: settled on 2026-12-25, see below.

2026-12-24: upstream released v1.9.0 (`ae5f2cb`) and it is merged: three commits beyond what the fork
held (edition titles in search, content categories for automatic downloads, the documents), no conflict,
no workflow, Dockerfile or dependency change. Thirteen commits after the release wait for the next one;
none is a security fix. Published as `ghcr.io/davemachado/shelfmark:latest` after the checks and the
smoke test; the image of 2026-12-22 is `:previous`.

2026-12-25: upstream released v1.9.1 (`56a553b`) and it is merged: fourteen commits (settings saves that
cannot lose a file, Hardcover lookups with the sync token, Python 3.14.11 and other updates). One conflict,
in `docs/hardcover-sync.md` only: upstream's line about the token and our line about the shelves were both
kept. Published as `sha-f64d557` after the checks and the smoke test; v1.9.0 (`sha-33a1190`) is `:previous`.
Eight commits after the release wait for the next one. Among them is upstream's own syncing of several
shelves (pull request 1872, `55bbdfa`, merged 2026-12-24): same setting name and same saved list as ours,
so nothing saved is lost whichever stays. It shows pills where ours is a dropdown, and with nothing chosen
it syncs Want to Read where ours refuses to save. Dave chose
upstream's on 2026-12-25: the merge of the release that holds it drops our version (how: PROCEDURE.md of
the upstream watch, section 3).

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
- Publish (only when Dave asks): build the full target with `--platform linux/amd64` and build args
  `BUILD_VERSION=<date>-<sha>` and `RELEASE_VERSION=fork-<sha>`, tag it as above, try it in a container,
  then `docker push`. Log in with `gh auth token | docker login ghcr.io -u davemachado --password-stdin`.
- To take upstream changes: `git fetch upstream && git merge upstream/main`.

## Next

Nothing in progress. Dave still has to point the server's Shelfmark container at the image.
