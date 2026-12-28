# Maintenance

## Pinned GitHub Actions (full commit SHAs)
| Action | Tag | Commit SHA | Used in |
|---|---|---|---|
| `actions/checkout` | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` | `update-profile.yml`, `snake.yml` |
| `actions/setup-python` | `v7.1.0` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` | `update-profile.yml` |
| `Platane/snk` | `v3.5.0` | `d8f6715049803e982ee5ff501b6b9b7d5deeb09b` | `snake.yml` |
| `lowlighter/metrics` | `v3.34` | `65836723097537a54cd8eb90f61839426b4266b6` | `metrics.yml` |

Dependabot checks `github-actions` weekly (`.github/dependabot.yml`). When Dependabot opens a bump PR, verify the SHA and update the table above.

## Common tasks
- **Add or reorder a featured project:** Edit `featured_repos` in `config/profile.json`, update the card in `README.md`, and add its evidence row in `docs/claims-trace.md`. Run `python scripts/check_readme.py README.md`.
- **Add an extended fork to the open-source catalog:** Add the repo name to `extended_forks` in `config/profile.json`. Public non-fork repos are counted and listed automatically by `update-profile.yml`.
- **Change the banner tagline:** Edit the three `<text class="tagline ...">` lines in both `assets/banner-dark.svg` and `assets/banner-light.svg`, then run `python scripts/check_assets.py assets`.
- **Rotate `METRICS_TOKEN` (every 90 days):** Create a **classic** PAT with **zero scopes checked** (verified `scopeless` for `base: header, repositories` + `plugin_languages: yes` non-indepth in `lowlighter/metrics` `v3.34`) and update Settings → Secrets and variables → Actions → `METRICS_TOKEN`.
- **Check scheduled workflows (quarterly):** Open the **Actions** tab. GitHub may disable scheduled workflows in public repos after ~60 days without repo activity; re-enable any paused workflows and dispatch them once.

## Rollback
- **Revert the revamp PR:** `git revert -m 1 <merge-commit-sha>` on `main` and push.
- **Restore exact pre-revamp README:** The previous `main` commit (`c1550c9`) is tagged locally as `pre-revamp` (`git show pre-revamp:README.md`).

## First-run order after merge
Dispatch workflows in order from the **Actions** tab:
1. `Update profile catalog and activity` (creates `output` branch and publishes `stats-{dark,light}.svg`)
2. `Generate contribution snake` (publishes `github-snake.svg` and `github-snake-dark.svg` to `output`)
3. `Generate metrics SVG` (publishes `metrics.svg` to `output`)
