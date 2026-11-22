# ENG-140 review 8

Delta review of `cc858c7..ca46862` (text-only rework of the findings in review-6).

**Verdict: APPROVE**

- Finding 1 (`commands/file.md`): the replacement text landed verbatim. The surviving facts hold: the item is filed, the drive request waits for the owner's bot, and the `control.py` stdout is not shown.
- Finding 2 (`docs/guide.md`): the replacement sentence landed verbatim. The surviving facts hold: it applies only when no bot serves the project yet, the single start needs a `QUESTIONS.md`, `manual` means nothing starts and the request waits, and otherwise the normal-shell fallback is shown. The added clause "or when the start fails" is backed by the non-zero exit handling in `file.md` and `drive.md`.
- The delta touches only those two files and only those two sentences, so it introduces nothing new.
- Lint and the other criteria were not re-run: the change is prose and nothing else moved.
- Non-blocking: the `file.md` line is now long, and the markdown is not wrapped.
