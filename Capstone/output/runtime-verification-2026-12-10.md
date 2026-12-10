# Runtime Verification Record

Date: December 10, 2026

## Identified working runtime

The manually identified Streamlit runtime is:

```text
C:\Users\Kaosi\ai-finance\.venv\Scripts\python.exe
Python 3.14.10
Streamlit 1.66.0
pandas 3.0.6
NumPy 2.5.4
```

The runtime requirements are pinned in `requirements.txt` to those reported versions. The application imports Streamlit and pandas directly. NumPy is included as an explicit runtime dependency because pandas and Streamlit operation relies on the verified NumPy installation.

## Verified manual execution

I manually executed the complete ordinary development suite in the working VS Code Streamlit terminal. The final post-remediation transcript is preserved in `output/runtime-test-results-final-2026-12-10.txt`.

| Result | Observed value |
|---|---:|
| Tests executed | 53 |
| Passed | 53 |
| Failures | 0 |
| Errors | 0 |
| Skipped | 0 |
| Elapsed time | 8.586 seconds |
| Final result | OK |

The passing suite includes the two Streamlit AppTests that were previously unavailable: all six navigation pages render, and the synthetic pending, rejected, corrected, and approved AI-review states pass without a live API request.

## Codex-session limitation

The specified interpreter was not executable from the Codex session. Its virtual-environment launcher attempted to reach an inaccessible base interpreter and returned:

```text
did not find executable at 'C:\Users\Kaosi\AppData\Local\Programs\Python\Python314\python.exe': Access is denied.
```

Codex did not independently execute the manual 53-test run. No package was installed, removed, or upgraded.

The earlier 49-test transcripts remain historical records: `runtime-test-results-2026-12-10.txt` reports 6.382 seconds and `runtime-test-results-post-remediation-2026-12-10.txt` reports 4.129 seconds. They are not the final 53-test result.

## Commands to execute in the working Streamlit terminal

From the `ai-finance` workspace:

```powershell
python -c "import sys, streamlit, pandas, numpy; print(sys.executable); print(sys.version); print('streamlit', streamlit.__version__); print('pandas', pandas.__version__); print('numpy', numpy.__version__)"
python Capstone/src/run_development_validation.py
python -m streamlit run Capstone/app.py
```

The development-validation command includes `tests/test_streamlit_app.py`. The documented manual run passed all six navigation-page smoke tests and synthetic pending, rejected, corrected, and approved AI-review states without a live API request.

## Portable README commands

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r Capstone/requirements.txt
python Capstone/src/run_development_validation.py
python -m streamlit run Capstone/app.py
```

The deterministic corporate, investment, and integration functions do not require `GENAI_API_KEY`. Live Purdue AI review is optional and requires that key in the process environment. Do not add it to a repository file.
