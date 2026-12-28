# Claims Trace

Every claim used in the profile README, banner, or project cards must trace to concrete evidence. Re-derive numbers before updating.

| Claim | Evidence | Date checked | Status |
|---|---|---|---|
| `caliper` is a performance-engineering agent skill + Python CLI targeting Claude Code, OpenCode, Codex, Gemini CLI | `caliper/README.md`, `caliper/pyproject.toml`, `skills/` references | 2026-12-28 | VERIFIED |
| `caliper` has 77 test files / 331 `def test_` functions and 13 CI workflows | Static count in `caliper/tests/` & `.github/workflows/` | 2026-12-28 | VERIFIED |
| `caliper` is at `2.0.0rc1` (GitHub pre-release `v1.0.0-beta.1`) | `caliper/README.md`, `gh api repos/Jayfraggs/caliper/releases` | 2026-12-28 | VERIFIED |
| `obsidian-mcp` exposes 101 `@*.tool` decorators including 7 Kanban MCP tools | `obsidian-mcp/src/obsidian_mcp/tools/plugins.py` and grep over `src/` | 2026-12-28 | VERIFIED |
| `obsidian-mcp` includes `BacklinkIndex` and Windows entry-point locking fix | `obsidian-mcp/src/obsidian_mcp/vault/{service,index,search_index}.py`, `pyproject.toml` | 2026-12-28 | VERIFIED |
| `obsidian-mcp` has 41 test files / 312 `def test_` functions (README badge: 365+ passing) | Static count in `obsidian-mcp/_test_/` & `README.md` | 2026-12-28 | VERIFIED |
| `obsidian-link-exploder-main` adds folder groups, image/canvas filters, in-place updating, 4 map directions | `obsidian-link-exploder-main/README.md`, `lib/canvas/canvas.test.ts` | 2026-12-28 | VERIFIED |
| `md2site` is published as `md2site-cli` (`v1.0.0`) with live docs | `gh api repos/Jayfraggs/md2site/releases`, `md2site/pyproject.toml`, `md2site/README.md` | 2026-12-28 | VERIFIED |
| `md2site` has 93 test files / 581 `def test_` functions and 5 CI workflows | Static count in `md2site/tests/` & `.github/workflows/` | 2026-12-28 | VERIFIED |
| `shanefaux-framework` integrates Apache-2.0 vision models (`SAM 2.1`, `DA3METRIC-LARGE`, `Depth-Anything-V2-Small-hf`) offline | `shanefaux-framework/claim-detective/scripts/setup_models.py` | 2026-12-28 | VERIFIED |
| `shanefaux-framework` has 38 test files / 152 `def test_` functions (README badge: 235 passed) and 5 CI workflows | Static count in `shanefaux-framework/claim-detective/tests/` & `.github/workflows/` | 2026-12-28 | VERIFIED |
| `stepsolver` is a typed symbolic math solver with 8 CLI subcommands, 79 test files / 622 `def test_` functions | `stepsolver/README.md`, `pyproject.toml`, static count in `tests/` | 2026-12-28 | VERIFIED (approved H1) |
| `Moises-without-the-noises` is an open-source stem separation & practice tool using Demucs (`htdemucs`/`htdemucs_6s`), OpenAI Whisper (Colab), `librosa.pyin`, FastAPI, Web Audio API, and Electron | `Moises-without-the-noises/README.md`, directory tree (`backend/`, `frontend/`, `colab/`, `electron/`) | 2026-12-28 | VERIFIED |
| `Moises-without-the-noises` has 14 Python test files / 299 `def test_` functions | Static count in `Moises-without-the-noises/tests/` | 2026-12-28 | VERIFIED |
| shields.io `github/watchers` reports real `subscribers_count` (not stars) | `md2site` (2 stars / 0 subs → badge `0`), `obsidian-mcp` (3 / 1 → `1`), `shanefaux-framework` (2 / 1 → `1`) | 2026-12-28 | VERIFIED |
| Planning to branch into robotics; fullstack dev, AI engineering and automation focus | Human statement at H2; fullstack/AI/automation evidenced by `Moises-without-the-noises`, `obsidian-mcp`, `caliper`, `shanefaux-framework` | 2026-12-28 | CONFIRMED |
