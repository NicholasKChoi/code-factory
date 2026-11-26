# ENG-152 implementer report (7), Rework 1

Ticket ENG-152, branch `eng-152-run-pass-fast-path` (stacked on `eng-151-verdict-py`, `980135c`), tip
`d904e358db4d8fb5fb8de6064d15f48e1e03fbf3` (one new commit over `8c13289`), checkout
`/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-152-run-pass-fast-path`.

**Status: needs_review**

Checkout: `checkout.sh task ... eng-152-run-pass-fast-path origin/main` printed `reused ... 8c13289`.
The checkout held no `origin/eng-152-run-pass-fast-path` ref, so the own-commit check was skipped
(common.md Skips), and the tip did not change.

## Required fixes (all six ticked in the ticket)

1. Tests added: the cap boundary in `test_cap_and_threshold` (new row ENG-3 at reworkCount 2 must end
   `rework`/`3`), `PrescanTest.test_rework_at_cap_runs` (a `rework` row at reworkCount 3, cap 3, is not
   refused), and the `spec_ready` dependency row ENG-9 in `test_spec_ready_promoted`. The two-session
   cost and headline case is in `test_stdout_log_and_commit` (review 0.5 + 0.25 gives `cost: 0.75`, and
   the headline lists both rows; `--max-parallel 1` pins the move order). Removed the self-comparing
   assertion from `test_usage_limit`.
2. `release_lock` now calls `self.renew_thread.join()` after `renew_stop.set()` and before
   `lock.sh release`.
3. Delta strings replaced verbatim with review finding 7's text. `test_impl_defect_then_delta_review`
   and `test_text_only_delta` now match the new strings.
4. Text fixes from findings 8 to 11 applied verbatim: the header, the `choose_model` docstring, the
   `bounce` docstring, the `# noqa` comment, the test module docstring, and the CHANGELOG entry
   ("Nothing calls it yet."). Two pieces of new text are rewrapped to fit the line width.
5. Consolidation: `test_pr_reads` is a table over the three gh rows with one checkpoint.
   `ReviewStageTest.rework_loop_row()` serves four tests. `ModelTableTest.ROWS` is a 16-row table
   checked with `subTest`, and each row now checks the full `(model, overridden)` tuple.
6. Mutation check rerun: 248 breaks, all caught. The full record is at the end.

## Test edits beyond the checklist, made to pass the mutation rule

- Assertions deleted because no break could fail them:
  - `test_spec_ready_promoted`: the "ENG-9 is `spec_ready` before the run" check. It is a fixture
    precondition that no production break reaches.
  - `test_spec_ready_promoted`: `assertNotIn("set ENG-9 ready")`. Every `set_row` writes both the
    log line and the status, so no break fails one check and not the other. The kept check is
    ENG-9's status after the run.
  - `test_request_changes_writes_rework`: the outside `ticket-lint.py` run. The earlier assertions
    already pin the whole ticket byte for byte, so no break can make lint fail while they pass. The
    driver's own lint still decides the `rework` status.
  - `test_cap_and_threshold`: the ENG-3 `## Rework 1` regex. Status `rework`/`3` is set only after
    the section is written and linted.
  - `test_multi_bounce`: `assertNotIn("acceptance-test=")`. `review={b};` (semicolon right after the
    tip) fails on any extra entry.
  - `test_unexpected_config_exception`: the lock-free check. The config read runs before the lock is
    taken, as review noted. `test_graph_failure` covers the lock being free after an exception.
- Assertions moved so each one can be the first to fail under its own break:
  - `test_chore_budget`: calls before rc.
  - `test_approve_then_pass`: status before rc.
  - `test_request_changes_writes_rework`: rc after the section checks.
  - `test_criterion_past_list`: ticket unchanged before rc.
  - `test_lint_failure_after_rework`: rc after the row and handoff checks.
  - `test_dry_run`: calls before rc and changed.
- Test bug fixed in `test_models_forms`. Each row restored REPO.md with `git checkout`, but
  `run_driver` commits REPO.md, so the block-form lines from row 4 leaked into row 6. Row 6
  (4-space indent) then failed on a duplicate `review` key instead of the indent rule. Each row now
  rewrites the original text first.
- `test_side_states` now expects `row ENG-<st> <st>`. The old `ENG-<st> <st>` also matched
  `unknown status ENG-<st> <st>`, so dropping a status from the side-state tuple passed.
- `test_needs_spec_not_respecced`, `test_rework_above_cap`, `test_rework_at_cap_runs`: ENG-8 now has a
  ticket (`self.row`). A break then reaches the reason check instead of crashing on a missing ticket.
- `test_usage` rows run under `subTest`. `test_push` compares `remote.split()[:1]`, so a missing push
  fails the assertion instead of raising IndexError.
