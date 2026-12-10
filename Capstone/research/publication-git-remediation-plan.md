# Proposed Publication-Repository Remediation Plan

This plan is intentionally not executed. The separate publication repository contains one unpublished Capstone commit, `b0849a049fab1672e79c68a5c49e5c554589c670`, that includes archives with unresolved redistribution permissions. Removing files in a later commit would leave them in the unpublished commit’s history. The correct response is to construct a clean replacement branch from the existing published `origin/main` history, preserve the unpublished commit locally as a backup reference, and publish only the clean replacement branch after review.

## What remains preserved

- The existing remote history, including Project 1 and Project 2, is untouched because the clean branch starts from `origin/main`.
- The unpublished commit remains recoverable through a local backup branch.
- The original local source archives and the locked-prediction record remain preserved outside the public publication tree.
- The locked-prediction record remains accurately labeled as historical evidence tied to the prior baseline, not as completed validation of the corrected baseline.

## Proposed commands after approval

Run these only from `C:\Users\Kaosi\ai-finance\Kaosi-FIN-439-publish` after making a separate backup of the active Capstone workspace.

```powershell
$git = 'C:\Program Files\Git\cmd\git.exe'
$repo = 'C:\Users\Kaosi\ai-finance\Kaosi-FIN-439-publish'

# Read-only verification and durable local pointer to the unpublished snapshot.
& $git -C $repo fetch origin
& $git -C $repo branch capstone-unpublished-backup b0849a049fab1672e79c68a5c49e5c554589c670
& $git -C $repo show --stat capstone-unpublished-backup

# Start a replacement publication branch from the already published history.
& $git -C $repo switch -c capstone-publication-clean origin/main
```

Copy only the approved public inventory to `capstone-publication-clean`: application/source code, tests, pinned requirements, README, analyst-authored research, source locators, safe output summaries, AI records without credentials, and data-acquisition instructions. Exclude raw Yahoo, ALFRED, and Damodaran archives; Yahoo-derived processed price/return files; virtual environments; caches; `.env` files; and raw source copies without confirmed redistribution rights.

Before creating the replacement commit, verify the staged tree:

```powershell
& $git -C $repo status --short
& $git -C $repo diff --check
& $git -C $repo ls-files | Select-String -Pattern '(^|/)(data/raw/|\.env$|__pycache__/|\.venv/|\.python314/)|yahoo-.*\.json$|alfred-.*\.csv$|damodaran-.*\.html$'
& $git -C $repo grep -n -I -E 'GENAI_API_KEY\s*=\s*[^$[:space:]]+|Authorization:\s*Bearer\s+[^[:space:]]+' -- ':!Capstone/.env.example'
```

The two final commands should produce no prohibited tracked files or credentials. Then review the clean tree against the approved inventory and run the available validation command from the verified runtime before committing:

```powershell
& '.\.venv\Scripts\python.exe' Capstone\research\verify_reproduction_data.py --mode reconstructed
& '.\.venv\Scripts\python.exe' Capstone\src\run_development_validation.py
& $git -C $repo add -- Capstone .gitignore
& $git -C $repo diff --cached --check
& $git -C $repo diff --cached --name-only
```

Only after review should the clean branch be committed and compared with the remote parent. Because it is based on `origin/main`, a later approved push can fast-forward `main` without rewriting published Project 1 or Project 2 history:

```powershell
& $git -C $repo commit -m 'Add publication-safe Meridian Capstone'
& $git -C $repo log --oneline origin/main..HEAD
& $git -C $repo diff --stat origin/main..HEAD
```

Do not delete the backup branch or original local evidence until the course submission and repository review are complete.
