# Simplify batch ENG-178, ENG-188

Loaded references/common.md, the REPO.md styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), and LESSONS.md. Ran /simplify (reviewed directly, no sub-agents) in the ENG-178 checkout. Unit tests: `python3 -m unittest discover -s bot/tests` passed (118 tests, 41 skipped). No browser or e2e tests.

- eng-178-drive-resume-after-interactive: trimmed. bot/run.py `request_source` and `request_lean` parsed the request fields twice; they now share `request_field`. The rest of the diff (drive-loop.sh, docs/guide.md) was left as is. No prompt-file sentences touched.
- eng-188-guide-document-pass-driver-script: skipped, not trimmed (nothing above it to rebase onto). The branches are independent; neither was rebased.

simplify-proof: eng-178-drive-resume-after-interactive commit 96c171088ac30ecc60a1a0fa6e1d9971a0e52c23

New tip of eng-178-drive-resume-after-interactive: 96c171088ac30ecc60a1a0fa6e1d9971a0e52c23
