# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.8] - 2026-12-26

### Fixed

- Embedding failed on every call in images built since mid-September
  (including 0.5.7): `'NomicBertModel' object has no attribute
  'get_extended_attention_mask'`. nomic-embed-text-v1.5's bundled model code
  uses a helper that transformers 5.17 removed, and the image installs the
  latest transformers. The embedder now loads transformers' native NomicBert
  (`trust_remote_code=False`), which produces bit-identical vectors, so
  existing Qdrant indexes stay valid. Models transformers cannot load natively
  still fall back to their bundled code.
- The image build now embeds one test sentence, so a model that loads but
  cannot embed fails the build instead of the running add-on.

### Changed

- sentence-transformers 5.6.1 -> 6.3.0 (#67), watchdog 6.0.0 -> 7.1.1 (#66),
  httpx 0.28.1 -> 0.29.0 (#68), bundled Qdrant server v1.20.2 -> v1.20.4 (#69).

## [0.5.7] - 2026-12-16

### Changed

- `qdrant-client` 1.18.0 -> 1.20.1 to match the bundled Qdrant server
  v1.20.2. The client calls used by the add-on (`get_collections`,
  `create_collection`, `retrieve`, `upsert`, `set_payload`, `delete`,
  `query_points`, `count`) are unchanged; tests pass.
- Dev tooling: ruff 0.15.13 -> 0.17.7 (supersedes #40). The new `CPY001`
  (copyright header) rule is ignored project-wide and `PLR0917` for tests
  (pytest fixtures are positional by design).

## [0.5.6] - 2026-12-16

### Security

- `sentence-transformers` 5.5.0 -> 5.6.1: fixes CVE-2026-68770 /
  GHSA-jhr6-gm9c-rqjv (fixed upstream in 5.6.0). Major 6.0 is deliberately
  not part of this update.

### Changed

- The image is now built with the BuildKit composite actions from
  `home-assistant/builder` (`prepare-multi-arch-matrix`, `build-image`,
  `publish-multi-arch-manifest`) instead of the retired all-in-one
  `home-assistant/builder` action. aarch64 is built natively on an ARM
  runner instead of under QEMU (#61).
- `build.yaml` is gone; the base image is set directly in the Dockerfile
  `FROM`. `io.hass.version`/`io.hass.arch` labels are now set by the build
  action instead of being hard-coded in the Dockerfile.
- Pull requests that touch the add-on now build the image (without
  pushing), so a broken Dockerfile shows up before a release.
- A generic multi-arch image `ghcr.io/dibi73/bookstack-rag-addon` is
  published in addition to the per-arch images. `config.yaml` still uses
  the per-arch `{arch}-bookstack-rag-addon` name for now.
- Dependency updates: fastapi 0.141.1, uvicorn 0.56.0,
  python-frontmatter 1.3.0, Qdrant server image v1.20.2,
  `actions/setup-python` 7.1.0.

## [0.5.5] - 2026-09-07

### Added

- `startup_delay_seconds` option (default 60, 0 disables it): delays the
  heavy init chain (embedder load, Qdrant collection, initial reconcile,
  watcher start) so it doesn't collide with every other add-on starting
  at once right after a host reboot/update. Loading the embedder is the
  single biggest memory spike this add-on causes (~2 GiB RSS observed);
  an OOM-kill in exactly that window contributed to a multi-hour outage
  on the maintainer's production system, confirmed via `dmesg` (#50).
  Surfaced via a new `waiting_before_startup` `/api/status` phase.

### Changed

- `README.md`/`DOCS.md`: replaced the German dev-changelog blockquote
  that sat before any explanation of what the add-on does with a
  plain-English intro + requirements + getting-started section (#47).
- Added `icon.png` (128×128) and `logo.png` (256×256), derived from
  `ha-bookstack-sync`'s existing brand icon — Supervisor previously
  fell back to a generic default icon in the Add-on Store (#47).

## [0.5.4] - 2026-09-02

### Fixed

- v0.5.3's fix was incomplete: dropping only the `ghcr.io/` part of
  `--image` still left the repository owner in it
  (`dibi73/{arch}-bookstack-rag-addon`), and `home-assistant/builder`
  prepends `ghcr.io/{owner}/` to whatever `--image` is regardless -
  so v0.5.3 published to the still-wrong, still-doubled
  `ghcr.io/dibi73/dibi73/{arch}-bookstack-rag-addon` (confirmed from
  that build's own log). `--image` must be just `{arch}-...`, with no
  owner and no registry at all.

## [0.5.3] - 2026-09-02

### Fixed

- `builder.yml`'s `--image` argument no longer includes the `ghcr.io/`
  prefix. `home-assistant/builder` always pushes to `ghcr.io` and
  prepends that prefix itself, so passing it explicitly doubled it -
  the actually-published v0.5.2 image ended up at
  `ghcr.io/dibi73/ghcr.io/dibi73/{arch}-bookstack-rag-addon`, a path
  Supervisor never looks at, so the add-on installation failed with
  "An unknown error occurred". Confirmed directly against the GHCR
  Docker Registry v2 API and the v0.5.2 build job's own log
  (`Init cache for ghcr.io/dibi73/ghcr.io/dibi73/...`).

## [0.5.2] - 2026-08-28

### Fixed

- `home-assistant/builder` pinned to `2026.03.2` instead of `2026.06.0`.
  v0.5.1's Dependabot bump to `2026.06.0` broke the release-triggered
  build: the GitHub release exists, but no matching Docker image was
  ever published to `ghcr.io/home-assistant/{arch}-builder` under that
  tag ("manifest unknown"). `2026.03.2` is the newest version that
  actually has a published image. This class of break only surfaces on
  a real `release: published` trigger, not on PR CI (which builds via
  plain `docker build`, not this action) — found immediately after
  cutting v0.5.1.

## [0.5.1] - 2026-08-28

Dependabot cluster consolidated into one release instead of ten
sequential single-PR merges (avoids rebase-cascade on the other open
branches, one release commit instead of ten atomic "Bump X from A to
B"s).

### Changed

- `docker/login-action` 3 → 4.5.2 (also fixes a Node.js 20 deprecation
  warning surfaced during the v0.5.0 builder run — GitHub forces
  Node 24 from 2026-06-02 and removes Node 20 entirely 2026-09-16).
- `actions/setup-python` 6.2.0 → 7.0.0
- `actions/checkout` 6.0.2 → 7.0.1
- `qdrant/qdrant` v1.17.1 → v1.18.3 (Dockerfile base for the sidecar binary)
- `home-assistant/builder` 2025.03.0 → 2026.06.0
- `uvicorn` 0.46.0 → 0.47.0
- `ruff` 0.15.12 → 0.15.13
- `sentence-transformers` 5.4.1 → 5.5.0
- `qdrant-client` 1.17.1 → 1.18.0
- `einops` 0.8.1 → 0.8.2

### Notes

- 95 tests pass, ruff clean, no Python source changes apart from
  dependency version pins.

## [0.5.0] - 2026-05-08

The "no more local build" release. Closes the structural gap that
produced five hotfix cycles in a row (v0.4.1 → v0.4.5): every release
shipped a runtime issue that `docker build` could not catch but
`docker run` would have. v0.5.0 publishes pre-built multi-arch images
to ghcr.io so the Supervisor pulls instead of building, AND adds a
real `docker run` smoke phase to the build CI so the same class of
bug surfaces in pull requests.

### Added

- `.github/workflows/builder.yml` — new workflow using
  `home-assistant/builder` to build per-arch images
  (`amd64`, `aarch64`) on every published GitHub Release and push
  them to `ghcr.io/dibi73/{arch}-bookstack-rag-addon`. Triggers
  also on `workflow_dispatch` for verification runs before tagging.
- `bookstack-rag/config.yaml` — `image:
  ghcr.io/dibi73/{arch}-bookstack-rag-addon`. Supervisor resolves
  the `{arch}` placeholder at install time and pulls the matching
  manifest. Local-build fallback still works if the image isn't
  reachable, so air-gapped setups stay functional.
- `bookstack-rag/config.yaml` — `watchdog:
  http://[HOST]:[PORT:8000]/api/status`. Supervisor pings the
  endpoint and surfaces a real "ready" indicator on the add-on
  detail page instead of just "PID 1 alive".
- `.github/workflows/build.yml` — after the smoke build, the
  workflow now `docker run`s the resulting image with a synthetic
  `/data/options.json`, polls `/api/status` for up to 120 s, and
  fails the job if the response status isn't `ok` /
  `initializing`. Closes the v0.4.1–v0.4.5 lessons-learned gap.

### Changed

- `bookstack-rag/Dockerfile` — `FROM ${BUILD_FROM}` again, with
  `python:3.12-slim-bookworm` as the ARG default for local builds.
  v0.4.1 had to hardcode the base image to survive Supervisor's
  BUILD_FROM injection on local builds; now that local builds are
  off the table for normal users we can take the value from
  `build.yaml` again. Builder action sets it from build.yaml; the
  smoke-build CI inherits the same default.
- `bookstack-rag/build.yaml` — comments updated to reflect that
  this file is now load-bearing (was advisory while we shipped via
  local-build only).
- `README.md`, `bookstack-rag/README.md`, `bookstack-rag/DOCS.md` —
  drop the "first install 5–15 min" warnings, replace with the
  ~2 min ghcr.io-pull expectation. Updated status banners point at
  v0.5.0.

### Notes

- 95 tests still pass (no Python changes in this release apart
  from the version bump).
- First-time installers still need ~3 GB free disk for the image
  (PyTorch + nomic-embed-text-v1.5 dominate) and ~2 GB free RAM at
  runtime. The numbers don't change; only the wall-clock time to
  reach a ready state on first install drops.
- ghcr.io packages must be public for Supervisor to pull
  anonymously. The first build run creates them as private; flip
  them to public once via the GitHub UI or `gh api -X PATCH
  /user/packages/container/<name>/visibility` one-shot.

## [0.4.5] - 2026-05-04

### Fixed

- Cold-start "add-on appears dead" symptom on freshly-restarted
  containers. The lifespan critical path used to load the
  sentence-transformers model (~10-30 s on aarch64) and bring up the
  qdrant collection synchronously, so uvicorn never bound port 8000
  during that window — HA Ingress returned 502 the whole time and the
  container looked hung.
  - `app/main.py` splits initialisation: lightweight services (LLM
    client, SQLite conversation store) stay in the lifespan;
    embedder load, qdrant collection setup, watcher, and the initial
    reconcile sweep move into a single background task tracked by a
    new `StartupState(phase, error)` on `app.state.startup`. Lifespan
    yields in <1 s; the SPA loads immediately.
  - `app/api.py` — `/api/status` now returns `{status:
    "initializing", phase: ...}` while the background task is
    progressing through `loading_embedder` → `creating_collection` →
    `indexing`, `{status: "error", error: ...}` if the task crashed,
    and the legacy `{status: "ok"}` shape once `phase == "ready"`.
    `/api/query` and `/api/reindex` continue to 503 when the
    components aren't wired yet but now include `Retry-After: 5`.
  - `app/ui/app.js` polls `/api/status` every 1.5 s while the phase
    reports initialising, surfaces the phase in the index pill ("Lädt
    Modell …", "Bereitet Index vor …", "Indiziert (N) …"), and locks
    the composer with an explanatory placeholder until the embedder
    is loaded. From the `indexing` phase onwards the composer is
    unlocked again — queries hit the partially-populated index, same
    semantics as v0.4.4's background reconcile.

### Notes

- 95 tests (was 91 in v0.4.4). Four new tests cover the
  `initializing` / `failed` / `ready` status branches and the
  `Retry-After` header on the 503 fallback paths.
- Tests bypass the production lifespan and wire `app.state.*`
  directly, so they don't exercise `StartupState`; the API layer
  treats a missing `app.state.startup` as "phase = ready" for that
  reason. No fixture changes were needed.

## [0.4.4] - 2026-05-03

Hotfix on top of v0.4.3: the add-on now boots cleanly (container,
qdrant sidecar, embedder, watcher all up), but on a freshly-installed
instance with hundreds of Markdown files the lifespan hangs in the
synchronous initial reconcile sweep. Each file needs ~1-2 s on
aarch64 CPU, and lifespan blocks `uvicorn` from binding the port —
HA Ingress returns 502 for the entire startup duration.

### Fixed

- `app/main.py`: the initial `pipeline.reconcile_all()` is now
  dispatched as an `asyncio.create_task` running via
  `asyncio.to_thread` so the lifespan yields within seconds. Uvicorn
  binds the port immediately, the Web UI loads, and queries work
  against a partially-populated index that fills in the background.
  The watcher is started **before** the reconcile task, so any
  filesystem events arriving during the sweep are still handled —
  consistency is preserved through the pipeline's hash-based
  idempotency.

### Notes

- 91/91 tests stay green. The lifespan function is not directly
  exercised by the test suite (tests build their own minimal apps);
  the change is pure orchestration.
- Existing `/api/query` and `/api/status` endpoints behave unchanged
  while reconcile is in progress — `markdown_files` reports the on-
  disk count, `indexed` reports the current Qdrant collection size
  (which grows during the sweep). Queries return whatever is already
  in the index.
- On graceful shutdown the background task is cancelled and awaited.

## [0.4.3] - 2026-05-03

Hotfix on top of v0.4.2: the add-on now passes schema validation and
starts uvicorn, but the qdrant sidecar fails to launch with

```
/usr/local/bin/qdrant: error while loading shared libraries:
libunwind-ptrace.so.0: cannot open shared object file
```

We `COPY --from=qdrant_source /qdrant/qdrant ...` only the binary
itself, not its runtime libraries. The upstream `qdrant/qdrant` image
installs `libunwind8` (which contains `libunwind-ptrace.so.0`); our
slim base did not.

### Fixed

- `bookstack-rag/Dockerfile`: add `libunwind8` to the
  `apt-get install` line. The package contains
  `libunwind-ptrace.so.0` plus the rest of the libunwind family that
  qdrant needs for stack-trace generation.

### Changed

- `app/embedder.py`: prefer
  `SentenceTransformer.get_embedding_dimension()` when available
  (newer sentence-transformers releases) and fall back to the
  deprecated `get_sentence_embedding_dimension()` otherwise. Silences
  the runtime FutureWarning we saw next to the qdrant errors.

### Notes

- 91/91 tests stay green. FakeEmbedder is unaffected because it has
  its own `vector_size` implementation that doesn't touch
  sentence-transformers.
- The CI smoke build still does not actually run the container, which
  is why this class of "binary fails to start because of a missing
  shared library" bug slipped through. v0.5.0's plan to publish
  prebuilt images via `home-assistant/builder` will run a real
  container during the publish step and catch this category at CI
  time. Until then, real-host-install testing is the only gate.

## [0.4.2] - 2026-05-03

Hotfix on top of v0.4.1: the v0.4.1 image now builds successfully on real
HA-Supervisor instances (debian + apt-get + PyTorch + model pre-download
complete in ~5-6 min on aarch64), but the add-on refused to **start**
with a schema-validation error:

```
App ... has invalid options: expected a URL. Got {... 'bookstack_base_url': '', 'homeassistant_base_url': ''}
```

### Fixed

- `bookstack-rag/config.yaml` schema: `bookstack_base_url` and
  `homeassistant_base_url` change from `url?` to `str?`. The `?` suffix
  in HA add-on schemas means *„may be omitted from the dict"*, NOT
  *„may be empty"*. An empty string `""` is treated as a present
  value that fails URL-format validation. `str?` accepts both empty
  and any string; the Python runtime in `app/llm.py:build_source_links`
  already validates non-empty before constructing URLs.

### Notes

- No code changes — only the schema annotation. The 91-test suite
  stays green.
- `llm_base_url` was already declared as `str?` (correctly), which is
  why no LLM-empty bug triggered earlier. Same model now applies to
  the source-link URL fields.

## [0.4.1] - 2026-05-02

Hotfix for the v0.4.0 install path. First-install attempts on real
Home Assistant instances failed with `apt-get: not found` because the
Supervisor's local-build path **ignores `build.yaml`** and injects its
own alpine base image (`ghcr.io/home-assistant/base:latest`) via the
`BUILD_FROM` build-arg. Our Dockerfile assumed `BUILD_FROM` would be
the value pinned in `build.yaml` — it never reaches the Supervisor.

### Fixed

- **Dockerfile hard-codes its base image** as `python:3.12-slim-bookworm`
  instead of consuming `${BUILD_FROM}`. Supervisor's BUILD_FROM
  injection no longer breaks the build, and the GitHub-Actions smoke
  build matches the Supervisor-local-build path bit-for-bit.

### Changed

- `bookstack-rag/config.yaml` — `description:` extended with a hint
  that first install builds locally for 5-15 min so users know what to
  expect before they hit Install.
- `bookstack-rag/DOCS.md` and `bookstack-rag/README.md` — prominent
  ⏱️ warning at the top about first-install duration, disk and RAM
  requirements during the build.
- `bookstack-rag/build.yaml` — left in place but with an explanatory
  comment noting that Supervisor ignores it; only consumed by the
  `home-assistant/builder` action that v0.5.0+ will wire up.
- `.github/workflows/build.yml` — drop the now-redundant
  `BUILD_FROM=python:3.12-slim-bookworm` build-arg.

### Notes

- v0.5.0 is queued as the proper fix: publish multi-arch images to
  `ghcr.io` via `home-assistant/builder` action on each tag, add
  `image:` to `config.yaml`. Supervisor will then pull instead of
  building locally — first install drops from 5-15 min to ~2 min.
- No code or behaviour change. All 91 tests still pass.

## [0.4.0] - 2026-05-02

Stage 3 — the add-on now ships with a built-in single-page web UI plus
the source-link enrichment that lets the LLM cite BookStack pages and
Home Assistant deep-links inline in its answers.

### Added

- **Vanilla SPA web UI** at `/` (mounted at the add-on's ingress
  panel root). Pure HTML/CSS/JS, no build step, no npm. Layout:
  - Composer at the bottom (textarea + Enter to send,
    Shift+Enter for newline).
  - Conversation column with user bubbles, assistant bubbles
    rendered as Markdown, plus a collapsible per-answer hits list
    showing the retrieved documents with score + preview.
  - Sidebar with the chat history (most-recently-updated first,
    per-row delete button), a "+ Neuer Chat" button, and status
    pills showing index size + LLM-configured state.
  - Mobile-responsive: sidebar collapses to an overlay with a
    hamburger toggle when the viewport drops below 720 px.
  - Light / dark themes follow `prefers-color-scheme`.
- **Streaming consumption** in the UI via `fetch` + ReadableStream
  (`EventSource` is GET-only). Each `event: delta` re-renders the
  in-progress assistant bubble; the streaming cursor disappears on
  `event: done`. Source hits arrive on `event: hit` and are
  attached to the bubble's hits panel.
- **Tiny pure-JS Markdown renderer** (~80 lines) with HTML-escape-
  first-then-pattern-match flow. Covers paragraphs, headers,
  fenced code, inline code, bold, italic, links, lists. Links go
  through a safe-href whitelist (`http://`, `https://`, relative).
  The LLM cannot inject `<script>` because everything is escaped
  before any tags are introduced.
- **Source-link enrichment** in the LLM prompt: when both
  `bookstack_base_url` and / or `homeassistant_base_url` are
  configured and the hit's frontmatter carries the matching id
  fields, each `<doc>` block in the prompt gets a trailing
  `Sources: [BookStack](...) · [HA Gerät](...)` line. The LLM is
  instructed to cite those Markdown links sparingly so the user
  can jump to the BookStack page (for context) or to the HA UI
  (to edit the actual device, automation, area, …).
- New configuration options: `bookstack_base_url` (URL, optional)
  and `homeassistant_base_url` (URL, optional).
- `HA_DEEP_LINK_PATTERNS` constant in `app/llm.py` mirrors the
  per-object-kind URL table from Architektur §3 (device, area,
  automation, script, scene, integration, entity, helper).

### Changed

- Default system prompt extended with one paragraph telling the
  LLM how to use the new "Sources" lines.
- `app.main.create_app()` mounts `app/ui/` as static files at `/`
  when the directory exists. The mount is a no-op for tests that
  build their own minimal app.

### Notes

- 91 tests (was 76 in v0.3.0). The 15 new tests cover
  `build_source_links` for every `ha_object_kind`, base-URL
  trailing-slash normalisation, prompt-builder source-line
  inclusion, end-to-end URL flow through `/api/query` to the
  FakeLLMClient, plus three static-file-serving smoke tests for
  the SPA bundle.
- Web UI is **not** unit-tested — vanilla JS, manual smoke testing
  is the intentional Stage-3 strategy. Stage 4+ may introduce
  Playwright if the UI grows.
- HA Ingress: all client-side fetch calls use relative URLs
  (`api/query`, `api/conversations/...`) so the SPA works correctly
  whether served at the add-on root or under
  `/api/hassio_ingress/<token>/`.

## [0.3.0] - 2026-05-02

Stage 2 — the add-on now synthesises natural-language answers via a
configurable OpenAI-compatible LLM endpoint. Multi-turn conversations
are persisted in SQLite and the answer can stream over Server-Sent
Events for live token rendering.

### Added

- `LLMClient` (and `FakeLLMClient` for tests) speaking the
  `/v1/chat/completions` dialect supported by OpenAI, Anthropic
  (their 2024 OpenAI-compatibility API), Google Gemini's OpenAI-compat
  endpoint, Ollama, vLLM, LM Studio and most self-hosted servers.
- `POST /api/query` extended:
  - Accepts `conversation_id` to continue a prior chat.
  - Accepts `stream: true` to receive Server-Sent Events instead of
    a single JSON response. The event sequence is `event: hit` per
    retrieval result, then `event: delta` per content chunk, then
    `event: done` carrying the conversation id.
  - Returns `{conversation_id, answer}` alongside the hits when an
    LLM is configured. When no LLM is configured the endpoint stays
    in v0.2.0 retrieval-only mode and returns just the hits — fully
    backwards-compatible.
- `ConversationStore` backed by SQLite at `/data/conversations.db`.
  Schema is auto-created on first start; CASCADE delete on
  conversations cleans up child messages.
- New endpoints:
  - `GET /api/conversations` — list summaries (id, title preview,
    message count, timestamps), most-recently-updated first.
  - `GET /api/conversations/{id}` — full message history.
  - `DELETE /api/conversations/{id}` — hard-delete one conversation.
- `GET /api/status` now also reports `llm_configured: true|false`
  so the upcoming web UI can hide the LLM-only controls when no
  endpoint is set.
- Built-in bilingual (DE/EN) system prompt with prompt-injection
  defence: retrieval hits are wrapped in `<doc>` marker tags so the
  LLM cannot confuse retrieved content with user instructions
  (Anforderungsdokument §6.1).
- Conversation-history truncation: only the last ``max_turns``
  user/assistant pairs reach the LLM, capping context-window growth
  on long chats.
- Six new add-on options: `llm_base_url`, `llm_api_key` (password
  field), `llm_model`, `llm_timeout`, `max_turns`, `system_prompt`.
  All optional; LLM stays disabled until `llm_base_url` and
  `llm_model` are both set (HARD RULE §3.6 — opt-in for cost-/
  privacy-relevant features).

### Changed

- `httpx` is now a runtime dependency (was test-only). Pinned to
  0.28.1 so streaming behaviour cannot regress silently.

### Notes

- 76 tests (was 42 in v0.2.0) covering the new LLM client (via
  httpx MockTransport, no real network calls), conversation store,
  and the new query/conversation endpoints in all three modes
  (retrieval-only, one-shot LLM, streaming SSE).
- Pi 4 (64-bit) impact: each turn adds one SQLite write (sub-ms),
  one embedding pass on the new question (~1 s, same as v0.2.0),
  one LLM call (latency dominated by the remote endpoint). Memory
  stays flat — only the active conversation is in RAM.

## [0.2.0] - 2026-05-02

Stage 1 — the add-on now actually indexes the BookStack export and
returns relevant documents for natural-language queries. LLM
integration and the web UI follow in v0.3.0 / v0.4.0.

### Added

- `POST /api/query` — embed the user's question with
  `nomic-ai/nomic-embed-text-v1.5` (768-dim, CPU) and return the top-K
  matching documents from the local Qdrant index. Each hit carries
  `title`, `score`, `bookstack_page_id`, and a `content_preview`
  field for surfacing the underlying BookStack page.
- `POST /api/reindex` — manually trigger the same reconcile sweep
  the watcher and the startup scan run. Useful after large bulk edits
  in BookStack where you want to short-circuit the watcher's debounce.
- File watcher on `<config>/bookstack_export/` — `watchdog`-based,
  debounced 500 ms, reuses the same reconcile pipeline as the
  startup scan and `/api/reindex` (HARD RULE §3.7).
- Qdrant sidecar service inside the container (`qdrant/qdrant:v1.17.1`
  binary) supervised by s6-overlay, bound to `localhost:6333`,
  persistence under `/data/qdrant/`. Survives add-on restarts
  without re-indexing.
- Idempotent indexing: SHA-256 of the full Markdown file (frontmatter
  + body) is stored as Qdrant payload, only changed files are
  re-embedded. Soft-delete (tombstoning) on file deletion.
- New configuration options: `embedding_model` (defaults to
  `nomic-ai/nomic-embed-text-v1.5`, pre-baked into the image) and
  `top_k` (default 5, range 1-50).
- `/api/status` now also reports `indexed`: total document count
  in the Qdrant collection.

### Changed

- **Breaking**: armv7 (32-bit ARM) is no longer supported. Stage 1
  pulls in PyTorch transitively via `sentence-transformers`, and
  PyTorch ships no official armv7 wheels. Pi 4 owners on 32-bit
  Raspberry Pi OS need to switch to a 64-bit OS image. Same
  hardware, different OS.
- **Breaking**: container base moved off Home Assistant's published
  `{arch}-base-python:3.12-alpine3.19` and onto the upstream
  `python:3.12-slim-bookworm` (debian/glibc). Reason: PyTorch and
  ONNX Runtime ship no musllinux wheels in 2026, and HA only
  publishes alpine variants of base-python. We bootstrap s6-overlay
  v3 ourselves in the Dockerfile (~10 lines) and drop bashio in
  favour of plain bash + echo-prefixed logs.
- Image is larger (~2-3 GB) due to PyTorch + the pre-baked embedding
  model. Container startup still fast (~5-10 s) because the model
  ships in the image.

### Notes

- The `home-assistant/builder` multi-arch publish workflow is still
  not wired up. Users on first install pay one local container build
  cost (~5-10 minutes on a Pi 4 64-bit, faster on x86); subsequent
  starts are immediate.
- Lint config gains a single ignore: `D213`. It contradicts `D212`
  (already ignored as formatter-incompatible); having both warn
  creates an artificial choice with no real readability impact.

## [0.1.1] - 2026-05-02

Maintenance release — consolidates the five Dependabot bumps that
arrived right after the v0.1.0 initial push.

### Changed

- Bump `fastapi` from 0.115.6 to 0.136.1 (top-level + add-on requirements).
- Bump `uvicorn` from 0.32.1 to 0.46.0 (top-level + add-on requirements).
- Bump `pytest` constraint from `<9` to `<10` (test requirements).
- Bump `docker/build-push-action` from v6 to v7 (CI smoke build).
- Bump `docker/setup-buildx-action` from v3 to v4 (CI smoke build).

### Notes

- All bumps were merged in one consolidated PR rather than five
  individual ones to keep `main` history compact and reduce
  rebase-cascade noise on the open Dependabot PRs.
- No code changes — the 7-test suite stays green against the new
  FastAPI/uvicorn versions.

## [0.1.0] - 2026-05-02

Initial Stage 0 skeleton release.

### Added

- HACS add-on repository scaffolding (`repository.yaml` + `bookstack-rag/`
  subdirectory containing the actual add-on).
- HA add-on manifest (`bookstack-rag/config.yaml`) with one option
  (`bookstack_export_path`, default `/config/bookstack_export`),
  read-only `/config` mount, ingress on port 8000.
- Multi-arch base-image pinning in `bookstack-rag/build.yaml`
  (amd64, aarch64, armv7 — all on
  `ghcr.io/home-assistant/{arch}-base-python:3.12-alpine3.19`).
- s6-overlay v3 long-run service supervising the FastAPI process.
- Minimal FastAPI application with `GET /api/status` returning
  `{status, export_path, markdown_files}` so users can verify the
  add-on can see the export folder produced by the sister integration.
- DE + EN translations for the configuration option.
- 7 unit tests covering the config loader (explicit path, missing file,
  empty option, env-var override) and the status endpoint (empty dir,
  recursive `.md` count, missing dir).
- CI workflows: ruff lint, pytest, smoke amd64 docker build on every
  push and pull request.
- Dependabot configured for pip, github-actions, and docker
  ecosystems on a daily cadence.
- README in EN + DE, slim `CLAUDE.md` pointing at the canonical
  briefing documents, MIT `LICENSE`, `CONTRIBUTING.md`, and standard
  GitHub issue templates (bug + feature request).

### Notes

- This release deliberately does **not** include the
  `home-assistant/builder` multi-arch publishing workflow nor the
  HACS validation action; both come once the build is genuinely
  load-bearing (Stage 1+, when `sentence-transformers` and `qdrant`
  enter the dependency closure).
- Indexing, embedding, RAG and the web UI all land in v0.2.0+.

[Unreleased]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.5.0...HEAD
[0.5.0]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.4.5...v0.5.0
[0.4.5]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.4.4...v0.4.5
[0.4.4]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.4.3...v0.4.4
[0.4.3]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.4.2...v0.4.3
[0.4.2]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.4.1...v0.4.2
[0.4.1]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/dibi73/ha-bookstack-rag-addon/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/dibi73/ha-bookstack-rag-addon/releases/tag/v0.1.0
