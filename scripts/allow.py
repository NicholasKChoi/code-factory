#!/usr/bin/env python3
"""Merges code-factory's permission allow rules into <repo>/.claude/settings.local.json (or, with
--user, ~/.claude/settings.json), so spawned agents' routine calls and headless drive passes never
stop for the owner's approval.
Usage: allow.py [--with-run] [--with-prs] [--with-merge] [--with-network] [--user] [--print] [repo-dir]
       allow.py --prune [--user] [--print] [repo-dir]
  The base group, always allowed, is the plugin's bookkeeping scripts in the BASE table below
  and Read/Write/Edit inside the factory state dir. `--print` lists it.
  Each script in a group gets a `Bash(python3 <scripts>/<name>.py ...)` rule always (`run` as
  run-command.py), whether or not that `.py` exists yet, and a `Bash(bash <scripts>/<name>.sh ...)`
  rule only while <scripts>/<name>.sh is a file. <scripts> is the directory this script was invoked
  from, with `..` normalized and symlinks kept.
  --with-run also allows run and serve start, which run any command string they are given:
  that is broad, so it is opt-in.
  --with-prs allows pr, which the tech-lead gate uses to open draft PRs and set their bodies, push,
  which pushes branches and passes any argument to `git push` (so it can force-push or delete), and
  rebase, which rebases and force-pushes the open PR branches of a stack, or one standalone or
  milestone PR branch that fell behind the base, and rebases.py, the manager's Rebases step that
  runs rebase.
  --with-merge allows merge, which readies and merges PRs for Auto-merge and merges the base
    into a checks-failed PR's branch (REPO.md autoMerge);
  without it a headless pass is denied and every green PR waits on the owner.
  --with-network adds the hosts in NETWORK_HOSTS (the model API, GitHub, the OAuth refresh host,
  the Datadog log intake hosts, claude.ai and the connector proxy) to sandbox.network.allowedDomains,
  so a drive loop started from a session whose Bash tool runs in the OS sandbox can reach them from
  its passes. Every sandboxed command gains them, so it is opt-in. It exits 1 and writes nothing
  when sandbox, sandbox.network, or sandbox.network.allowedDomains holds a value of the wrong type,
  with stderr `allow.py: <settings>: <key path> is <value, cut to 40 chars>, not a JSON
  object|array; nothing written`.
  --user writes the user-level settings, which apply in every repo, instead of the repo's own
  untracked settings.local.json. The state-dir rules still name this repo's state dir.
  --print (without --prune) prints every rule the run would grant, both forms, one per line, whether or not a settings
  file holds it, and writes nothing: no settings file, no directory, no `added` line. --with-network
  adds no rule and --user changes no output, so neither affects it.
  --prune adds nothing and removes every `Bash(bash <scripts>/<x>.sh ...)` rule from
  permissions.allow whose <x>.sh is not a file in <scripts> when the run starts (<x> has no `/`; the
  rule continues after `.sh` with a space or `)`). It keeps every other entry, in order and form: a
  rule whose .sh still exists, a python3 rule, a rule under another plugin path, a non-string entry,
  and every other key. An absent or empty settings file is neither created nor rewritten, and a run
  that removes no rule does not rewrite the file. It cannot be combined with --with-run, --with-prs,
  --with-merge, or --with-network (exit 2, stderr names the conflict, nothing written). A top level
  that is not an object, a `permissions` that is not an object, or a `permissions.allow` that is not
  an array exits 1 with no stdout, stderr `allow.py: <settings>: <key path> is <value, cut to 40
  chars>, not a JSON object|array; nothing written` (the key path `top level`, `permissions`, or
  `permissions.allow`), and writes nothing. With --print it prints the rules it would remove, one
  per line and nothing else, and writes no file or directory. Without it, it prints
  `<settings>: pruned N rule(s)` and one `  <rule>` line per removed rule.
Flags come before repo-dir, in any order; an unknown flag exits 2 with stderr
`allow.py: unknown flag <flag>`. Without --prune, existing settings are kept and rules already
present are not duplicated; with it, only the stale .sh rules above go and every other entry is kept.
Prints `<settings>: added N rule(s)` and the rules it added, then, with --with-network,
`<settings>: added N domain(s) to sandbox.network.allowedDomains` and the domains (a --prune run
prints its `pruned` lines instead). A settings file
that is not valid JSON, a repo-dir that is not a git repo, or a failing `locate` exits non-zero
before any write, with the failing command's message on stderr; a settings file that cannot be
written exits 1 with stderr `allow.py: <settings>: cannot write: <reason>`. Exit 0 on success.
"""
import json
import os
import re
import subprocess
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import plugin  # noqa: E402

