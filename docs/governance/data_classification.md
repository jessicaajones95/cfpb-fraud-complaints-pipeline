# Data classification

| Item | Classification | Notes |
|---|---|---|
| CFPB complaint data (raw, staging, mart) | Public | Published by the CFPB for public use. Consumer narratives and personal details are not included. |
| Dashboards on Tableau Public | Public | Contain aggregated counts only. |
| Database credentials (.env) | Confidential | Never committed to git. `.env.example` holds blank placeholders only. |

## Handling rules
- Credentials are loaded from environment variables, never written in code or docs.
- No personal data is collected, so no masking is needed. If a future source contains personal data, it would need re-classification before use.
- Anyone can reproduce the pipeline from the public API, so there is no access restriction on the data itself.
