# Maintenance

## Pinned GitHub Actions (full commit SHAs)
| Action | Tag | Commit SHA | Used in |
|---|---|---|---|
| `actions/checkout` | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` | `update-profile.yml`, `snake.yml` |
| `actions/setup-python` | `v7.1.0` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` | `update-profile.yml` |
| `Platane/snk` | `v3.5.0` | `d8f6715049803e982ee5ff501b6b9b7d5deeb09b` | `snake.yml` |
| `lowlighter/metrics` *(pending H4 / P6)* | `v3.34` | `65836723097537a54cd8eb90f61839426b4266b6` | `metrics.yml` (to be added in P6) |

Dependabot checks `github-actions` weekly (`.github/dependabot.yml`).

## Recurring checks
- **Quarterly:** Open the **Actions** tab on `Jayfraggs/Jayfraggs`. Scheduled workflows in public repos can be auto-disabled after ~60 days without repo activity; re-enable them if paused.
- **Every 90 days (once P6 is enabled):** Rotate the classic `METRICS_TOKEN` secret (zero scopes checked; public read-only) before it expires.
- **When adding a fork to the catalog:** Add its repo name to `extended_forks` in `config/profile.json`. Plain non-fork public repos are counted and listed automatically.
- **When adding/changing a claim in README:** Update `docs/claims-trace.md` with fresh evidence.