TIMEOUT = 60
STALE_RULE = re.compile(r"Bash\(bash " + re.escape(SCRIPTS) + r"/([^/ ]+\.sh)(?=[ )])")
FLAGS = ("--with-run", "--with-prs", "--with-merge", "--with-network", "--user", "--print", "--prune")
ADDING = ("--with-run", "--with-prs", "--with-merge", "--with-network")
# (name, what follows the path in the rule): " *" takes any arguments, "" none.
BASE = (
    ("graph", " *"), ("locate", ""), ("ci-wait", " *"), ("checks-evidence", " *"),
    ("merge-message", " *"), ("stale-body", " *"), ("pr-comments", " *"), ("serve", " stop *"),
    ("serve", " status *"), ("lock", " *"), ("checkout", " *"), ("state-version", " *"),
    ("upgrade-plan", " *"), ("next", " *"), ("design-ahead", " *"), ("fold-knowledge", " *"),
    ("discovery", " *"), ("decided", " *"), ("simplify-proof", " *"), ("tree-record", " *"),
    ("mutation-items", " *"), ("batch-risk", " *"), ("question-bot", " start *"), ("pull-main", " *"),
    ("pass-context", " *"), ("code-repo", " *"), ("babysit-start", " *"), ("retro-gather", " *"),
    ("ticket-lint", " *"), ("ticket-deps", " *"), ("control", " *"), ("drive-cost", " *"),
    ("verdict", " *"), ("run-pass", " *"), ("driver-handoff", " *"), ("link", " *"), ("babysit", " *"),
    ("open-pr", " *"), ("batch", " *"), ("gate", " *"), ("backlog", " *"), ("reconcile", " *"),
    ("rework", " *"), ("model", " *"), ("gate-skip", " *"), ("runlog", " *"),
    ("planfile", " *"), ("trust", " *"),
)
WITH_RUN = (("run", " *"), ("serve", " start *"))
WITH_PRS = (("pr", " *"), ("push", " *"), ("rebase", " *"), ("rebases", " *"))
WITH_MERGE = (("merge", " *"),)
NETWORK_HOSTS = (
    "api.anthropic.com",
    "api.github.com",
    "github.com",
    "platform.claude.com",
    "http-intake.logs.us5.datadoghq.com",
    "browser-intake-us5-datadoghq.com",
    "claude.ai",
    "mcp-proxy.anthropic.com",
)


class Exit(Exception):
    def __init__(self, code, message=None):
        super().__init__(message)
        self.code = code
        self.message = message


def parse(argv):
    flags = set()
    while argv and argv[0].startswith("--"):
        if argv[0] not in FLAGS:
            raise Exit(2, f"allow.py: unknown flag {argv[0]}")
        flags.add(argv[0])
        argv = argv[1:]
    return flags, (argv[0] if argv and argv[0] else ".")


def output_of(cmd):
    done = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, timeout=TIMEOUT)
    if done.returncode != 0:
        raise Exit(done.returncode)
    return done.stdout.rstrip("\n")


def script_rules(entries):
    rules = []
    for name, tail in entries:
        rules.append(f"Bash(python3 {SCRIPTS}/{plugin.RENAMES.get(name, name)}.py{tail})")
        if os.path.isfile(os.path.join(SCRIPTS, name + ".sh")):
            rules.append(f"Bash(bash {SCRIPTS}/{name}.sh{tail})")
    return rules


