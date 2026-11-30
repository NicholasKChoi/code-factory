import re, subprocess, sys
R = "/home/choin/git/code-factory/.claude/code-factory/worktrees/mutate-ENG-203"
S = R + "/scripts/ticket-lint.py"
orig = open(S).read()
breaks = {
 "no-filter-dotted": ('if name and ("/" in tok or ext in FILE_EXTENSIONS) and stem != ""', 'if name'),
 "no-placeholder": ('if re.search(r"[<>*$]", tok):', 'if False:'),
 "no-stem-check": ('and stem != ""', ''),
 "bare-vs-dir-off": ('("/" not in a and a == b.rsplit("/", 1)[-1]) or ("/" not in b and b == a.rsplit("/", 1)[-1])', 'False'),
 "one-direction": (' or ("/" not in b and b == a.rsplit("/", 1)[-1])', ''),
 "prefer-bare": ('key=lambda t: t.count("/"))', 'key=lambda t: -t.count("/"))'),
 "no-dotslash": ('tok = tok[2:] if tok.startswith("./") else tok', ''),
 "final-segment-only": ('if a == b or ("/" not in a and', 'if a.rsplit("/", 1)[-1] == b.rsplit("/", 1)[-1] or ("/" not in a and'),
 "no-bare-drop": ('return {f for f in found if "/" in f or not any(o != f and o.endswith("/" + f) for o in found)}', 'return found'),
 "msg-ids": ("{mine} and {sib} both", "{mine} and {mine} both"),
 "no-ext-bare": ('ext in FILE_EXTENSIONS', 'False'),
}
for k, (a, b) in breaks.items():
    assert a in orig, k
    open(S, "w").write(orig.replace(a, b, 1))
    p = subprocess.run([sys.executable, "-m", "unittest", "test_ticket_lint_siblings"], cwd=R + "/tests/acceptance", capture_output=True, text=True, timeout=300)
    lines = re.findall(r"test_ticket_lint_siblings.py\", line (\d+), in test_\w+|(?:FAIL|ERROR): (test_\w+)", p.stderr)
    print(k, p.returncode, [x for x in lines])
    sub = re.findall(r"(?:FAIL|ERROR): (.*)", p.stderr)
    print("   ", sub)
    print("   ", re.findall(r'test_ticket_lint_siblings.py", line (\d+)', p.stderr))
open(S, "w").write(orig)
