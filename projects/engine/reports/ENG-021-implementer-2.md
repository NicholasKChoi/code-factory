# ENG-021 implementer-2 (rework 1)

- Branch: eng-021-push-over-https-fallback, tip ec53492680de18e331fb81a83be421f4295c8709
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-021-push-over-https-fallback

Both Required fixes are done and committed in one commit:
- [x] scripts/push.sh line 16 replaced with the exact text given.
- [x] `git update-index --chmod=+x scripts/push.sh`; the index now shows 100755.

Checks: `bash -n` and `shellcheck -S warning` on push.sh are clean. `test_push.py` run through unittest discover passes, 9 tests OK. I did not run codegen, build, the full lint or the full acceptance suite, because only a comment line and a file mode changed.

Doc claim added: "Exit status: the last attempt's; 2 when CODE_FACTORY_PUSH_TIMEOUT is not a whole number of seconds or the checkout dir does not exist, 1 when no checkout dir is given." Backing code in scripts/push.sh: the `:?` check on the dir argument, and the two `exit 2` lines for the timeout regex and the `-d` test.

No tests added or edited, so there are no mutation checks. No out-of-scope findings.

Status: needs_review