- Pre-existing tests edited: none. Every test in the file is added by this branch.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_run_pass.py` (the single-file run of the
  acceptance spec this branch adds), in the task checkout: 66 tests OK (57 s).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 OK, 36 skipped (discord.py
  absent locally, as REPO.md Tooling gaps says).
- `commands.lint` (bash -n, py_compile of bot/scripts/tests, shellcheck -S warning): exit 0.
- No codegen or build commands are set. I did not run the full `commands.acceptance` suite, because
  that run belongs to acceptance-test.
- Invariants the tests encode: prescan refusals change nothing; graph transitions per stage; the cap
  and threshold boundaries; the Rework writer's exact section and criterion edits; delta tips;
  handoff line format and unique keys; launch flags and env; lock take, renew, and release.

## Mutation checks

- Ran in the `mutate-ENG-152` scratch:
  `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-152 eng-152-run-pass-fast-path eng-152-run-pass-fast-path`.
  The three modified files were copied in and committed there.
- Provisioning: none needed (stdlib only; no codegen; `acceptanceSetup` empty).
- Method: each break was applied by `/tmp/eng152_mut/harness.py`, one test was run, the failing
  assertion was read from the traceback, then `git checkout -- scripts/run-pass.py` and
  `git diff --exit-code` reset it. Breaks never stacked. After the last break the scratch diff was
  clean, then the scratch was removed (`removed .../mutate-ENG-152`).
- tree-record before the final run (taken after the last test edit, before the final scratch was
  created): `M CHANGELOG.md / M scripts/run-pass.py / M tests/acceptance/test_run_pass.py`,
  `hash 147b71eca03ab6a395bfac506e567103185c8cd8`. After removal: the same listing and
  `hash 147b71eca03ab6a395bfac506e567103185c8cd8`. They match.
- Earlier exploratory rounds ran in an earlier `mutate-ENG-152` scratch. They found the test issues
  above, and I edited the task checkout between rounds. That scratch was removed, and the record
  above belongs to the final full rerun of all 248 breaks against the committed state.
- Rejected alternatives used where a choice is named:
  - `>=` for `>` at both cap checks (`at-cap`, `cap-boundary`).
  - `>` for `>=` at the threshold (`threshold-gt`) and the chore budget (`chore-gt`).
  - Promotion without the dependency check (`promote-dep`).
  - Last session's cost instead of the sum (`out-cost-sum`), and only the last move in the headline
    (`out-headline`).
  - `any` instead of `all` for mechanical gaps (`unmarked-any`), and the mechanical rule applied to
    review NEEDS_SPEC (`nsr-model`).
  - Untagged backlog lines allowed (`backlog-untagged`), and the last tag instead of the first
    (`backlog-first-tag`).
  - Superseded treated as live (`superseded`).
  - Adopting the drifted risk (`drift-keep-risk`).
  - Setting `needs_spec` before the owner-gap check (`owner-status`).
  - Rolling the Rework back on a lint failure (`lint-rollback`).
  - Keeping the first review tip (`multi-b`), and any passed gate's tip for acceptance-test
    (`delta-acc-full`).
  - Skipping acceptance-test after a text-only rework (`textdelta-acceptance`).
  - Using stale rows across stages (`ready-next-stage`, `barrier-status`).
  - Silent skip of stacked rows (`stage2-dep-silent`, `bs-state`).
  - Ignoring the usage limit in the scheduler and worker (`limit-launches`).
  - Any-tier override (`mt-16`).
- Each entry below names the break (file:line at tip `d904e35`, old -> new), the test (and subTest
  row), and the assertion that failed. Every entry failed on its own assertion (a FAIL, not an
  ERROR).

- refused-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; PrescanTest.test_handoff_file; failed `self.assertEqual(p.returncode, 10, self.out + self.err)` [CAUGHT]
- refused-result: run-pass.py:1344 `print(f"result: {out['result']}")` -> `print(f"result: {out['result'].replace('needs-manager', 'nm').replace(`; PrescanTest.test_handoff_file; failed `self.assertEqual(self.field("result"), "needs-manager")` [CAUGHT]
- refused-calls: run-pass.py:1227 `self.phase("prescan") self.prescan()` -> `` (+1 more edit); PrescanTest.test_milestone_record; failed `self.assertEqual(self.calls(), [])` [CAUGHT]
- refused-clean: run-pass.py:1249 `except NeedsManager as e: out.update(result="needs-manager", reason=st` -> `except NeedsManager as e: out.update(result="needs-manager", reason=st`; PrescanTest.test_handoff_file; failed `self.assertTrue(self.state_clean())` [CAUGHT]
- refused-runlog: run-pass.py:1249 `except NeedsManager as e: out.update(result="needs-manager", reason=st` -> `except NeedsManager as e: out.update(result="needs-manager", reason=st`; PrescanTest.test_handoff_file; failed `self.assertEqual(self.run_logs(), logs)` [CAUGHT]
- refused-head: run-pass.py:1249 `except NeedsManager as e: out.update(result="needs-manager", reason=st` -> `except NeedsManager as e: out.update(result="needs-manager", reason=st`; PrescanTest.test_handoff_file; failed `self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)` [CAUGHT]
- handoff-file: run-pass.py:587 `need(os.path.exists(os.path.join(self.project, "reports", "driver-hand` -> `need(False and os.path.exists(os.path.join(self.project, "reports", "d`; PrescanTest.test_handoff_file; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- answered: run-pass.py:595 `parts[2].strip() == "answered"` -> `parts[2].strip() == "answeredX"`; PrescanTest.test_answered_board_item; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- backlog-untagged: run-pass.py:603 `need(not m or m.group(1) != "milestone"` -> `need(bool(m) and m.group(1) != "milestone"`; PrescanTest.test_backlog_item_not_milestone; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- backlog-first-tag: run-pass.py:602 `m = TAG.search(line)` -> `ms = list(TAG.finditer(line)) m = ms[-1] if ms else None`; PrescanTest.test_backlog_tagged_standalone; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- base-moved: run-pass.py:615 `need(base != cp.get("lastBaseSha"),` -> `need(False,`; PrescanTest.test_base_moved; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- pr-row1-draft: run-pass.py:623 `need(st.get("isDraft") is not True or st.get("state") != "OPEN"` -> `need(st.get("state") != "OPEN"`; PrescanTest.test_pr_reads (gh={'stdout': '{"isDraft":false,"state":"OPEN"}'}); failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- pr-row2-state: run-pass.py:623 `need(st.get("isDraft") is not True or st.get("state") != "OPEN"` -> `need(st.get("isDraft") is not True`; PrescanTest.test_pr_reads (gh={'stdout': '{"isDraft":true,"state":"MERGED"}'}); failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- pr-row3-read: run-pass.py:617 `out = read(lambda: self.sh(["gh", "pr", "view", str(n), "--repo", self` -> `out = self.sh(["gh", "pr", "view", str(n), "--repo", self.gh_repo(), "`; PrescanTest.test_pr_reads (gh={'code': 1}); failed `self.assertEqual(p.returncode, 10, self.out + self.err)` [CAUGHT]
- open-draft-passes: run-pass.py:623 `need(st.get("isDraft") is not True or st.get("state") != "OPEN"` -> `need(True`; PrescanTest.test_open_draft_pr_passes; failed `self.assertIn("pick: run (driver)", self.err)` [CAUGHT]
- side-blocked: run-pass.py:629 `("blocked", "bounced", "in_progress"), f"row` -> `("bounced", "in_progress"), f"row`; PrescanTest.test_side_states [blocked]; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- side-bounced: run-pass.py:629 `("blocked", "bounced", "in_progress"), f"row` -> `("blocked", "in_progress"), f"row`; PrescanTest.test_side_states [bounced]; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- side-in_progress: run-pass.py:629 `("blocked", "bounced", "in_progress"), f"row` -> `("blocked", "bounced"), f"row`; PrescanTest.test_side_states [in_progress]; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- needs-spec-gaps: run-pass.py:632 `need(bool(gaps),` -> `need(False,`; PrescanTest.test_needs_spec_not_respecced; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- unknown-status: run-pass.py:633 `need(st not in KNOWN,` -> `need(False,`; PrescanTest.test_unknown_status; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- superseded: run-pass.py:627 `if st in RETIRED: continue` -> `if st in ("integrated", "discarded"): continue`; PrescanTest.test_superseded_row_is_not_live; failed `self.assertIn("pick: run (driver)", self.err)` [CAUGHT]
- above-cap: run-pass.py:636 `need(cnt > self.cfg["reworkCap"],` -> `need(cnt > self.cfg["reworkCap"] + 1,`; PrescanTest.test_rework_above_cap; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- at-cap: run-pass.py:636 `need(cnt > self.cfg["reworkCap"],` -> `need(cnt >= self.cfg["reworkCap"],`; PrescanTest.test_rework_at_cap_runs; failed `self.assertIn("pick: run (driver)", self.err)` [CAUGHT]
- milestone: run-pass.py:637 `need(bool(cp.get("milestone")),` -> `need(False,`; PrescanTest.test_milestone_record; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- stale-body: run-pass.py:639 `need(bool(out.strip()), "stale-body` -> `need(False, "stale-body`; PrescanTest.test_stale_body_open; failed `self.assertIn(reason, self.field("reason"))` [CAUGHT]
- drained-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 3, "needs-manager": 10}.get(out["result"], 1)`; EmptyTest.test_drained; failed `self.assertEqual(p.returncode, 0, self.err)` [CAUGHT]
- drained-headline: run-pass.py:1097 `return "drained"` -> `return "none"`; EmptyTest.test_drained; failed `self.assertEqual(self.field("headline"), "drained")` [CAUGHT]
- drained-changed: run-pass.py:1345 `print(f"changed: {'yes' if p.changed else 'no'}")` -> `print(f"changed: {'no' if p.changed else 'yes'}")`; EmptyTest.test_drained; failed `self.assertEqual(self.field("changed"), "no")` [CAUGHT]
- drained-cost: run-pass.py:1346 `print(f"cost: {round(p.cost, 6):g}")` -> `print(f"cost: {p.cost}")`; EmptyTest.test_drained; failed `self.assertEqual(self.field("cost"), "0")` [CAUGHT]
- drained-head: run-pass.py:1245 `self.write_handoff() if out["result"] == "ok" and self.handoff:` -> `self.mark_dirty() self.write_handoff() if out["result"] == "ok" and se`; EmptyTest.test_drained; failed `self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)` [CAUGHT]
- drained-runlog: run-pass.py:1245 `self.write_handoff() if out["result"] == "ok" and self.handoff:` -> `self.mark_dirty() self.write_handoff() if out["result"] == "ok" and se` (+1 more edit); EmptyTest.test_drained; failed `self.assertEqual(self.run_logs(), [])` [CAUGHT]
- usage-row-noargs: run-pass.py:1337 `if project is None or not os.path.isdir(project):` -> `if project is not None and not os.path.isdir(project):`; EmptyTest.test_usage (args=[]); failed `self.assertEqual(p.returncode, 2)` [CAUGHT]
- usage-row-zero: run-pass.py:1328 `re.fullmatch(r"[1-9][0-9]*", args[0])` -> `re.fullmatch(r"[0-9]+", args[0])`; EmptyTest.test_usage (args=['--max-parallel', '0']); failed `self.assertEqual(p.returncode, 2)` [CAUGHT]
- usage-row-bogus: run-pass.py:1332 `elif a.startswith("-") or project is not None:` -> `elif a.startswith("-"): continue elif project is not None:`; EmptyTest.test_usage (args=['--bogus']); failed `self.assertEqual(p.returncode, 2)` [CAUGHT]
- usage-stdout: run-pass.py:1329 `print(usage, file=sys.stderr)` -> `print(usage)`; EmptyTest.test_usage (args=[]); failed `self.assertEqual(p.stdout, "")` [CAUGHT]
- ready-set: run-pass.py:830 `if v.word == "READY":` -> `if v.word == "READYX":`; SpecStageTest.test_ready_standard_row; failed `self.assertRegex(self.err, rf"(?m) set {rid} {status}( |$)")` [CAUGHT]
- ready-next-stage: run-pass.py:1240 `stage(self.rows())` -> `stage(rows)`; SpecStageTest.test_ready_standard_row; failed `self.assertEqual(self.get()["status"], "in_progress", "the same pass goes on to the implementer")` [CAUGHT]
- low-no-gate: run-pass.py:797 `if r["risk"] == "low": self.mark_dirty()` -> `if r["risk"] == "lowX": self.mark_dirty()`; SpecStageTest.test_low_row_is_linted; failed `self.assertEqual(self.calls("spec-gate"), [])` [CAUGHT]
- low-set: run-pass.py:803 `self.log(f"spec check {rid}: lint clean (low)") self.spec_pass(rid, r,` -> `self.log(f"spec check {rid}: lint clean (low)")`; SpecStageTest.test_low_row_is_linted; failed `self.assertRegex(self.err, rf"(?m) set {rid} {status}( |$)")` [CAUGHT]
- low-line: run-pass.py:803 `self.log(f"spec check {rid}: lint clean (low)")` -> ``; SpecStageTest.test_low_row_is_linted; failed `self.assertIn("spec check ENG-7: lint clean (low)", self.err)` [CAUGHT]
- open-dep-spec-ready: run-pass.py:824 `if self.deps_integrated(r, rows): self.set_row(rid, status="ready") se` -> `if True: self.set_row(rid, status="ready") self.in_flight`; SpecStageTest.test_ready_with_open_dependency_stays_spec_ready; failed `self.assertEqual(self.get()["status"], "spec_ready")` [CAUGHT]
- mech-rc: run-pass.py:859 `if v.keys.get("risk") != r["risk"]:` -> `if v.keys.get("risk") == r["risk"]:`; SpecStageTest.test_mechanical_gaps_respec_on_sonnet; failed `self.assertEqual(p.returncode, 0, self.out + self.err)` [CAUGHT]
- mech-model: run-pass.py:844 `mech = from_spec_gate and all(g.tag == "mechanical" for g in v.gaps)` -> `mech = False`; SpecStageTest.test_mechanical_gaps_respec_on_sonnet; failed `self.assertEqual(self.calls("ticket")[0]["model"], "sonnet")` [CAUGHT]
- mech-status: run-pass.py:842 `self.set_row(rid, gate=gate, status="needs_spec")` -> `pass`; SpecStageTest.test_mechanical_gaps_respec_on_sonnet; failed `self.assertEqual(self.get()["status"], "needs_spec")` [CAUGHT]
- mech-prompt: run-pass.py:1307 `return [f"Re-spec mode. Findings: {x['findings']}"]` -> `return ["Re-spec mode."]`; SpecStageTest.test_mechanical_gaps_respec_on_sonnet; failed `self.assertIn(self.calls("spec-gate")[0]["report"], self.calls("ticket")[0]["prompt"])` [CAUGHT]
- unmarked-any: run-pass.py:844 `mech = from_spec_gate and all(g.tag == "mechanical" for g in v.gaps)` -> `mech = from_spec_gate and any(g.tag == "mechanical" for g in v.gaps)`; SpecStageTest.test_unmarked_gap_respec_on_opus; failed `self.assertEqual(self.calls("ticket")[0]["model"], "opus")` [CAUGHT]
- owner-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; SpecStageTest.test_owner_gap_hands_off; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- owner-calls: run-pass.py:837 `if any(g.tag == "owner" for g in v.gaps):` -> `if False:`; SpecStageTest.test_owner_gap_hands_off; failed `self.assertEqual(self.calls("ticket"), [])` [CAUGHT]
- owner-len: run-pass.py:838 `self.add_handoff(rid, "return", ln["agent"], ln["report"], v.word, "ow` -> `self.add_handoff(rid, "return", ln["agent"], ln["report"], v.word, "ow`; SpecStageTest.test_owner_gap_hands_off; failed `self.assertEqual(len(lines), 1)` [CAUGHT]
- owner-regex: run-pass.py:838 `self.add_handoff(rid, "return", ln["agent"], ln["report"], v.word, "ow` -> `self.add_handoff(rid, "state", ln["agent"], ln["report"], v.word, "own`; SpecStageTest.test_owner_gap_hands_off; failed `self.assertRegex(lines[0], r"^h1 ENG-7 return spec-gate reports/ENG-7-spec-gate-1\.md NEEDS_SPEC ")` [CAUGHT]
- owner-reason: run-pass.py:1247 `reason=f"handoff: {len(self.handoff)} items"` -> `reason="handoff"`; SpecStageTest.test_owner_gap_hands_off; failed `self.assertEqual(self.field("reason"), "handoff: 1 items")` [CAUGHT]
- owner-status: run-pass.py:836 `rid, r = ln["id"], ln["row"] if any(g.tag == "owner" for g in v.gaps):` -> `rid, r = ln["id"], ln["row"] self.set_row(rid, gate=gate, status="need`; SpecStageTest.test_owner_gap_hands_off; failed `self.assertEqual(self.get()["status"], "draft")` [CAUGHT]
- started-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; SpecStageTest.test_respecced_started_work_goes_to_rework; failed `self.assertEqual(p.returncode, 10, self.out + self.err)` [CAUGHT]
- started-rework: run-pass.py:820 `if r["branch"]: self.set_row(rid, status="rework")` -> `if False: self.set_row(rid, status="rework")`; SpecStageTest.test_respecced_started_work_goes_to_rework; failed `self.assertIn("set ENG-7 rework", self.err)` [CAUGHT]
- started-not-spec-ready: run-pass.py:821 `self.set_row(rid, status="rework") else:` -> `self.set_row(rid, status="spec_ready") self.set_row(rid, status="rewor`; SpecStageTest.test_respecced_started_work_goes_to_rework; failed `self.assertNotIn("set ENG-7 spec_ready", self.err)` [CAUGHT]
- promote: run-pass.py:816 `if r["status"] == "spec_ready" and rid not in checked and` -> `if False and r["status"] == "spec_ready" and rid not in checked and`; SpecStageTest.test_spec_ready_promoted; failed `self.assertIn("set ENG-7 ready", self.err)` [CAUGHT]
- promote-dep: run-pass.py:816 `if r["status"] == "spec_ready" and rid not in checked and self.deps_in` -> `if r["status"] == "spec_ready" and rid not in checked:`; SpecStageTest.test_spec_ready_promoted; failed `self.assertEqual(self.get("ENG-9")["status"], "spec_ready")` [CAUGHT]
- drift-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; SpecStageTest.test_risk_drift_hands_off; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- drift-why: run-pass.py:860 `f"risk {r['risk']} -> {v.keys.get('risk')}"` -> `"risk drift"`; SpecStageTest.test_risk_drift_hands_off; failed `self.assertRegex(self.handoff()[0], r"^h1 ENG-7 return ticket \S+ WRITTEN risk standard -> high$")` [CAUGHT]
- drift-keep-risk: run-pass.py:859 `if v.keys.get("risk") != r["risk"]:` -> `if v.keys.get("risk") != r["risk"]: self.set_row(rid, risk=v.keys.get(`; SpecStageTest.test_risk_drift_hands_off; failed `self.assertEqual((row["status"], row["risk"]), ("needs_spec", "standard"))` [CAUGHT]
- build-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ImplementerStageTest.test_ready_row_builds; failed `self.assertEqual(p.returncode, 10, self.out + self.err)` [CAUGHT]
- build-in-progress: run-pass.py:926 `self.set_row(rid, status="in_progress", branch=branch)` -> `self.set_row(rid, branch=branch)`; ImplementerStageTest.test_ready_row_builds; failed `self.assertEqual(call["status"], "in_progress")` [CAUGHT]
- build-model: run-pass.py:268 `model = "opus" if tier == "high" or rework_text is False else "sonnet"` -> `model = "opus" if tier != "low" or rework_text is False else "sonnet"`; ImplementerStageTest.test_ready_row_builds; failed `self.assertEqual(call["model"], "sonnet")` [CAUGHT]
- build-cwd: run-pass.py:732 `cwd = self.checkout_dir(row["branch"]) if row.get("branch") else self.` -> `cwd = self.factory`; ImplementerStageTest.test_ready_row_builds; failed `self.assertEqual(call["cwd"], d)` [CAUGHT]
- build-branch: run-pass.py:926 `self.set_row(rid, status="in_progress", branch=branch)` -> `self.set_row(rid, status="in_progress")`; ImplementerStageTest.test_ready_row_builds; failed `self.assertEqual(row["branch"], "eng-7-add-widget")` [CAUGHT]
- build-tip: run-pass.py:935 `self.set_row(rid, status="needs_review", branchTip=tip)` -> `self.set_row(rid, status="needs_review")`; ImplementerStageTest.test_ready_row_builds; failed `self.assertEqual(row["branchTip"], self.s.git("rev-parse", "HEAD", cwd=d))` [CAUGHT]
- build-status: run-pass.py:935 `self.set_row(rid, status="needs_review", branchTip=tip)` -> `self.set_row(rid, status="reviewed", branchTip=tip)`; ImplementerStageTest.test_ready_row_builds; failed `self.assertEqual(row["status"], "needs_review")` [CAUGHT]
- build-blocker: run-pass.py:1016 `self.add_handoff(rid, "return", "review", ln["report"], v.word, f"revi` -> `self.add_handoff(rid, "error", "review", ln["report"], v.word, f"revie`; ImplementerStageTest.test_ready_row_builds; failed `self.assertRegex(self.handoff()[0], r"^h1 ENG-7 return review \S+ BLOCKER ")` [CAUGHT]
- words-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ImplementerStageTest.test_bad_tip_and_other_words; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- words-row-needs_review: run-pass.py:934 `if v.word == "needs_review" and self.is_commit(r["branch"], tip):` -> `if v.word == "needs_review" and tip:`; ImplementerStageTest.test_bad_tip_and_other_words; failed `self.assertEqual(self.get(rid)["status"], "in_progress")` [CAUGHT]
- words-row-bounced: run-pass.py:937 `why = "bad tip" if v.word == "needs_review"` -> `if v.word == "bounced": self.set_row(rid, status="bounced") why = "bad`; ImplementerStageTest.test_bad_tip_and_other_words; failed `self.assertEqual(self.get(rid)["status"], "in_progress")` [CAUGHT]
- words-row-blocked: run-pass.py:937 `why = "bad tip" if v.word == "needs_review"` -> `if v.word == "blocked": self.set_row(rid, status="blocked") why = "bad`; ImplementerStageTest.test_bad_tip_and_other_words; failed `self.assertEqual(self.get(rid)["status"], "in_progress")` [CAUGHT]
- words-row-needs_spec: run-pass.py:937 `why = "bad tip" if v.word == "needs_review"` -> `if v.word == "needs_spec": self.set_row(rid, status="needs_spec") why `; ImplementerStageTest.test_bad_tip_and_other_words; failed `self.assertEqual(self.get(rid)["status"], "in_progress")` [CAUGHT]
- words-line: run-pass.py:938 `self.add_handoff(rid, "return", ln["agent"], ln["report"], v.word, why` -> `self.add_handoff(rid, "return", ln["agent"], ln["report"], "-", why)`; ImplementerStageTest.test_bad_tip_and_other_words; failed `self.assertTrue(any(re.match(rf"^h\d+ {rid} return implementer \S+ {word} ", ln) for ln in lines))` [CAUGHT]
- models-rework-opus: run-pass.py:268 `model = "opus" if tier == "high" or rework_text is False else "sonnet"` -> `model = "opus" if tier == "high" else "sonnet"`; ImplementerStageTest.test_models; failed `self.assertEqual(got, {"ENG-1": "opus", "ENG-2": "sonnet", "ENG-3": "opus"})` [CAUGHT]
- override-model: run-pass.py:276 `if isinstance(over, str): return over, True` -> ``; ImplementerStageTest.test_models_override; failed `self.assertEqual({c["model"] for c in self.calls("implementer")}, {"haiku"})` [CAUGHT]
- override-line: run-pass.py:738 `{', REPO.md models' if ln.get('over') else ''}` -> ``; ImplementerStageTest.test_models_override; failed `self.assertIn("REPO.md models", self.err)` [CAUGHT]
- pr-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ImplementerStageTest.test_rework_with_pr_and_open_dependency; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- pr-launch: run-pass.py:886 `if r["status"] == "rework" and r["pr"]:` -> `if r["status"] == "rework" and r["pr"] and False:`; ImplementerStageTest.test_rework_with_pr_and_open_dependency; failed `self.assertEqual(self.calls(), [])` [CAUGHT]
- pr-why: run-pass.py:887 `why="rework on open PR"` -> `why="open PR"`; ImplementerStageTest.test_rework_with_pr_and_open_dependency; failed `self.assertIn("h1 ENG-7 state - - - rework on open PR", lines)` [CAUGHT]
- stage2-dep-silent: run-pass.py:884 `self.add_handoff(rid, "state", why="dependsOn not integrated") continu` -> `continue if r["status"] == "rework" and r["pr"]:`; ImplementerStageTest.test_rework_with_pr_and_open_dependency; failed `self.assertTrue(any(ln.startswith("h2 ENG-8 state ") for ln in lines))` [CAUGHT]
- chore-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 3, "needs-manager": 10}.get(out["result"], 1)`; ImplementerStageTest.test_chore_budget; failed `self.assertEqual(p.returncode, 0, self.err)` [CAUGHT]
- chore-gt: run-pass.py:892 `waiting_on_owner >= self.cfg["choreBudget"]` -> `waiting_on_owner > self.cfg["choreBudget"]`; ImplementerStageTest.test_chore_budget; failed `self.assertEqual(self.calls(), [])` [CAUGHT]
- chore-line: run-pass.py:893 `self.log(f"chore-budget: {rid} waits ({waiting_on_owner} PRs on the ow` -> ``; ImplementerStageTest.test_chore_budget; failed `self.assertIn("chore-budget: ENG-7 waits (2 PRs on the owner)", self.err)` [CAUGHT]
- ap-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ReviewStageTest.test_approve_then_pass; failed `self.assertEqual(p.returncode, 10, self.out + self.err)` [CAUGHT]
- ap-tested: run-pass.py:1026 `self.set_row(rid, status="tested", branchTip=tip)` -> `self.set_row(rid, status="reviewed", branchTip=tip)`; ReviewStageTest.test_approve_then_pass; failed `self.assertEqual(self.get()["status"], "tested")` [CAUGHT]
- ap-handoff: run-pass.py:964 `why="tested, awaiting Batch gate"` -> `why="tested"`; ReviewStageTest.test_approve_then_pass; failed `self.assertEqual(self.handoff(), ["h1 ENG-7 state - - - tested, awaiting Batch gate"])` [CAUGHT]
- ap-model: run-pass.py:270 `model = "sonnet" if tier == "low" or delta_text else "opus"` -> `model = "sonnet" if tier != "high" or delta_text else "opus"`; ReviewStageTest.test_approve_then_pass; failed `self.assertEqual(self.calls("review")[0]["model"], "opus")` [CAUGHT]
- ap-risk: run-pass.py:1285 `out = [f"Risk: {x.get` -> `out = [f"Risk level: {x.get`; ReviewStageTest.test_approve_then_pass; failed `self.assertIn("Risk: standard", self.calls("review")[0]["prompt"])` [CAUGHT]
- skip-none: run-pass.py:983 `if r["risk"] == "low" or ttype == "Chore":` -> `if False:`; ReviewStageTest.test_skips; failed `self.assertEqual(self.calls("acceptance-test"), [])` [CAUGHT]
- skip-low-label: run-pass.py:985 `'low risk' if r['risk']` -> `'low' if r['risk']`; ReviewStageTest.test_skips; failed `self.assertIn("acceptance-test ENG-1: skipped (low risk)", self.err)` [CAUGHT]
- skip-chore-label: run-pass.py:985 `else 'Chore'})` -> `else 'chore'})`; ReviewStageTest.test_skips; failed `self.assertIn("acceptance-test ENG-2: skipped (Chore)", self.err)` [CAUGHT]
- skip-review-model: run-pass.py:270 `model = "sonnet" if tier == "low" or delta_text else "opus"` -> `model = "sonnet" if delta_text else "opus"`; ReviewStageTest.test_skips; failed `self.assertEqual(self.calls("review", "ENG-1")[0]["model"], "sonnet")` [CAUGHT]
- skip-status: run-pass.py:986 `self.set_row(rid, status="tested") self.in_flight.discard(rid) return ` -> `self.in_flight.discard(rid) return None`; ReviewStageTest.test_skips; failed `self.assertEqual(self.get(rid)["status"], "tested")` [CAUGHT]
- reviewed-no-review: run-pass.py:953 `if r["status"] == "needs_review": launches.append` -> `if r["status"] in ("needs_review", "reviewed"): launches.append`; ReviewStageTest.test_reviewed_row_gets_acceptance_only; failed `self.assertEqual(self.calls("review"), [])` [CAUGHT]
- reviewed-tested: run-pass.py:1026 `self.set_row(rid, status="tested", branchTip=tip)` -> `pass`; ReviewStageTest.test_reviewed_row_gets_acceptance_only; failed `self.assertEqual(self.get()["status"], "tested")` [CAUGHT]
- tip-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ReviewStageTest.test_tip_mismatches; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- tip-approve: run-pass.py:1000 `if v.keys.get("tip") != r["branchTip"]:` -> `if False:`; ReviewStageTest.test_tip_mismatches; failed `self.assertTrue(any(re.match(r"^h\d ENG-1 return review \S+ APPROVE ", ln) for ln in lines))` [CAUGHT]
- tip-pass: run-pass.py:1023 `if not self.is_commit(r["branch"], tip):` -> `if False:`; ReviewStageTest.test_tip_mismatches; failed `self.assertTrue(any(re.match(r"^h\d ENG-2 return acceptance-test \S+ PASS ", ln) for ln in lines))` [CAUGHT]
- tip-approve-status: run-pass.py:1001 `self.add_handoff(rid, "return", "review", ln["report"], v.word, "tip d` -> `self.set_row(rid, status="reviewed") self.add_handoff(rid, "return", "`; ReviewStageTest.test_tip_mismatches; failed `self.assertEqual(self.get("ENG-1")["status"], "needs_review")` [CAUGHT]
- tip-pass-status: run-pass.py:1024 `self.add_handoff(rid, "return", "acceptance-test", ln["report"], v.wor` -> `self.set_row(rid, status="tested") self.add_handoff(rid, "return", "ac`; ReviewStageTest.test_tip_mismatches; failed `self.assertEqual(self.get("ENG-2")["status"], "reviewed")` [CAUGHT]
- rc-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 3, "needs-manager": 10}.get(out["result"], 1)`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertEqual(p.returncode, 0, self.out + self.err)` [CAUGHT]
- rc-prefix: run-pass.py:1082 `body + "\n\n" + section` -> `body + "\n" + section`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertTrue(after.startswith(before.rstrip("\n") + "\n\n## Rework 1 - "))` [CAUGHT]
- rc-heading: run-pass.py:1078 `date = datetime.date.today().isoformat()` -> `date = datetime.date.today().strftime("%Y/%m/%d")`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertRegex(lines[0], r"^## Rework 1 - \d{4}-\d\d-\d\d \(review\)$")` [CAUGHT]
- rc-source: run-pass.py:1068 `for g in GATE_ORDER if g in passed) or "none"` -> `for g in GATE_ORDER if g in passed) or "-"`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertEqual(lines[1], f"Source: reports/ENG-7-review-1.md; passed tips: none; bounced tip: {tip}")` [CAUGHT]
- rc-header: run-pass.py:1081 `[head, src, "", "### Required fixes"]` -> `[head, src, "### Required fixes"]`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertEqual(lines[2:4], ["", "### Required fixes"])` [CAUGHT]
- rc-items: run-pass.py:1081 `[f.text for f in v.fixes]` -> `[f.text.split("\n")[0] for f in v.fixes]`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertEqual("\n".join(lines[4:]).rstrip("\n"), "\n".join(items))` [CAUGHT]
- rc-bump: run-pass.py:1090 `cells["reworkCount"] = str(count + 1)` -> `cells["reworkCount"] = str(count)`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertEqual((row["status"], row["reworkCount"]), ("rework", "1"))` [CAUGHT]
- rc-headline: run-pass.py:1101 `(f" ({gate})" if gate else "")` -> `""`; ReviewStageTest.test_request_changes_writes_rework; failed `self.assertEqual(self.field("headline"), "ENG-7 rework (review)")` [CAUGHT]
- text-heading: run-pass.py:1079 `({gate}{', text' if text_only else ''})` -> `({gate})`; ReviewStageTest.test_text_only_does_not_bump; failed `self.assertRegex(self.ticket_of(), r"(?m)^## Rework 1 - \S+ \(review, text\)$")` [CAUGHT]
- text-bump: run-pass.py:1089 `if not text_only: cells["reworkCount"]` -> `if True: cells["reworkCount"]`; ReviewStageTest.test_text_only_does_not_bump; failed `self.assertEqual((row["status"], row["reworkCount"]), ("rework", "1"))` [CAUGHT]
- crit-replace: run-pass.py:370 `replace[k - 1] =` -> `replace[k] =`; ReviewStageTest.test_criterion_edits; failed `self.assertTrue("\n".join(after).startswith("\n".join(expect).rstrip("\n") + "\n\n## Rework 1 - "))` [CAUGHT]
- crit-insert: run-pass.py:377 `insert_line = items[anchor][0] if anchor is not None else` -> `insert_line = items[-1][1] if anchor is not None else`; ReviewStageTest.test_criterion_edits; failed `self.assertTrue("\n".join(after).startswith("\n".join(expect).rstrip("\n") + "\n\n## Rework 1 - "))` [CAUGHT]
- past-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ReviewStageTest.test_criterion_past_list; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- past-unchanged: run-pass.py:361 `if k is not None and (k < 1 or k > len(items)):` -> `if False:`; ReviewStageTest.test_criterion_past_list; failed `self.assertEqual(self.ticket_of(), before)` [CAUGHT]
- past-kind: run-pass.py:1075 `self.add_handoff(rid, "return", gate, ln["report"], v.word, f"criterio` -> `self.add_handoff(rid, "error", gate, ln["report"], v.word, f"criterion`; ReviewStageTest.test_criterion_past_list; failed `self.assertRegex(self.handoff()[0], r"^h1 ENG-7 return review \S+ REQUEST_CHANGES ")` [CAUGHT]
- past-status: run-pass.py:1075 `self.add_handoff(rid, "return", gate, ln["report"], v.word, f"criterio` -> `self.set_row(rid, gate=gate, status="blocked") self.add_handoff(rid, "`; ReviewStageTest.test_criterion_past_list; failed `self.assertEqual(self.get()["status"], "needs_review")` [CAUGHT]
- cap-boundary: run-pass.py:1054 `if count + 1 > self.cfg["reworkCap"]:` -> `if count + 1 >= self.cfg["reworkCap"]:`; ReviewStageTest.test_cap_and_threshold; failed `self.assertEqual((row["status"], row["reworkCount"]), ("rework", "3"))` [CAUGHT]
- cap-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ReviewStageTest.test_cap_and_threshold; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- cap-off: run-pass.py:1054 `if count + 1 > self.cfg["reworkCap"]:` -> `if False:`; ReviewStageTest.test_cap_and_threshold; failed `self.assertEqual(len(lines), 2)` [CAUGHT]
- threshold-gt: run-pass.py:1058 `if nontext + 1 >= self.cfg["respecThreshold"]:` -> `if nontext + 1 > self.cfg["respecThreshold"]:`; ReviewStageTest.test_cap_and_threshold; failed `self.assertEqual(len(lines), 2)` [CAUGHT]
- cap-ticket: run-pass.py:1055 `self.add_handoff(rid, "return", gate, ln["report"], v.word, f"reworkCa` -> `self.write_ticket(r, text + "x") self.add_handoff(rid, "return", gate,`; ReviewStageTest.test_cap_and_threshold; failed `self.assertEqual(self.ticket_of(rid), before[rid])` [CAUGHT]
- cap-status: run-pass.py:1055 `self.add_handoff(rid, "return", gate, ln["report"], v.word, f"reworkCa` -> `self.set_row(rid, status="blocked") self.add_handoff(rid, "return", ga`; ReviewStageTest.test_cap_and_threshold; failed `self.assertEqual(self.get(rid)["status"], "needs_review")` [CAUGHT]
- delta-passed: run-pass.py:1066 `passed["review"] = r["branchTip"]` -> `pass`; ReviewStageTest.test_impl_defect_then_delta_review; failed `self.assertIn(f"passed tips: review={tip}; bounced tip: {tip}", self.ticket_of())` [CAUGHT]
- delta-status: run-pass.py:1088 `cells = {"status": "rework"}` -> `cells = {"status": "rework" if gate == "review" else "needs_review"}`; ReviewStageTest.test_impl_defect_then_delta_review; failed `self.assertEqual(self.get()["status"], "rework")` [CAUGHT]
- delta-review: run-pass.py:974 `elif d and "review" in d["passed"]:` -> `elif False:`; ReviewStageTest.test_impl_defect_then_delta_review; failed `self.assertIn(f"Delta mode: the tip you last approved is {tip}.", rev)` [CAUGHT]
- delta-acc-full: run-pass.py:991 `if d and "acceptance-test" in d["passed"]: extra["delta"] = d["passed"` -> `if d and d["passed"]: extra["delta"] = next(iter(d["passed"].values())`; ReviewStageTest.test_impl_defect_then_delta_review; failed `self.assertNotIn("Rework: the tip you last passed", self.calls("acceptance-test")[1]["prompt"])` [CAUGHT]
- delta-tested: run-pass.py:1026 `self.set_row(rid, status="tested", branchTip=tip)` -> `self.set_row(rid, status="reviewed", branchTip=tip)`; ReviewStageTest.test_impl_defect_then_delta_review; failed `self.assertEqual(self.get()["status"], "tested")` [CAUGHT]
- drop-first: run-pass.py:1066 `passed["review"] = r["branchTip"]` -> `pass`; ReviewStageTest.test_bouncing_gate_drops_its_own_tip; failed `self.assertIn(f"passed tips: review={tip};", sources[0])` [CAUGHT]
- drop-own: run-pass.py:1067 `passed.pop(gate, None)` -> ``; ReviewStageTest.test_bouncing_gate_drops_its_own_tip; failed `self.assertIn("passed tips: none;", sources[1])` [CAUGHT]
- textdelta-prompt: run-pass.py:970 `if d and d["text"] and d["gate"] == "review":` -> `if False:`; ReviewStageTest.test_text_only_delta; failed `self.assertIn(f"Delta mode: the tip you bounced is {tip} (a text-only rework).", rev["prompt"])` [CAUGHT]
- textdelta-model: run-pass.py:973 `delta_text = True` -> ``; ReviewStageTest.test_text_only_delta; failed `self.assertEqual(rev["model"], "sonnet")` [CAUGHT]
- textdelta-acceptance: run-pass.py:983 `if r["risk"] == "low" or ttype == "Chore":` -> `if r["risk"] == "low" or ttype == "Chore" or (r.get("delta") and r["de`; ReviewStageTest.test_text_only_delta; failed `self.assertEqual(len(self.calls("acceptance-test")), 1)` [CAUGHT]
- multi-tips-differ: run-pass.py:935 `self.set_row(rid, status="needs_review", branchTip=tip)` -> `self.set_row(rid, status="needs_review")`; ReviewStageTest.test_multi_bounce; failed `self.assertNotEqual(a, b)` [CAUGHT]
- multi-sources: run-pass.py:1081 `section = "\n".join([head, src, "", "### Required fixes"]` -> `section = "\n".join([head] + ([src] if passed else []) + ["", "### Req`; ReviewStageTest.test_multi_bounce; failed `self.assertEqual(len(sources), 3)` [CAUGHT]
- multi-a: run-pass.py:1066 `passed["review"] = r["branchTip"]` -> `pass`; ReviewStageTest.test_multi_bounce; failed `self.assertIn(f"passed tips: review={a};", sources[1])` [CAUGHT]
- multi-b: run-pass.py:1066 `passed["review"] = r["branchTip"]` -> `passed.setdefault("review", r["branchTip"])`; ReviewStageTest.test_multi_bounce; failed `self.assertIn(f"passed tips: review={b};", sources[2])` [CAUGHT]
- nsr-model: run-pass.py:844 `mech = from_spec_gate and all(g.tag == "mechanical" for g in v.gaps)` -> `mech = all(g.tag == "mechanical" for g in v.gaps)`; ReviewStageTest.test_needs_spec_from_review_on_opus; failed `self.assertEqual(self.calls("ticket")[0]["model"], "opus")` [CAUGHT]
- nsr-status: run-pass.py:842 `self.set_row(rid, gate=gate, status="needs_spec")` -> `pass`; ReviewStageTest.test_needs_spec_from_review_on_opus; failed `self.assertEqual(self.get()["status"], "needs_spec")` [CAUGHT]
- nsr-headline: run-pass.py:842 `self.set_row(rid, gate=gate, status="needs_spec")` -> `self.set_row(rid, status="needs_spec")`; ReviewStageTest.test_needs_spec_from_review_on_opus; failed `self.assertEqual(self.field("headline"), "ENG-7 needs_spec (review)")` [CAUGHT]
- bs-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; ReviewStageTest.test_blocker_and_stacked; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- bs-stacked-launch: run-pass.py:948 `if not self.deps_integrated(r, rows): self.add_handoff(rid, "state", w` -> `info = latest_rework`; ReviewStageTest.test_blocker_and_stacked; failed `self.assertEqual([c["id"] for c in self.calls("review")], ["ENG-1"])` [CAUGHT]
- bs-blocker: run-pass.py:1016 `self.add_handoff(rid, "return", "review", ln["report"], v.word, f"revi` -> `self.add_handoff(rid, "error", "review", ln["report"], v.word, f"revie`; ReviewStageTest.test_blocker_and_stacked; failed `self.assertTrue(any(re.match(r"^h\d ENG-1 return review \S+ BLOCKER ", ln) for ln in lines))` [CAUGHT]
- bs-state: run-pass.py:948 `if not self.deps_integrated(r, rows): self.add_handoff(rid, "state", w` -> `if not self.deps_integrated(r, rows): continue info = latest_rework`; ReviewStageTest.test_blocker_and_stacked; failed `self.assertTrue(any(re.match(r"^h\d ENG-2 state ", ln) for ln in lines))` [CAUGHT]
- bs-status: run-pass.py:1016 `self.add_handoff(rid, "return", "review", ln["report"], v.word, f"revi` -> `self.set_row(rid, status="blocked") self.add_handoff(rid, "return", "r`; ReviewStageTest.test_blocker_and_stacked; failed `self.assertEqual(self.get("ENG-1")["status"], "needs_review")` [CAUGHT]
- bs-clean: run-pass.py:1135 `paths = sorted(self.touched | (self.porcelain() - self.porcelain_start` -> `paths = sorted(self.touched)`; ReviewStageTest.test_blocker_and_stacked; failed `self.assertTrue(self.state_clean())` [CAUGHT]
- lint-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; FakePluginCase.test_lint_failure_after_rework; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- lint-rollback: run-pass.py:1086 `self.add_handoff(rid, "error", gate, ln["report"], v.word, f"ticket-li` -> `self.write_ticket(r, text) self.add_handoff(rid, "error", gate, ln["re`; FakePluginCase.test_lint_failure_after_rework; failed `self.assertIn("## Rework 1 - ", self.ticket_of())` [CAUGHT]
- lint-criteria: run-pass.py:1073 `lines = apply_criteria(lines, edits, n)` -> `apply_criteria(lines, edits, n)`; FakePluginCase.test_lint_failure_after_rework; failed `self.assertIn("- [ ] new text (rework 1)", self.ticket_of())` [CAUGHT]
- lint-ignored: run-pass.py:1083 `p = self.sh(["python3", self.script("ticket-lint.py"), self.ticket_pat` -> `p = self.sh(["python3", self.script("ticket-lint.py"), self.ticket_pat`; FakePluginCase.test_lint_failure_after_rework; failed `self.assertEqual((row["status"], row["reworkCount"]), ("needs_review", "0"))` [CAUGHT]
- lint-kind: run-pass.py:1086 `self.add_handoff(rid, "error", gate, ln["report"], v.word, f"ticket-li` -> `self.add_handoff(rid, "return", gate, ln["report"], v.word, f"ticket-l`; FakePluginCase.test_lint_failure_after_rework; failed `self.assertRegex(self.handoff()[0], r"^h1 ENG-7 error review \S+ REQUEST_CHANGES ticket-lint")` [CAUGHT]
- lint-clean: run-pass.py:1135 `paths = sorted(self.touched | (self.porcelain() - self.porcelain_start` -> `paths = sorted(self.touched)`; FakePluginCase.test_lint_failure_after_rework; failed `self.assertTrue(self.state_clean())` [CAUGHT]
- gf-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 10}.get(out["result"], 10)`; FakePluginCase.test_graph_failure; failed `self.assertEqual(p.returncode, 1, self.out + self.err)` [CAUGHT]
- gf-result: run-pass.py:1344 `print(f"result: {out['result']}")` -> `print(f"result: {out['result'].replace('needs-manager', 'nm').replace(`; FakePluginCase.test_graph_failure; failed `self.assertEqual(self.field("result"), "error")` [CAUGHT]
- gf-issue: run-pass.py:1258 `self.log(f"issue: driver error at {self.step}: {text}")` -> `self.log(f"issue: {text}")`; FakePluginCase.test_graph_failure; failed `self.assertRegex(log, r"issue: driver error at implementer: ")` [CAUGHT]
- gf-inflight: run-pass.py:1259 `for rid in sorted(self.in_flight):` -> `for rid in []:`; FakePluginCase.test_graph_failure; failed `self.assertTrue(any(ln.startswith("h1 ENG-7 error ") for ln in self.handoff()))` [CAUGHT]
- gf-commit: run-pass.py:1262 `self.commit("error")` -> ``; FakePluginCase.test_graph_failure; failed `self.assertTrue(self.state_clean())` [CAUGHT]
- gf-message: run-pass.py:1141 `f"code-factory: driver pass: {self.headline()}"` -> `f"code-factory: {self.headline()}"`; FakePluginCase.test_graph_failure; failed `self.assertIn("driver pass", self.s.git("log", "-1", "--format=%s", cwd=self.s.factory))` [CAUGHT]
- gf-lock: run-pass.py:1265 `finally: self.release_lock()` -> `` (+1 more edit); FakePluginCase.test_graph_failure; failed `self.assertEqual(self.s.run("scripts/lock.sh", "status", self.s.project).stdout.strip(), "")` [CAUGHT]
- rerun-none: run-pass.py:775 `if not ln.get("retry") and self.limit_hit is None:` -> `if False:`; LaunchTest.test_rerun_missing_and_unparsed; failed `self.assertEqual(len(reports), 2)` [CAUGHT]
- rerun-same-path: run-pass.py:647 `return out[1] if after and out[0] == after else out[0]` -> `return out[0]`; LaunchTest.test_rerun_missing_and_unparsed; failed `self.assertNotEqual(reports[0], reports[1])` [CAUGHT]
- rerun-result: run-pass.py:783 `ln["on_result"](ln, v)` -> `if not ln.get("retry"): ln["on_result"](ln, v)`; LaunchTest.test_rerun_missing_and_unparsed; failed `self.assertRegex(self.err, rf"(?m) set {rid} {status}( |$)")` [CAUGHT]
- second-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 0}.get(out["result"], 1)`; LaunchTest.test_second_failure_hands_off; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- second-len: run-pass.py:776 `ln["retry"] = True` -> `ln["retry"] = True self.add_handoff(rid, "error", agent, ln["report"],`; LaunchTest.test_second_failure_hands_off; failed `self.assertEqual(len(lines), 1)` [CAUGHT]
- second-why: run-pass.py:766 `why = "no report"` -> `why = "missing report"`; LaunchTest.test_second_failure_hands_off; failed `self.assertRegex(lines[0], r"^h1 ENG-7 error spec-gate reports/ENG-7-spec-gate-\d\.md - no report$")` [CAUGHT]
- handoff-regex: run-pass.py:1112 `" ".join(re.sub(r"\s+", "_", x) for x in item[:5])` -> `"\t".join(re.sub(r"\s+", "_", x) for x in item[:5])`; LaunchTest.test_second_failure_hands_off; failed `self.assertRegex(line, HANDOFF_LINE)` [CAUGHT]
- handoff-keys: run-pass.py:1112 `line = f"h{k} "` -> `line = "h1 "`; ReviewStageTest.test_cap_and_threshold; failed `self.assertEqual(len(keys), len(set(keys)))` [CAUGHT]
- par-len: run-pass.py:707 `queue = list(launches)` -> `queue = list(launches)[:self.max_parallel]`; LaunchTest.test_parallel_cap; failed `self.assertEqual(len(spans), 4)` [CAUGHT]
- par-cap: run-pass.py:709 `max_workers=self.max_parallel` -> `max_workers=8` (+1 more edit); LaunchTest.test_parallel_cap; failed `self.assertLessEqual(sum(1 for s, e in spans if s <= t < e), 2)` [CAUGHT]
- par-ready: run-pass.py:830 `if v.word == "READY": self.spec_pass(rid, r, rows)` -> `if v.word == "READY": if len(self.moves) < 2: self.spec_pass(rid, r, r`; LaunchTest.test_parallel_cap; failed `self.assertRegex(self.err, rf"(?m) set {rid} {status}( |$)")` [CAUGHT]
- barrier-ready: run-pass.py:830 `if v.word == "READY": self.spec_pass(rid, r, rows)` -> `if v.word == "READY": if len(self.moves) < 2: self.spec_pass(rid, r, r`; LaunchTest.test_barrier_no_lost_write; failed `self.assertRegex(self.err, rf"(?m) set {rid} {status}( |$)")` [CAUGHT]
- barrier-status: run-pass.py:1240 `stage(self.rows())` -> `stage(rows)`; LaunchTest.test_barrier_no_lost_write; failed `self.assertEqual({self.get(f"ENG-{i}")["status"] for i in range(1, 5)}, {"in_progress"})` [CAUGHT]
- out-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 3, "needs-manager": 10}.get(out["result"], 1)`; LaunchTest.test_stdout_log_and_commit; failed `self.assertEqual(p.returncode, 0, self.out + self.err)` [CAUGHT]
- out-agent7: run-pass.py:752 `f"agent: {agent} {rid} session={sid} "` -> `f"agent: {agent} {rid} sid={sid} "`; LaunchTest.test_stdout_log_and_commit; failed `self.assertRegex(self.out, r"(?m)^agent: review ENG-7 session=s-review-ENG-7-0 cost=0\.5 model=opus$")` [CAUGHT]
- out-agent8: run-pass.py:753 `f"cost={cost if isinstance(cost, (int, float)) else '-'} model` -> `f"cost={round(cost, 1) if isinstance(cost, (int, float)) else '-'} mod`; LaunchTest.test_stdout_log_and_commit; failed `self.assertRegex(self.out, r"(?m)^agent: review ENG-8 session=s-review-ENG-8-0 cost=0\.25 model=opus$")` [CAUGHT]
- out-cost-sum: run-pass.py:751 `self.cost += cost` -> `self.cost = cost`; LaunchTest.test_stdout_log_and_commit; failed `self.assertEqual(self.field("cost"), "0.75")` [CAUGHT]
- out-headline: run-pass.py:1102 `return "; ".join(parts)` -> `return parts[-1]`; LaunchTest.test_stdout_log_and_commit; failed `self.assertEqual(self.field("headline"), "ENG-7 rework (review); ENG-8 rework (review)")` [CAUGHT]
- out-changed: run-pass.py:1345 `print(f"changed: {'yes' if p.changed else 'no'}")` -> `print(f"changed: {'no' if p.changed else 'yes'}")`; LaunchTest.test_stdout_log_and_commit; failed `self.assertEqual(self.field("changed"), "yes")` [CAUGHT]
- out-log-head: run-pass.py:462 `f.write(f"mode: run (driver)\n` -> `f.write(f"mode: run\n`; LaunchTest.test_stdout_log_and_commit; failed `self.assertEqual(log[:2], ["mode: run (driver)", "questionBoard: false"])` [CAUGHT]
- out-launch: run-pass.py:738 `self.log(f"launch {ln['agent']} {ln['id']} ({ln['model']}` -> `self.log(f"launch {ln['agent']} {ln['id']} {ln['model']} (`; LaunchTest.test_stdout_log_and_commit; failed `self.assertTrue(any(ln.endswith("launch review ENG-7 (opus)") for ln in log))` [CAUGHT]
- out-return: run-pass.py:773 `self.log(f"return {agent} {rid} {word}")` -> `self.log(f"return {agent} {rid}: {word}")`; LaunchTest.test_stdout_log_and_commit; failed `self.assertTrue(any(ln.endswith("return review ENG-7 REQUEST_CHANGES") for ln in log))` [CAUGHT]
- out-set: run-pass.py:502 `"".join(f" {k}={v}" for k, v in cells.items()` -> `"".join(f" {k}:{v}" for k, v in cells.items()`; LaunchTest.test_stdout_log_and_commit; failed `self.assertTrue(any(ln.endswith("set ENG-7 rework reworkCount=1") for ln in log))` [CAUGHT]
- out-ended: run-pass.py:1132 `self.log(f"ended {self.now()} {ended}")` -> `self.log(f"ended {ended}")`; LaunchTest.test_stdout_log_and_commit; failed `self.assertRegex(log[-1], r"^\d\d:\d\d ended \d\d:\d\d ok$")` [CAUGHT]
- out-message: run-pass.py:1141 `f"code-factory: driver pass: {self.headline()}"` -> `f"code-factory: {self.headline()}"`; LaunchTest.test_stdout_log_and_commit; failed `self.assertEqual(self.s.git("log", "-1", "--format=%s", cwd=self.s.factory),` [CAUGHT]
- out-clean: run-pass.py:1135 `paths = sorted(self.touched | (self.porcelain() - self.porcelain_start` -> `paths = sorted(self.touched)`; LaunchTest.test_stdout_log_and_commit; failed `self.assertTrue(self.state_clean())` [CAUGHT]
- flags-plugin-dir: run-pass.py:669 `return cmd + ["--plugin-dir", PLUGIN_ROOT, "--strict-mcp-config"` -> `return cmd + ["--strict-mcp-config"`; LaunchTest.test_launch_flags; failed `self.assertIn("--plugin-dir", c["argv"])` [CAUGHT]
- flags-strict: run-pass.py:669 `PLUGIN_ROOT, "--strict-mcp-config", "--mcp-config"` -> `PLUGIN_ROOT, "--mcp-config"`; LaunchTest.test_launch_flags; failed `self.assertIn("--strict-mcp-config", c["argv"])` [CAUGHT]
- flags-json: run-pass.py:662 `"--output-format", "json"]` -> `"--output-format", "stream-json"]`; LaunchTest.test_launch_flags; failed `self.assertEqual(c["argv"][c["argv"].index("--output-format") + 1], "json")` [CAUGHT]
- flags-agent: run-pass.py:661 `f"code-factory:{agent}"` -> `f"code-factory:{agent}-x"`; LaunchTest.test_launch_flags; failed `self.assertEqual(c["argv"][c["argv"].index("--agent") + 1], "code-factory:spec-gate")` [CAUGHT]
- flags-drive-pass: run-pass.py:675 `env = dict(self.env, CODE_FACTORY_DRIVE_PASS="1",` -> `env = dict(self.env,`; LaunchTest.test_launch_flags; failed `self.assertEqual(c["drive_pass"], "1")` [CAUGHT]
- flags-preapproved: run-pass.py:130 `PRE_APPROVED = "Pre-approved. Do not` -> `PRE_APPROVED = "Approved. Do not`; LaunchTest.test_launch_flags; failed `self.assertIn("Pre-approved. Do not plan or ask; do the work and report.", c["prompt"])` [CAUGHT]
- flags-abs: run-pass.py:730 `ln["report"] = self.report_path(ln["id"], ln["agent"], ln.get("report"` -> `ln["report"] = os.path.relpath(self.report_path(ln["id"], ln["agent"],`; LaunchTest.test_launch_flags; failed `self.assertTrue(os.path.isabs(c["report"]))` [CAUGHT]
- flags-extra-end: run-pass.py:668 `return cmd + extra` -> `return cmd[:1] + extra + cmd[1:]`; LaunchTest.test_launch_flags; failed `self.assertEqual(c["argv"][-2:], ["--foo", "bar"])` [CAUGHT]
- flags-extra-only: run-pass.py:668 `return cmd + extra` -> `return cmd + ["--plugin-dir", PLUGIN_ROOT] + extra`; LaunchTest.test_launch_flags; failed `self.assertNotIn("--plugin-dir", c["argv"])` [CAUGHT]
- timeout-kill: run-pass.py:683 `out, err = p.communicate(timeout=timeout)` -> `out, err = p.communicate()`; LaunchTest.test_timeout_reruns; failed `self.assertEqual([c["attempt"] for c in self.calls("spec-gate")], [1], "the killed session logs nothing")` [CAUGHT]
- timeout-word: run-pass.py:690 `return {"error": "timeout"}` -> `return {"error": "timed out"}`; LaunchTest.test_timeout_reruns; failed `self.assertIn("error: timeout", self.err)` [CAUGHT]
- timeout-rerun-used: run-pass.py:783 `ln["on_result"](ln, v)` -> `if not ln.get("retry"): ln["on_result"](ln, v)`; LaunchTest.test_timeout_reruns; failed `self.assertRegex(self.err, rf"(?m) set {rid} {status}( |$)")` [CAUGHT]
- limit-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 0, "needs-manager": 10}.get(out["result"], 10)`; LaunchTest.test_usage_limit; failed `self.assertEqual(p.returncode, 1, self.out + self.err)` [CAUGHT]
- limit-reason: run-pass.py:1242 `reason="usage-limit")` -> `reason="usage limit")`; LaunchTest.test_usage_limit; failed `self.assertEqual(self.field("reason"), "usage-limit")` [CAUGHT]
- limit-epoch: run-pass.py:757 `self.limit_hit = reset_epoch(m[-1][7:].strip() if m else "")` -> `self.limit_hit = text`; LaunchTest.test_usage_limit; failed `self.assertRegex(self.field("limit"), r"^(\d+|unknown)$")` [CAUGHT]
- limit-launches: run-pass.py:711 `len(running) < self.max_parallel and self.limit_hit is None:` -> `len(running) < self.max_parallel:` (+1 more edit); LaunchTest.test_usage_limit; failed `self.assertEqual([c["id"] for c in self.calls()], ["ENG-2"])` [CAUGHT]
- limit-rollback: run-pass.py:1242 `out.update(result="error", reason="usage-limit")` -> `out.update(result="error", reason="usage-limit") for rid in list(self.`; LaunchTest.test_usage_limit; failed `self.assertEqual(self.get("ENG-1")["status"], "ready")` [CAUGHT]
- limit-planned: run-pass.py:717 `for ln in queue: self.add_handoff(ln["id"], "state", why="usage-limit"` -> ``; LaunchTest.test_usage_limit; failed `self.assertIn("h2 ENG-3 state - - - usage-limit", self.handoff())` [CAUGHT]
- dry-rc: run-pass.py:1353 `return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)` -> `return {"ok": 3, "needs-manager": 10}.get(out["result"], 1)`; LaunchTest.test_dry_run; failed `self.assertEqual(p.returncode, 0, self.err)` [CAUGHT]
- dry-plan: run-pass.py:1212 `return [f"plan: {stage} {a} {rid} ({m})"` -> `return [f"plan: {stage} {a} {rid} {m}"`; LaunchTest.test_dry_run; failed `self.assertIn("plan: spec spec-gate ENG-7 (sonnet)", self.out)` [CAUGHT]
- dry-launch: run-pass.py:1232 `for line in self.plan(rows): print(line) return out` -> `for line in self.plan(rows): print(line) self.dry_run = False`; LaunchTest.test_dry_run; failed `self.assertEqual(self.calls(), [])` [CAUGHT]
- dry-changed: run-pass.py:1345 `print(f"changed: {'yes' if p.changed else 'no'}")` -> `print(f"changed: {'no' if p.changed else 'yes'}")`; LaunchTest.test_dry_run; failed `self.assertEqual(self.field("changed"), "no")` [CAUGHT]
- dry-runlog: run-pass.py:1232 `for line in self.plan(rows): print(line) return out` -> `for line in self.plan(rows): print(line) self.dry_run = False self.mar`; LaunchTest.test_dry_run; failed `self.assertTrue(self.state_clean())` [CAUGHT]
- dry-commit: run-pass.py:1232 `for line in self.plan(rows): print(line) return out` -> `for line in self.plan(rows): print(line) self.dry_run = False self.mar`; LaunchTest.test_dry_run; failed `self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)` [CAUGHT]
- held-rc: run-pass.py:1252 `out.update(result="error", reason=f"lock held: {e}")` -> `out.update(result="needs-manager", reason=f"lock held: {e}")`; LockTest.test_lock_held; failed `self.assertEqual(p.returncode, 1)` [CAUGHT]
- held-reason: run-pass.py:1252 `reason=f"lock held: {e}"` -> `reason=f"lock busy: {e}"`; LockTest.test_lock_held; failed `self.assertIn("lock held", self.field("reason"))` [CAUGHT]
- held-calls: run-pass.py:1220 `self.step = "lock" self.take_lock()` -> `` (+1 more edit); LockTest.test_lock_held; failed `self.assertEqual(self.calls(), [])` [CAUGHT]
- held-drive-pass: run-pass.py:1161 `if self.env.get("CODE_FACTORY_DRIVE_PASS") == "1" or self.dry_run:` -> `if self.dry_run:`; LockTest.test_lock_held; failed `self.assertIn("pick: run (driver)", self.err)` [CAUGHT]
- renew: run-pass.py:1177 `while not self.renew_stop.wait(every):` -> `while not self.renew_stop.wait(every * 10):`; LockTest.test_lock_renewed_and_released; failed `self.assertIn("acceptance-session", self.calls()[0]["ran"])` [CAUGHT]
- release: run-pass.py:1187 `self.bash("lock.sh", "release", self.project, check=False)` -> ``; LockTest.test_lock_renewed_and_released; failed `self.assertEqual(self.s.run("scripts/lock.sh", "status", self.s.project).stdout.strip(), "")` [CAUGHT]
- push: run-pass.py:1145 `if self.cfg.get("pushState"):` -> `if False:`; LockTest.test_push; failed `self.assertEqual(remote.split()[:1], [self.s.git("rev-parse", "HEAD", cwd=self.s.factory)])` [CAUGHT]
- no-push: run-pass.py:561 `cfg["pushState"] = cfg.get("pushState", "false") == "true"` -> `cfg["pushState"] = cfg.get("pushState", "false") in ("true", "false")`; LockTest.test_no_push; failed `self.assertEqual(self.s.git("ls-remote", self.s.origin, "refs/heads/code-factory-state"), "")` [CAUGHT]
- failed-push-rc: run-pass.py:1146 `p = self.bash("push.sh", self.factory, "HEAD", check=False)` -> `p = self.bash("push.sh", self.factory, "HEAD", check=True)`; LockTest.test_failed_push; failed `self.assertEqual(p.returncode, 10, self.out + self.err)` [CAUGHT]
- failed-push-line: run-pass.py:1148 `issue: state push failed (exit` -> `issue: push failed (exit`; LockTest.test_failed_push; failed `self.assertIn("issue: state push failed", log)` [CAUGHT]
- failed-push-amend: run-pass.py:1155 `subprocess.run(g + ["commit", "-q", "--amend", "--no-edit", "--", self` -> ``; LockTest.test_failed_push; failed `self.assertTrue(self.state_clean())` [CAUGHT]
- models-row-empty: run-pass.py:235 `if value: if not (value.startswith` -> `if value == "{}": raise ValueError(value) if value: if not (value.star`; ConfigTest.test_models_forms [models: {}]; failed `self.assertEqual(p.returncode, 0, self.out + self.err)` [CAUGHT]
- models-row-name: run-pass.py:216 `if not MODEL_NAME.match(v): raise ValueError(v) return v` -> `raise ValueError(v)`; ConfigTest.test_models_forms [models: {implementer: haiku}]; failed `self.assertEqual(p.returncode, 0, self.out + self.err)` [CAUGHT]
- models-row-tier: run-pass.py:205 `if v.startswith("{"): if not v.endswith("}"):` -> `if v.startswith("{"): raise ValueError(v) if not v.endswith("}"):`; ConfigTest.test_models_forms [models: {review: {high: sonnet}}]; failed `self.assertEqual(p.returncode, 0, self.out + self.err)` [CAUGHT]
- models-row-block: run-pass.py:241 `for line in lines[idx + 1:]:` -> `raise ValueError("block") for line in lines[idx + 1:]:`; ConfigTest.test_models_forms [models:; failed `self.assertEqual(p.returncode, 0, self.out + self.err)` [CAUGHT]
- models-row-deep: run-pass.py:212 `if not sep or k not in TIERS or not MODEL_NAME.match(m) or k in tiers:` -> `if not sep or k not in TIERS or k in tiers:`; ConfigTest.test_models_forms [models: {review: {high: {x: y}}}]; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- models-row-indent: run-pass.py:246 `if not line.startswith(" ") or line[2] == " ":` -> `if not line.startswith(" "):`; ConfigTest.test_models_forms [models:; failed `self.assertEqual(p.returncode, 10)` [CAUGHT]
- cfgexc-rc: run-pass.py:1255 `out.update(result="error", reason=f"driver error at {self.step}: {text` -> `out.update(result="needs-manager", reason=f"driver error at {self.step`; ConfigTest.test_unexpected_config_exception; failed `self.assertEqual(rc, 1)` [CAUGHT]
- cfgexc-result: run-pass.py:1344 `print(f"result: {out['result']}")` -> `print(f"result: {out['result'].replace('needs-manager', 'nm').replace(`; ConfigTest.test_unexpected_config_exception; failed `self.assertIn("result: error", out)` [CAUGHT]
- cfgexc-changed: run-pass.py:1345 `print(f"changed: {'yes' if p.changed else 'no'}")` -> `print(f"changed: {'no' if p.changed else 'yes'}")`; ConfigTest.test_unexpected_config_exception; failed `self.assertIn("changed: no", out)` [CAUGHT]
- cfgexc-reason: run-pass.py:1255 `reason=f"driver error at {self.step}: {text}")` -> `reason=f"driver error: {text}")`; ConfigTest.test_unexpected_config_exception; failed `self.assertRegex(out, r"(?m)^reason: driver error at config: RuntimeError: boom$")` [CAUGHT]
- cfgexc-runlog: run-pass.py:1256 `if self.dirty: try: self.log(f"issue:` -> `if True: try: self.start_status = getattr(self, 'start_status', '') se`; ConfigTest.test_unexpected_config_exception; failed `self.assertEqual(self.run_logs(), [])` [CAUGHT]
- mt-1: run-pass.py:268 `model = "opus" if tier == "high" or rework_text is False else "sonnet"` -> `model = "opus" if tier in ("high", "low") or rework_text is False else`; ModelTableTest.test_table (args=('implementer', 'low'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-2: run-pass.py:268 `model = "opus" if tier == "high" or rework_text is False else "sonnet"` -> `model = "opus" if tier in ("high", "standard") or rework_text is False`; ModelTableTest.test_table (args=('implementer', 'standard'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-3: run-pass.py:268 `model = "opus" if tier == "high" or rework_text is False else "sonnet"` -> `model = "opus" if tier == "highX" or rework_text is False else "sonnet`; ModelTableTest.test_table (args=('implementer', 'high'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-4: run-pass.py:268 `model = "opus" if tier == "high" or rework_text is False else "sonnet"` -> `model = "opus" if tier == "high" or rework_text is True else "sonnet"`; ModelTableTest.test_table (args=('implementer', 'standard'), kwargs={'rework_text': False}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-5: run-pass.py:268 `model = "opus" if tier == "high" or rework_text is False else "sonnet"` -> `model = "opus" if tier == "high" or rework_text is not None else "sonn`; ModelTableTest.test_table (args=('implementer', 'standard'), kwargs={'rework_text': True}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-6: run-pass.py:267 `if agent in ("implementer", "docs"):` -> `if agent == "implementer":`; ModelTableTest.test_table (args=('docs', 'high'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-7: run-pass.py:270 `model = "sonnet" if tier == "low" or delta_text else "opus"` -> `model = "sonnet" if delta_text else "opus"`; ModelTableTest.test_table (args=('review', 'low'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-8: run-pass.py:270 `model = "sonnet" if tier == "low" or delta_text else "opus"` -> `model = "sonnet" if tier in ("low", "standard") or delta_text else "op`; ModelTableTest.test_table (args=('review', 'standard'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-9: run-pass.py:270 `model = "sonnet" if tier == "low" or delta_text else "opus"` -> `model = "sonnet" if tier == "low" else "opus"`; ModelTableTest.test_table (args=('review', 'high'), kwargs={'delta_text': True}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-10-11: run-pass.py:274 `model = frontmatter_model(agent)` -> `model = "opus"`; ModelTableTest.test_table (args=('spec-gate', 'high'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-11: run-pass.py:274 `model = frontmatter_model(agent)` -> `model = "opus"`; ModelTableTest.test_table (args=('spec-gate', 'high'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-12: run-pass.py:272 `model = "sonnet" if mechanical_only else "opus"` -> `model = "opus"`; ModelTableTest.test_table (args=('ticket', 'standard'), kwargs={'mechanical_only': True}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-13: run-pass.py:272 `model = "sonnet" if mechanical_only else "opus"` -> `model = "sonnet"`; ModelTableTest.test_table (args=('ticket', 'standard'), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-14: run-pass.py:276 `if isinstance(over, str): return over, True` -> ``; ModelTableTest.test_table (args=('implementer', 'high', {'implementer': 'haiku'}), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-15: run-pass.py:278 `if isinstance(over, dict) and tier in over: return over[tier], True` -> ``; ModelTableTest.test_table (args=('review', 'high', {'review': {'high': 'sonnet'}}), kwargs={}); failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- mt-16: run-pass.py:278 `if isinstance(over, dict) and tier in over: return over[tier], True` -> `if isinstance(over, dict) and over: return next(iter(over.values())), `; ModelTableTest.test_table (args=('review', 'standard', {'review': {'high': 'sonnet'}}), kwargs={; failed `self.assertEqual(cm(*args, **kwargs), expected)` [CAUGHT]
- models-reason: run-pass.py:566 `raise NeedsManager("config models")` -> `raise NeedsManager("config")`; ConfigTest.test_models_forms [models: {review: {high: {x: y}}}]; failed `self.assertEqual(self.field("reason"), "config models")` [CAUGHT]

## Doc claims (added or changed sentences)

- `scripts/run-pass.py` header: "(host and repo are needed only for a gh call; branchPrefix only to
  name a branch, and a missing one is an `error` handoff item for that row)". True by
  `Pass.gh_repo` (raises `config host/repo` only when called) and `Pass.prepare_impl`
  (`add_handoff(rid, "error", ..., "config branchPrefix")`, then `return False`).
- `choose_model` docstring: "Model for one launch (manage.md Risk and model choice). ..." True by
  `choose_model` (the rest is unchanged).
- `Pass.bounce` docstring: "Writes the Rework section from the gate's Required fixes, then sets
  rework." This is the review's verbatim text. `bounce` writes the section, then calls
  `set_row(status="rework")` after a clean lint.
- `# noqa: BLE001 - every uncaught exception ends here`: `Pass.run`'s `except Exception` is the last
  handler around the whole pass.
- `ReviewStageTest.rework_loop_row` docstring: "A needs_review row with room for several reworks and
  an implementer that commits; its tip." True by its body (`reworkCap`/`respecThreshold` 9,
  `built_row()`, an implementer reply with `commit: True`, `return tip`).
- Test module docstring: the review's verbatim text.
- CHANGELOG: "Nothing calls it yet." Nothing in `scripts/`, `commands/`, or `agents/` invokes
  `run-pass.py` on this branch (ENG-154 wires it). I reread the whole entry against the branch diff,
  and every other clause still holds.

## Invariant check

- Merging stays gated: unchanged; the only gh call is `gh pr view`.
- Rules agree across agents: launch prompts now pass only the delta tip, and review.md and
  acceptance-test.md keep their own delta rules (finding 7 fixed).
- No owner answer is lost: unchanged (the `answered` prescan exit, mutation `answered`).
- Plugin paths stay portable: unchanged.

## Unverified assumptions added

None.

## Out-of-scope findings

- `CHANGELOG.md` `## Unreleased`: the ENG-151 `verdict.py` entry also ends "Nothing calls it yet
  (M4)." That is the same milestone-id hygiene issue, but in ENG-151's entry, so I left it.
- The review's non-blocking notes remain unaddressed (not in the checklist): the usage-limit regex
  runs on successful sessions, `body.rstrip` drops trailing blank lines, and acquire's exit 2 is
  reported as `lock held`.
