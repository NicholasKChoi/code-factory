ENG-073 simplify 1

Trimmed and committed f592c42 (branch eng-073-allow-rules-prompt-called-scripts, nothing pushed):
- tests/acceptance/test_allow_coverage.py: `rules()` now calls `self.printed(*ALL_FLAGS)` instead of duplicating the run-and-parse code.
- CHANGELOG.md: wrapped one overlong line.

No assertion weakened, no allow rule scope changed. allow.sh untouched.
Checks: bash -n and shellcheck -S warning on allow.sh clean; acceptance suite 326 tests OK. No bot unit tests exist in this repo (only tests/acceptance).