def rule_set(flags, factory):
    rules = script_rules(BASE)
    rules += [f"{kind}(/{factory}/**)" for kind in ("Read", "Write", "Edit")]
    for flag, entries in (("--with-run", WITH_RUN), ("--with-prs", WITH_PRS), ("--with-merge", WITH_MERGE)):
        if flag in flags:
            rules += script_rules(entries)
    return rules


def read_settings(path, check_network):
    data = {}
    if os.path.exists(path) and os.path.getsize(path):
        with open(path) as f:
            try:
                data = json.load(f)
            except ValueError as e:
                raise Exit(1, f"allow.py: {path}: not valid JSON: {e}")
    if check_network:
        node, name = data, ""
        for key, kind in (("sandbox", dict), ("network", dict), ("allowedDomains", list)):
            name += ("." if name else "") + key
            if key not in node:
                break
            node = node[key]
            if not isinstance(node, kind):
                raise Exit(1, f"allow.py: {path}: {name} is {json.dumps(node)[:40]}, not a JSON "
                              f"{'object' if kind is dict else 'array'}; nothing written")
    return data


def write_settings(path, data):
    tmp = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(tmp, "w") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    except OSError as e:
        raise Exit(1, f"allow.py: {path}: cannot write: {e.strerror}")


def merge(path, rules, domains):
    data = read_settings(path, bool(domains))
    allow = data.setdefault("permissions", {}).setdefault("allow", [])
    added = [r for r in rules if r not in allow]
    allow.extend(added)
    allowed_domains = []
    if domains:
        allowed_domains = (data.setdefault("sandbox", {}).setdefault("network", {})
                           .setdefault("allowedDomains", []))
    new_domains = [d for d in domains if d not in allowed_domains]
    allowed_domains.extend(new_domains)
    write_settings(path, data)
    print(f"{path}: added {len(added)} rule(s)")
    for r in added:
        print("  " + r)
    if domains:
        print(f"{path}: added {len(new_domains)} domain(s) to sandbox.network.allowedDomains")
        for d in new_domains:
            print("  " + d)


def stale_sh_rule(rule):
    m = STALE_RULE.match(rule)
    return bool(m) and not os.path.isfile(os.path.join(SCRIPTS, m.group(1)))


def require(path, name, value, kind):
    if not isinstance(value, kind):
        raise Exit(1, f"allow.py: {path}: {name} is {json.dumps(value)[:40]}, not a JSON "
                      f"{'array' if kind is list else 'object'}; nothing written")
    return value


def prune(path, print_only):
    data = require(path, "top level", read_settings(path, False), dict)
    perms = require(path, "permissions", data.get("permissions", {}), dict)
    allow = require(path, "permissions.allow", perms.get("allow", []), list)
    removed = [r for r in allow if isinstance(r, str) and stale_sh_rule(r)]
    if print_only:
        for r in removed:
            print(r)
        return
    if removed:
        perms["allow"] = [r for r in allow if not (isinstance(r, str) and stale_sh_rule(r))]
        write_settings(path, data)
    print(f"{path}: pruned {len(removed)} rule(s)")
    for r in removed:
        print("  " + r)


def settings_path(flags, root):
    if "--user" in flags:
        return os.path.join(os.environ["HOME"], ".claude", "settings.json")
    return os.path.join(root, ".claude", "settings.local.json")


def main(argv):
    flags, repo = parse(argv)
    if "--prune" in flags:
        for flag in ADDING:
            if flag in flags:
                raise Exit(2, f"allow.py: --prune cannot be combined with {flag}")
    try:
        os.chdir(repo)
    except OSError as e:
        raise Exit(1, f"allow.py: cd {repo}: {e.strerror}")
    root = os.path.dirname(output_of(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"]))
    if "--prune" in flags:
        prune(settings_path(flags, root), "--print" in flags)
        return
    factory = output_of(plugin.script_cmd("locate"))
    rules = rule_set(flags, factory)
    if "--print" in flags:
        print("\n".join(rules))
        return
    domains = NETWORK_HOSTS if "--with-network" in flags else ()
    merge(settings_path(flags, root), rules, domains)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exit as e:
        if e.message:
            print(e.message, file=sys.stderr)
        sys.exit(e.code)
