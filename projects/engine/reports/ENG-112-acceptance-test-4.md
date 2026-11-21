# ENG-112 acceptance-test report 4

Verdict: PASS. Branch eng-112-serve-state-dir, tip facd361. No commit made (no new tests needed; no files changed).

## Coverage
tests/acceptance/test_serve.py (added by the diff) covers criteria 1-4 through the real boundary (serve.sh subprocess), so I wrote no duplicates:
- other-TMPDIR status/stop + port freed (criterion 1)
- default dir under XDG_STATE_HOME; unset/empty XDG falls back to $HOME/.local/state, TMPDIR stays empty (criterion 2)
- CODE_FACTORY_SERVE_DIR override (criterion 3)
- uncreatable state dir: nonzero, message, no server, nothing under TMPDIR (criterion 4)
Criterion 5 (header comment wording) not expressible: a wording test is barred by CLAUDE.md; header read manually, lines 12-13 name XDG_STATE_HOME/HOME, not TMPDIR. Criterion 6 (bash -n/shellcheck) is lint; not run by me, no files written.

## Run
Full `python3 -m unittest discover -s tests/acceptance`: 523 tests, OK (186 s). Harness ran.

## Mutation checks (scripts/serve.sh, each undone with git checkout; final git diff --exit-code clean)
- line 16 -> `${TMPDIR:-/tmp}/code-factory-serve`: test_other_tmpdir (`'stopped' != 'running'`), test_default_dir (isfile False), test_serve_dir_override (isfile False) all fail.
- line 16 `XDG_STATE_HOME:-` -> `XDG_STATE_HOME-`: fallback test fails on row xdg='' only (1 != 0); row None still passes, as expected.
- line 16 `$HOME/.local/state` -> `/nonexistent-x`: both rows (None, '') fail.
- line 16 drop CODE_FACTORY_SERVE_DIR: override test fails (isfile False).
- line 17 `mkdir -p ... || true`: uncreatable test fails on message assertion.
- line 17 message text changed: fails on message assertion.
- line 17 `exit 1` -> `exit 0`: fails on nonzero-return assertion (0 == 0).
- line 17 fallback to TMPDIR dir on mkdir failure: fails on assertNotEqual(returncode) (0 == 0). Note: the later "no server" and "TMPDIR empty" assertions in that test were not reached by any break that passed the earlier assertions, so they were not independently failed; the TMPDIR-empty assertions in the default-dir and fallback tests were failed by the TMPDIR mutation only via earlier assertions. Low risk; not deleted.

## Failures
None.

## Out of scope / notes
Stray http.server PID 9255 left untouched. Nothing I started still runs.
