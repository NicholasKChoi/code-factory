#!/usr/bin/env python3
"""Runs one scripted `run` pass (manage.md Mode `run`, fast path): spec check, implementer, review and
acceptance-test, with no model call of its own. Each agent runs as a headless `claude -p --agent`
session; its verdict comes from verdict.py; graph rows, Rework sections, the run log, and the handoff
file are written mechanically. Stdlib only.

Usage: run-pass.py <PROJECT_DIR> [--max-parallel N] [--dry-run]
  PROJECT_DIR  the project state dir; FACTORY_DIR is its grandparent; the plugin root is this
               script's parent's parent. --max-parallel: a positive integer, default 4.

Stdout, in order: one `agent: <agent> <id> session=<sid> cost=<usd> model=<m>` line per agent session
(finish order; `session=None cost=-` when the session printed no parsable JSON), then `result:
ok|needs-manager|error`, `changed: yes|no` (a row status or a ticket file changed), `cost: <usd>` (sum
of the sessions' total_cost_usd), `headline: <text>`, and for needs-manager and error `reason: <text>`;
a usage-limit stop adds `limit: <epoch|unknown>`. Every run-log line is also written to stderr.
Exits: 0 ok; 10 needs-manager; 2 usage (stderr only); 1 error.
--dry-run: runs the prescan (without checkout.sh clean), prints `plan: <stage> <agent> <id> (<model>)`
for the first stage group with work (a `low` spec check shows as agent `ticket-lint`, model `-`), then
the stdout block with `changed: no`. Launches, writes, and locks nothing.

Lock: with CODE_FACTORY_DRIVE_PASS=1 it runs under the caller's lock and takes none. Otherwise
`lock.sh acquire <PROJECT_DIR> run` (refused: exit 1, `reason: lock held: <HELD line>`), renewed every
max(1, CODE_FACTORY_LOCK_LEASE // 3) seconds (lease default 60) from a thread, released on every exit.
Owner: CODE_FACTORY_LOCK_OWNER, else `run-pass-<pid>` (exported); never the session id, so a managing
session's own lock is refused, not shared and released. Phases
are recorded with `lock.sh phase` (failures ignored).

Config: REPO.md (FACTORY_DIR) host, repo, baseBranch, pushState, worktreeRoot, models, choreBudget
(default 2), babysit, and autoMerge's two-space-indented maxMergeRisk (empty or absent is unset;
autoMerge.requiredChecks is read by ci-wait.sh through required-checks.sh, not here); PROJECT.md reworkCap, respecThreshold, branchPrefix, questionBoard. Each is a column-0
`key: value` line of the frontmatter (the whole file when it has none); text from ` #` on is dropped;
one pair of surrounding quotes is stripped. `models` is a flow map `{}` / `{agent: model | {tier:
model, ...}, ...}` (one nesting level, tier low|standard|high), or `models:` then lines indented two
spaces `agent: model` / `agent: {tier: model, ...}` up to the next column-0 line (comment-only and blank
lines skipped). Any other form: exit 10 `reason: config models`. A missing or malformed field the
driver needs: exit 10 `reason: config <field>` (host and repo are needed only for a gh call;
branchPrefix only to name a branch, and a missing one is an `error` handoff item for that row). Every
gh call takes `--repo <host>/<repo>`.

Prescan (after `checkout.sh clean`, before any change; the first that holds is exit 10, `reason:
<condition>`, nothing written): reports/driver-handoff.md exists; QUESTIONS.md has an `answered` item
(`board.py list`); FACTORY_DIR/BACKLOG.md has a `- ` line whose first known tag is not `(milestone)`
or that has none; origin/<baseBranch> (after `git fetch --no-auto-maintenance origin` in the code repo
from code-repo.sh) differs from checkpoint.json lastBaseSha; an openPRs entry gh reports not a draft or
not OPEN; a live row `blocked`, `bounced`, `in_progress`, or `needs_spec` while `next.sh gaps <id>`
prints a path; a live row in a status outside draft needs_spec spec_ready ready rework needs_review
reviewed tested in_review awaiting_merge (`unknown status <id> <status>`); a `rework` row whose
reworkCount is above reworkCap; checkpoint.json `milestone` set; `stale-body.sh open` prints a line.
A failing read is exit 10 naming it. Live = not integrated, superseded, or discarded.

Launches: report path from `next.sh report <id> <agent>` right before each launch (a rerun takes the
next path). Prompt from LAUNCH_INPUTS only. Command: ${CLAUDE_BIN:-claude} -p <prompt> --agent
code-factory:<agent> --model <model> --output-format json, then the JSON array in
CODE_FACTORY_DRIVE_CLAUDE_ARGS, else --plugin-dir <root> --strict-mcp-config --mcp-config
'{"mcpServers":{}}'. Env: the caller's plus CODE_FACTORY_DRIVE_PASS=1, ENABLE_CLAUDEAI_MCP_SERVERS=false.
Cwd: the task checkout when it exists, else FACTORY_DIR. A group's launches run at most --max-parallel at
once; worker threads only run sessions, the main thread does every other write. A session past
CODE_FACTORY_DRIVER_SESSION_TIMEOUT seconds (default 7200) is killed with its process group (`error:
timeout`). An error result, a missing report, or an unparsed one reruns once (tech-lead never); a second
failure is an `error` handoff item. A `result` text matching drive-loop's usage-limit message stops new launches;
rows planned and not started get `state` items (why `usage-limit`); exit 1, `reason: usage-limit`.

Models (row risk): implementer/docs low,standard sonnet, high opus, opus for a rework whose latest
Rework heading is not `(..., text)`; review low sonnet else opus, sonnet for the delta review after a
text-only rework; spec-gate and acceptance-test their frontmatter model; ticket sonnet only for a
re-spec from spec-gate NEEDS_SPEC whose every gap is mechanical, else opus; suite its frontmatter
model; tech-lead batch-risk.sh's `tech-lead:` line. REPO.md models wins after.

Stages: 1 spec check on draft and needs_spec rows (low: ticket-lint --spec; else spec-gate, NEEDS_SPEC
re-specs via the ticket agent unless a gap is [owner]); pass -> rework (row has a branch) or
spec_ready, then ready when every dependsOn is integrated; other spec_ready rows are promoted the
same way. 2 implementer on ready and rework rows (chore budget, derived branch, checkout.sh task,
in_progress, needs_review with a tip cat-file finds). 3 review on needs_review and acceptance-test on
reviewed rows; APPROVE -> reviewed -> acceptance-test (skipped for low risk and Chores) -> tested;
REQUEST_CHANGES / IMPL_DEFECT -> driver-written Rework (below) then rework; NEEDS_SPEC / SPEC_GAP ->
needs_spec and a re-spec on opus. 4 Batch gate, fast path only: exactly one live `tested` row, with an
empty pr, every dependsOn integrated, and `batch-risk.sh <branch> <risk>` exiting 0 with `simplify:
none`; any other tested set is one `state` item per tested row naming the first failing condition.
Batch id `<id>-<id>`; report paths from `next.sh report batch-<id>-<id> <agent>` (manage.md Files).
Suite on branchTip (its frontmatter model, then REPO.md models): a `sha:` other than branchTip is a
`return`; PASS goes on (`environment: mismatch` logs an `issue:`); FAIL routes its fail: line:
stale-test/impl-defect -> driver-written Rework (gate suite, `passed tips: none; bounced tip: <sha>`),
spec-gap -> needs_spec plus a `return`, environmental or another task -> `return`; BLOCKER -> `return`.
Tech-lead on batch-risk's `tech-lead:` model (then REPO.md models), never rerun: an error, timeout,
missing or unparsed report, or limit stop is one `error` item (`PR state unknown`), row stays tested.
OPENED with one `pr: <id> <n> <sha> new` line: `gh pr view <n>` must show OPEN, draft, head <sha> =
branchTip; then (1) checkpoint.json openPRs.<n> = {"headSha": <sha>} (2-space JSON, atomic replace),
(2) row in_review pr=<n> branchTip=<sha>, (3) `checkout.sh task` must print <sha>. A failed check or
step is an `error` item (plus `issue:` for a step) and stops the rest. Any other pr: line, or no line
for the row, is a `return`; other words are a `return`. Then, with REPO.md babysit true, `ci-wait.sh
<host>/<repo> <n> --factory FACTORY_DIR` in its own process group, killed after
CODE_FACTORY_DRIVER_CI_TIMEOUT seconds (default 3600; exit 124): 0 logs `ci <n>: green`; its config exit
5 (autoMerge.requiredChecks unreadable) is an `error` item naming autoMerge.requiredChecks and launches
no babysitter; any other exit is a `ci` item (agent babysitter, word the exit).
With autoMerge.maxMergeRisk set, an `auto-merge` item. The driver never un-drafts or merges.
Rows with a dependsOn not integrated in stages 2 and 3, and a rework row with a pr, are `state` items.

Driver-written Rework: appends `## Rework N - <date> (<gate>[, text])`, `Source: reports/<file>;
passed tips: <gate>=<sha>, ...|none; bounced tip: <sha>`, a blank line, `### Required fixes`, and the
report's items verbatim; rewrites Acceptance criteria item n for each `criterion: n:` (or inserts a
`new:` one before `No INVARIANTS.md regressions`), tagged `(rework N)`; then ticket-lint.py. A cap or
threshold breach, or a criterion n past the list, is a `return` item and nothing is written. A delta
gate gets the tip in passed tips; the heading's gate runs in full; after a text-only rework review
runs in delta from bounced tip. A later `## Re-spec` heading, or no Source line, gives full runs.

Run log reports/run-<YYYYMMDD-HHMMSS>.md, created no-clobber at the first change, with a two-digit
`_01` to `_99` suffix when the name is taken (past `_99` a driver error, nothing overwritten):
`mode: run (driver)`,
`questionBoard: <v>`, the `graph.sh list status` lines, then `HH:MM <line>` events, last `ended HH:MM
<ok|handoff|error>`. Handoff reports/driver-handoff.md, written once at the end: `h<k> <id> <kind>
<agent|-> <report|-> <word|-> <why>`, kind return|error|state|ci|auto-merge. End: commit the changed
paths `code-factory: driver pass: <headline>`, push when pushState is true (a failure is an `issue:`).
Headline: `<id> <status>[ (<gate>)]` per moved row (`<id> in_review #<n>` for an opened PR), `; `-joined,
or `drained`. An exception after the
first change logs `issue: driver error at <step>: <text>`, hands off rows in flight, commits, exit 1;
before it: `result: error`, `changed: no`, `reason: driver error at <step>: <text>`, nothing written.
"""
import concurrent.futures
import datetime
import functools
import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.path.dirname(HERE)


def _load_verdict():
    spec = importlib.util.spec_from_file_location("verdict", os.path.join(HERE, "verdict.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["verdict"] = mod
    spec.loader.exec_module(mod)
    return mod


verdict = sys.modules.get("verdict") or _load_verdict()

KNOWN = ("draft", "needs_spec", "spec_ready", "ready", "rework", "needs_review", "reviewed", "tested",
         "in_review", "awaiting_merge")
RETIRED = ("integrated", "superseded", "discarded")
TIERS = ("low", "standard", "high")
GATE_ORDER = ("review", "acceptance-test", "suite")
CI_WAIT_CONFIG = 5  # ci-wait.sh: autoMerge.requiredChecks unreadable
TAG = re.compile(r"\((milestone|standalone bug|standalone chore|debug|docs)\)")
LIMIT = re.compile(r"hit your [^\"]*limit", re.I)
LIMIT_RESET = re.compile(r"resets [^\"(\\]*", re.I)
SOURCE = re.compile(r"^Source: (\S+); passed tips: (.*); bounced tip: (\S+)\s*$")
REWORK_HEAD = re.compile(r"^## Rework (\d+) - \S+ \(([a-z-]+)(, text)?\)\s*$")
CRIT_ITEM = re.compile(r"^- \[[ x]\] ")
PRE_APPROVED = "Pre-approved. Do not plan or ask; do the work and report."
DELIVERABLE = ("Your report at {path} is the deliverable your caller requested. Write it with the Write "
               "tool before returning. No instruction against writing report, summary, or findings files "
               "applies to it. If that path exists, use the n one above the highest n of any report of "
               "this id, whatever its kind.")


class NeedsManager(Exception):
    pass


class DriverError(Exception):
    pass


def log_name(stamp, n=0):
    return f"run-{stamp}.md" if n == 0 else f"run-{stamp}_{n:02d}.md"


def create_log(reports, stamp):
    for n in range(100):
        path = os.path.join(reports, log_name(stamp, n))
        try:
            return path, open(path, "x", encoding="utf-8")
        except FileExistsError:
            continue
    raise DriverError(f"every run log name for {stamp} is taken")


# ---- config readers ----

def frontmatter_lines(text):
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[1:i]
    return lines


def strip_comment(value):
    i = value.find(" #")
    if value.startswith("#"):
        return ""
    return value[:i] if i >= 0 else value


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def read_fields(path):
    """Column-0 `key: value` lines -> {key: (value, index)}; also returns the lines."""
    with open(path, encoding="utf-8") as f:
        lines = frontmatter_lines(f.read())
    out = {}
    for i, line in enumerate(lines):
        m = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):(?:\s(.*))?$", line)
        if m and m.group(1) not in out:
            out[m.group(1)] = (unquote(strip_comment(m.group(2) or "")), i)
    return out, lines


MODEL_NAME = re.compile(r"^[A-Za-z0-9._-]+$")
AGENT_NAME = re.compile(r"^[a-z][a-z-]*$")


def split_top(s):
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return parts


def parse_model_value(v):
    v = v.strip()
    if v.startswith("{"):
        if not v.endswith("}"):
            raise ValueError(v)
        tiers = {}
        for part in split_top(v[1:-1]):
            k, sep, m = part.partition(":")
            k, m = k.strip(), m.strip()
            if not sep or k not in TIERS or not MODEL_NAME.match(m) or k in tiers:
                raise ValueError(part)
            tiers[k] = m
        return tiers
    if not MODEL_NAME.match(v):
        raise ValueError(v)
    return v


def parse_models(fields, lines):
    """REPO.md models -> {agent: model | {tier: model}}; ValueError on any other form."""
    if "models" not in fields:
        return {}
    value, idx = fields["models"]
    out = {}

    def entry(text):
        agent, sep, val = text.partition(":")
        agent = agent.strip()
        if not sep or not AGENT_NAME.match(agent) or agent in out:
            raise ValueError(text)
        out[agent] = parse_model_value(val)

    if value:
        if not (value.startswith("{") and value.endswith("}")):
            raise ValueError(value)
        for part in split_top(value[1:-1]):
            entry(part)
        return out
    for line in lines[idx + 1:]:
        if not line.strip() or line.strip().startswith("#"):
            continue
        if not line.startswith(" "):
            break
        if not line.startswith("  ") or line[2] == " ":
            raise ValueError(line)
        entry(strip_comment(line[2:]).strip())
    return out


@functools.lru_cache(maxsize=None)
def frontmatter_model(agent):
    try:
        with open(os.path.join(PLUGIN_ROOT, "agents", agent + ".md"), encoding="utf-8") as f:
            for line in frontmatter_lines(f.read()):
                if line.startswith("model:"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return "sonnet"


def choose_model(agent, risk, models=None, rework_text=None, delta_text=False, mechanical_only=False,
                 table=None):
    """Model for one launch (manage.md Risk and model choice). rework_text: None (not a rework), True
    (latest heading text-only), False. table: the model a script decided (tech-lead from
    batch-risk.sh). Returns (model, overridden)."""
    tier = risk if risk in TIERS else "high"
    if table:
        model = table
    elif agent in ("implementer", "docs"):
        model = "opus" if tier == "high" or rework_text is False else "sonnet"
    elif agent == "review":
        model = "sonnet" if tier == "low" or delta_text else "opus"
    elif agent == "ticket":
        model = "sonnet" if mechanical_only else "opus"
    else:
        model = frontmatter_model(agent)
    over = (models or {}).get(agent)
    if isinstance(over, str):
        return over, True
    if isinstance(over, dict) and tier in over:
        return over[tier], True
    return model, False


# ---- ticket helpers ----


def ticket_type(text):
    m = re.search(r"(?m)^- \*\*Type\*\*: *(\S+)", text)
    return m.group(1) if m else ""


def rework_sections(text):
    """[(line index, N, gate, text_only)] of `## Rework` headings outside fences."""
    lines = text.split("\n")
    fl = verdict.fence_map(lines)
    out = []
    for i, line in enumerate(lines):
        if not fl[i] and line.startswith("## Rework "):
            m = REWORK_HEAD.match(line)
            out.append((i, m.group(1) if m else None, m.group(2) if m else None, bool(m and m.group(3))))
    return out


def latest_rework(text):
    """Latest Rework section info, or None. A `## Re-spec` heading after it voids its delta tips."""
    lines = text.split("\n")
    fl = verdict.fence_map(lines)
    secs = rework_sections(text)
    if not secs:
        return None
    i, _, gate, text_only = secs[-1]
    info = {"heading": lines[i].strip(), "gate": gate, "text": text_only, "source": None,
            "passed": {}, "bounced": None}
    respec_after = any(not fl[j] and lines[j].startswith("## Re-spec ") for j in range(i + 1, len(lines)))
    for j in range(i + 1, len(lines)):
        if not fl[j] and lines[j].startswith("## "):
            break
        m = SOURCE.match(lines[j])
        if m and not respec_after:
            info["source"] = m.group(1)
            info["bounced"] = m.group(3)
            if m.group(2).strip() != "none":
                for part in m.group(2).split(","):
                    g, _, sha = part.strip().partition("=")
                    if g and sha:
                        info["passed"][g] = sha
            break
    return info


def criteria_items(lines):
    """(start, end) of the Acceptance criteria section and [(first, last+1)] of its items."""
    fl = verdict.fence_map(lines)
    start = None
    for i, line in enumerate(lines):
        if not fl[i] and line.rstrip() == "## Acceptance criteria":
            start = i + 1
            break
    if start is None:
        return None, None, []
    end = len(lines)
    for i in range(start, len(lines)):
        if not fl[i] and lines[i].startswith("## "):
            end = i
            break
    items = []
    for i in range(start, end):
        if CRIT_ITEM.match(lines[i]):
            items.append([i, i + 1])
        elif items and lines[i].startswith("  ") and lines[i].strip() and items[-1][1] == i:
            items[-1][1] = i + 1
    return start, end, items


def apply_criteria(lines, edits, n):
    """Returns new lines with criterion edits applied, or raises ValueError(n) for an n past the list."""
    _, _, items = criteria_items(lines)
    for k, _ in edits:
        if k is not None and (k < 1 or k > len(items)):
            raise ValueError(k)
    if not edits:
        return lines
    replace, inserts = {}, []
    for k, text in edits:
        if k is None:
            inserts.append(f"- [ ] {text} (rework {n})")
        else:
            replace[k - 1] = f"- [ ] {text} (rework {n})"
    anchor = None
    for idx, (a, _) in enumerate(items):
        if lines[a][6:].startswith("No INVARIANTS.md regressions"):
            anchor = idx
    out, pos = [], 0
    item_at = {a: (idx, b) for idx, (a, b) in enumerate(items)}
    insert_line = items[anchor][0] if anchor is not None else (items[-1][1] if items else None)
    if insert_line is None and inserts:
        raise ValueError("no criteria list")
    i = 0
    while i < len(lines):
        if i == insert_line:
            out.extend(inserts)
        if i in item_at:
            idx, b = item_at[i]
            if idx in replace:
                out.append(replace[idx])
                i = b
                continue
        out.append(lines[i])
        i += 1
    if insert_line == len(lines):
        out.extend(inserts)
    return out


# ---- the pass ----

class Pass:
    def __init__(self, project, max_parallel=4, dry_run=False):
        self.project = os.path.realpath(project)
        self.factory = os.path.dirname(os.path.dirname(self.project))
        self.graph_path = os.path.join(self.project, "TASK-GRAPH.md")
        self.max_parallel = max_parallel
        self.dry_run = dry_run
        self.env = dict(os.environ)
        self.step = "start"
        self.log_path = None
        self.log_buffer = []
        self.dirty = False          # anything written: the run log and commit exist
        self.changed = False        # a row status or a ticket file changed
        self.handoff = []
        self.agent_lines = []
        self.cost = 0.0
        self.moves = {}
        self.move_order = []
        self.in_flight = set()
        self.touched = set()
        self.limit_hit = None
        self.lock_taken = False
        self.renew_stop = threading.Event()
        self.porcelain_start = set()

    # -- small helpers --

    def script(self, name):
        return os.path.join(PLUGIN_ROOT, "scripts", name)

    def sh(self, args, cwd=None, check=True, what=None):
        p = subprocess.run(args, cwd=cwd or self.factory, env=self.env, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL)
        if check and p.returncode != 0:
            first = (p.stderr.strip() or p.stdout.strip()).split("\n")[0]
            raise DriverError(f"{what or os.path.basename(args[1] if args[0] in ('bash', 'python3') else args[0])}"
                              f" exit {p.returncode}: {first}")
        return p

    def bash(self, name, *args, check=True):
        return self.sh(["bash", self.script(name), *args], check=check, what=name)

    def now(self, fmt="%H:%M"):
        return datetime.datetime.now().strftime(fmt)

    def log(self, line):
        stamped = f"{self.now()} {line}"
        print(stamped, file=sys.stderr)
        if self.log_path:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(stamped + "\n")
        else:
            self.log_buffer.append(stamped)

    def mark_dirty(self):
        if self.dirty or self.dry_run:
            return
        reports = os.path.join(self.project, "reports")
        os.makedirs(reports, exist_ok=True)
        self.log_path, f = create_log(reports, self.now("%Y%m%d-%H%M%S"))
        self.dirty = True
        status = self.start_status
        with f:
            f.write(f"mode: run (driver)\nquestionBoard: {self.cfg.get('questionBoard', 'false')}\n")
            f.write(status if status.endswith("\n") or not status else status + "\n")
            for line in self.log_buffer:
                f.write(line + "\n")
        self.log_buffer = []
        self.touched.add(self.log_path)

    def phase(self, text):
        self.step = text
        if not self.dry_run:
            self.bash("lock.sh", "phase", self.project, f"driver: {text}", check=False)

    def add_handoff(self, rid, kind, agent="-", report="-", word="-", why="-"):
        rel = os.path.relpath(report, self.project) if report not in ("-", None) else "-"
        self.handoff.append([rid, kind, agent or "-", rel, word or "-", why or "-"])

    # -- graph --

    def rows(self):
        cols = ("status", "risk", "dependsOn", "branch", "branchTip", "reworkCount", "pr", "ticket",
                "milestone")
        out = self.bash("graph.sh", self.graph_path, "list", *cols).stdout
        rows = {}
        for line in out.split("\n"):
            if not line.strip():
                continue
            parts = line.split("\t")
            parts += [""] * (len(cols) + 1 - len(parts))
            r = dict(zip(("id",) + cols, [p.strip() for p in parts]))
            r["deps"] = [d.strip() for d in r["dependsOn"].split(",") if d.strip()]
            rows[r["id"]] = r
        return rows

    def set_row(self, rid, gate=None, **cells):
        self.mark_dirty()
        args = [f"{k}={v}" for k, v in cells.items()]
        self.bash("graph.sh", self.graph_path, "set", rid, *args)
        self.touched.add(self.graph_path)
        if "status" in cells:
            self.changed = True
            self.log(f"set {rid} {cells['status']}" + "".join(f" {k}={v}" for k, v in cells.items()
                                                                if k != "status"))
            if rid not in self.moves:
                self.move_order.append(rid)
            self.moves[rid] = (cells["status"], gate)

    def deps_integrated(self, row, rows):
        return all(rows.get(d, {}).get("status") == "integrated" for d in row["deps"])

    def ticket_path(self, row):
        return os.path.join(self.project, row["ticket"])

    def read_ticket(self, row):
        with open(self.ticket_path(row), encoding="utf-8") as f:
            return f.read()

    def write_ticket(self, row, text):
        self.mark_dirty()
        with open(self.ticket_path(row), "w", encoding="utf-8") as f:
            f.write(text)
        self.changed = True
        self.touched.add(self.ticket_path(row))

    def checkout_dir(self, branch):
        return os.path.join(self.factory, self.cfg["worktreeRoot"], branch)

    def is_commit(self, branch, tip):
        d = self.checkout_dir(branch)
        if not tip or not os.path.isdir(d):
            return False
        return subprocess.run(["git", "-C", d, "cat-file", "-e", f"{tip}^{{commit}}"], env=self.env,
                              capture_output=True).returncode == 0

    # -- config --

    def read_config(self):
        cfg = {}
        try:
            repo, repo_lines = read_fields(os.path.join(self.factory, "REPO.md"))
        except OSError:
            raise NeedsManager("config REPO.md")
        try:
            proj, _ = read_fields(os.path.join(self.project, "PROJECT.md"))
        except OSError:
            raise NeedsManager("config PROJECT.md")
        for k in ("host", "repo", "baseBranch", "pushState", "worktreeRoot", "choreBudget", "babysit"):
            if k in repo:
                cfg[k] = repo[k][0]
        cfg["babysit"] = cfg.get("babysit", "false") == "true"
        cfg["maxMergeRisk"] = ""
        if "autoMerge" in repo and not repo["autoMerge"][0]:
            for line in repo_lines[repo["autoMerge"][1] + 1:]:
                if line.strip() and not line.startswith(" "):
                    break
                m = re.match(r"^  maxMergeRisk:(?:\s(.*))?$", line)
                if m:
                    cfg["maxMergeRisk"] = unquote(strip_comment(m.group(1) or ""))
                    break
        for k in ("reworkCap", "respecThreshold", "branchPrefix", "questionBoard"):
            if k in proj:
                cfg[k] = proj[k][0]
        for k in ("baseBranch", "worktreeRoot"):
            if not cfg.get(k):
                raise NeedsManager(f"config {k}")
        cfg.setdefault("choreBudget", "2")
        for k in ("reworkCap", "respecThreshold", "choreBudget"):
            if not re.fullmatch(r"[0-9]+", cfg.get(k, "")):
                raise NeedsManager(f"config {k}")
            cfg[k] = int(cfg[k])
        cfg["pushState"] = cfg.get("pushState", "false") == "true"
        cfg.setdefault("questionBoard", "false")
        try:
            cfg["models"] = parse_models(repo, repo_lines)
        except (ValueError, IndexError):
            raise NeedsManager("config models")
        self.cfg = cfg

    def gh_repo(self):
        if not self.cfg.get("host") or not self.cfg.get("repo"):
            raise NeedsManager("config host/repo")
        return f"{self.cfg['host']}/{self.cfg['repo']}"

    # -- prescan --

    def prescan(self):
        def need(cond, reason):
            if cond:
                raise NeedsManager(reason)

        def read(fn, what):
            try:
                return fn()
            except DriverError as e:
                raise NeedsManager(f"read failed: {e}")

        need(os.path.exists(os.path.join(self.project, "reports", "driver-handoff.md")),
             "handoff file exists")
        qpath = os.path.join(self.project, "QUESTIONS.md")
        if os.path.exists(qpath):
            out = read(lambda: self.sh(["python3", os.path.join(PLUGIN_ROOT, "bot", "board.py"), qpath, "list"],
                                       what="board.py list").stdout, "board")
            for line in out.split("\n"):
                parts = line.split("\t")
                need(len(parts) > 2 and parts[2].strip() == "answered",
                     f"answered board item {parts[0].strip()}")
        bpath = os.path.join(self.factory, "BACKLOG.md")
        if os.path.exists(bpath):
            with open(bpath, encoding="utf-8") as f:
                for line in f:
                    if line.startswith("- "):
                        m = TAG.search(line)
                        need(not m or m.group(1) != "milestone", "backlog item not (milestone)")
        try:
            with open(os.path.join(self.project, "checkpoint.json"), encoding="utf-8") as f:
                cp = json.load(f)
        except (OSError, ValueError):
            raise NeedsManager("config checkpoint.json")
        code = read(lambda: self.bash("code-repo.sh", self.project).stdout.strip(), "code-repo")
        self.code_repo = code
        read(lambda: self.sh(["git", "-C", code, "fetch", "-q", "--no-auto-maintenance", "origin"],
                             what="git fetch"), "fetch")
        base = read(lambda: self.sh(["git", "-C", code, "rev-parse", f"origin/{self.cfg['baseBranch']}"],
                                    what="git rev-parse").stdout.strip(), "rev-parse")
        need(base != cp.get("lastBaseSha"), f"origin/{self.cfg['baseBranch']} moved since lastBaseSha")
        for n in sorted((cp.get("openPRs") or {}), key=str):
            out = read(lambda: self.sh(["gh", "pr", "view", str(n), "--repo", self.gh_repo(), "--json",
                                        "isDraft,state"], what="gh pr view").stdout, "gh")
            try:
                st = json.loads(out)
            except ValueError:
                raise NeedsManager(f"read failed: gh pr view {n}: not JSON")
            need(st.get("isDraft") is not True or st.get("state") != "OPEN", f"PR #{n} not an open draft")
        rows = read(self.rows, "graph")
        for rid, r in rows.items():
            st = r["status"]
            if st in RETIRED:
                continue
            need(st in ("blocked", "bounced", "in_progress"), f"row {rid} {st}")
            if st == "needs_spec":
                gaps = read(lambda: self.bash("next.sh", self.project, "gaps", rid).stdout.strip(), "next")
                need(bool(gaps), f"row {rid} needs_spec not re-specced")
            need(st not in KNOWN, f"unknown status {rid} {st}")
            if st == "rework":
                cnt = int(r["reworkCount"]) if r["reworkCount"].isdigit() else 0
                need(cnt > self.cfg["reworkCap"], f"row {rid} reworkCount above reworkCap")
        need(bool(cp.get("milestone")), "checkpoint milestone set")
        out = read(lambda: self.bash("stale-body.sh", "open", self.project).stdout, "stale-body")
        need(bool(out.strip()), "stale-body item open")

    # -- launches --

    def report_path(self, rid, agent, after=None):
        out = self.bash("next.sh", self.project, "report", rid, agent, "2").stdout.split()
        if len(out) < 2:
            raise DriverError(f"next.sh report {rid} {agent}: no path")
        return out[1] if after and out[0] == after else out[0]

    def prompt(self, agent, rid, row, report, extra):
        lines = [f"code-factory driver launch: {agent} for {rid}.",
                 f"FACTORY_DIR: {self.factory}",
                 f"PROJECT_DIR: {self.project}",
                 f"Ticket {rid}: {self.ticket_path(row)}",
                 f"Branch: {row.get('branch') or 'none'}",
                 f"Base: origin/{self.cfg['baseBranch']}"]
        lines += LAUNCH_INPUTS[agent](row, extra)
        lines += [PRE_APPROVED, DELIVERABLE.format(path=report)]
        return "\n".join(lines)

    def command(self, prompt, agent, model):
        cmd = [self.env.get("CLAUDE_BIN") or "claude", "-p", prompt, "--agent", f"code-factory:{agent}",
               "--model", model, "--output-format", "json"]
        raw = self.env.get("CODE_FACTORY_DRIVE_CLAUDE_ARGS")
        if raw:
            extra = json.loads(raw)
            if not isinstance(extra, list) or not all(isinstance(a, str) for a in extra):
                raise DriverError("CODE_FACTORY_DRIVE_CLAUDE_ARGS is not a JSON array of strings")
            return cmd + extra
        return cmd + ["--plugin-dir", PLUGIN_ROOT, "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}']

    def session(self, cmd, cwd):
        """Worker thread: runs one claude session. Returns a dict; never writes state."""
        if self.limit_hit is not None:
            return {"skipped": True}
        env = dict(self.env, CODE_FACTORY_DRIVE_PASS="1", ENABLE_CLAUDEAI_MCP_SERVERS="false")
        timeout = int(self.env.get("CODE_FACTORY_DRIVER_SESSION_TIMEOUT") or 7200)
        try:
            p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True, start_new_session=True)
        except OSError as e:
            return {"error": f"cannot start: {e}"}
        try:
            out, err = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.communicate()
            return {"error": "timeout"}
        res = {"rc": p.returncode}
        try:
            data = json.loads(out)
            if not isinstance(data, dict):
                raise ValueError
            res.update(data=data)
        except ValueError:
            res["data"] = None
            if p.returncode != 0:
                res["error"] = (err.strip() or out.strip() or f"exit {p.returncode}").split("\n")[0]
        return res

    def run_group(self, launches):
        """launches: list of dicts {agent, id, row, model, extra, on_result, prepare?}. Runs them at most
        max_parallel at once, reruns failures once, and calls on_result(launch, verdict, report) on the
        main thread. A launch failing twice gets an error handoff item."""
        queue = list(launches)
        running = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_parallel) as pool:
            while queue or running:
                while queue and len(running) < self.max_parallel and self.limit_hit is None:
                    ln = queue.pop(0)
                    if ln.get("prepare") and not ln["prepare"](ln):
                        continue
                    self.start(ln, pool, running)
                if self.limit_hit is not None and queue:
                    for ln in queue:
                        self.add_handoff(ln["id"], "state", why="usage-limit")
                        self.in_flight.discard(ln["id"])
                    queue = []
                if not running:
                    continue
                done, _ = concurrent.futures.wait(running, return_when=concurrent.futures.FIRST_COMPLETED)
                for fut in done:
                    ln = running.pop(fut)
                    self.finish(ln, fut.result(), pool, running)

    def start(self, ln, pool, running):
        self.mark_dirty()
        ln["report"] = self.report_path(ln.get("report_id", ln["id"]), ln["agent"], ln.get("report"))
        row = ln["row"]
        cwd = self.checkout_dir(row["branch"]) if row.get("branch") else self.factory
        if not os.path.isdir(cwd):
            cwd = self.factory
        cmd = self.command(self.prompt(ln["agent"], ln["id"], row, ln["report"], ln.get("extra", {})),
                           ln["agent"], ln["model"])
        self.in_flight.add(ln["id"])
        self.log(f"launch {ln['agent']} {ln['id']} ({ln['model']}{', REPO.md models' if ln.get('over') else ''})")
        running[pool.submit(self.session, cmd, cwd)] = ln

    def finish(self, ln, res, pool, running):
        agent, rid = ln["agent"], ln["id"]
        if res.get("skipped"):
            self.add_handoff(rid, "state", why="usage-limit")
            self.in_flight.discard(rid)
            return
        data = res.get("data")
        sid = data.get("session_id") if data else None
        cost = data.get("total_cost_usd") if data else None
        if isinstance(cost, (int, float)):
            self.cost += cost
        self.agent_lines.append(f"agent: {agent} {rid} session={sid} "
                                f"cost={cost if isinstance(cost, (int, float)) else '-'} model={ln['model']}")
        text = str(data.get("result", "")) if data else ""
        if LIMIT.search(text) and self.limit_hit is None:
            m = LIMIT_RESET.findall(text)
            self.limit_hit = reset_epoch(m[-1][7:].strip() if m else "")
            self.log(f"return {agent} {rid} error")
            if ln.get("no_rerun"):
                self.add_handoff(rid, "error", agent, ln["report"] if os.path.exists(ln["report"]) else "-",
                                 "-", "usage-limit during the session; PR state unknown")
            else:
                self.add_handoff(rid, "state", agent, ln["report"], "-", "usage-limit")
            self.in_flight.discard(rid)
            return
        why, v = None, None
        if res.get("error") or (data and data.get("is_error")):
            why = "error: " + (res.get("error") or str(data.get("result", "is_error")).split("\n")[0][:200])
        elif not os.path.exists(ln["report"]):
            why = "no report"
        else:
            try:
                v = verdict.parse(ln["report"], agent)
            except verdict.Unparsed as e:
                why = f"unparsed: {e}"
        word = v.word if v else ("unparsed" if why and why.startswith("unparsed") else "error")
        self.log(f"return {agent} {rid} {word}")
        if why and ln.get("no_rerun"):
            self.add_handoff(rid, "error", agent, ln["report"] if os.path.exists(ln["report"]) else "-", "-",
                             f"{why}; PR state unknown")
            self.in_flight.discard(rid)
            return
        if why:
            if not ln.get("retry") and self.limit_hit is None:
                ln["retry"] = True
                self.log(f"issue: {agent} {rid} {why}; rerunning once")
                self.start(ln, pool, running)
                return
            self.add_handoff(rid, "error", agent, ln["report"], "-", why)
            self.in_flight.discard(rid)
            return
        ln["on_result"](ln, v)
        if not any(f["id"] == rid for f in self.follow):
            self.in_flight.discard(rid)

    # -- stage 1 --

    def stage1(self, rows):
        self.phase("spec check")
        checked = set()
        launches = []
        for rid, r in rows.items():
            if r["status"] not in ("draft", "needs_spec"):
                continue
            checked.add(rid)
            if r["risk"] == "low":
                self.mark_dirty()
                p = self.sh(["python3", self.script("ticket-lint.py"), "--graph", self.graph_path, "--spec",
                             self.code_repo, f"origin/{self.cfg['baseBranch']}", self.ticket_path(r)],
                            check=False)
                if p.returncode == 0:
                    self.log(f"spec check {rid}: lint clean (low)")
                    self.spec_pass(rid, r, rows)
                else:
                    first = (p.stdout.strip() or p.stderr.strip()).split("\n")[0]
                    self.add_handoff(rid, "error", "-", "-", "-", f"ticket-lint: {first}")
                continue
            model, over = choose_model("spec-gate", r["risk"], self.cfg["models"])
            launches.append({"agent": "spec-gate", "id": rid, "row": r, "model": model, "over": over,
                             "on_result": lambda ln, v: self.on_spec_gate(ln, v, rows)})
        self.follow = []
        self.run_group(launches)
        self.run_followups()
        for rid, r in self.rows().items():
            if r["status"] == "spec_ready" and rid not in checked and self.deps_integrated(r, rows):
                self.set_row(rid, status="ready")

    def spec_pass(self, rid, r, rows):
        if r["branch"]:
            self.set_row(rid, status="rework")
        else:
            self.set_row(rid, status="spec_ready")
            if self.deps_integrated(r, rows):
                self.set_row(rid, status="ready")
        self.in_flight.discard(rid)

    def on_spec_gate(self, ln, v, rows):
        rid, r = ln["id"], ln["row"]
        if v.word == "READY":
            self.spec_pass(rid, r, rows)
            return
        self.respec(ln, v, from_spec_gate=True)

    def respec(self, ln, v, from_spec_gate=False, gate=None):
        rid, r = ln["id"], ln["row"]
        if any(g.tag == "owner" for g in v.gaps):
            self.add_handoff(rid, "return", ln["agent"], ln["report"], v.word, "owner gap")
            self.in_flight.discard(rid)
            return
        if r["status"] != "needs_spec":
            self.set_row(rid, gate=gate, status="needs_spec")
            r["status"] = "needs_spec"
        mech = from_spec_gate and all(g.tag == "mechanical" for g in v.gaps)
        model, over = choose_model("ticket", r["risk"], self.cfg["models"], mechanical_only=mech)
        self.follow.append({"agent": "ticket", "id": rid, "row": r, "model": model, "over": over,
                            "extra": {"findings": ln["report"]}, "on_result": self.on_ticket})

    def lint_ticket(self, r):
        p = self.sh(["python3", self.script("ticket-lint.py"), "--graph", self.graph_path, self.ticket_path(r)],
                    check=False)
        if p.returncode == 0:
            for line in p.stdout.splitlines():
                if ": warning: " in line:
                    self.log(line)
        return p

    def on_ticket(self, ln, v):
        rid, r = ln["id"], ln["row"]
        if v.word != "WRITTEN":
            self.add_handoff(rid, "return", "ticket", ln["report"], v.word, f"ticket {v.word}")
            return
        if v.keys.get("risk") != r["risk"]:
            self.add_handoff(rid, "return", "ticket", ln["report"], v.word, f"risk {r['risk']} -> {v.keys.get('risk')}")
            return
        p = self.lint_ticket(r)
        if p.returncode != 0:
            first = (p.stdout.strip() or p.stderr.strip()).split("\n")[0]
            self.add_handoff(rid, "error", "ticket", ln["report"], v.word, f"ticket-lint: {first}")
            return
        self.log(f"spec check {rid}: re-specced; next pass gates it")
        self.changed = True

    def run_followups(self):
        while self.follow and self.limit_hit is None:
            group, self.follow = self.follow, []
            self.run_group(group)
        for ln in self.follow:
            self.add_handoff(ln["id"], "state", why="usage-limit")
            self.in_flight.discard(ln["id"])
        self.follow = []

    # -- stage 2 --

    def stage2(self, rows):
        self.phase("implementer")
        waiting_on_owner = sum(r["status"] in ("in_review", "awaiting_merge") for r in rows.values())
        launches = []
        for rid, r in rows.items():
            if r["status"] not in ("ready", "rework"):
                continue
            if not self.deps_integrated(r, rows):
                self.add_handoff(rid, "state", why="dependsOn not integrated")
                continue
            if r["status"] == "rework" and r["pr"]:
                self.add_handoff(rid, "state", why="rework on open PR")
                continue
            text = self.read_ticket(r)
            ttype = ticket_type(text)
            if (r["status"] == "ready" and r["milestone"] == "none" and ttype in ("Chore", "Docs")
                    and waiting_on_owner >= self.cfg["choreBudget"]):
                self.log(f"chore-budget: {rid} waits ({waiting_on_owner} PRs on the owner)")
                continue
            agent = "docs" if ttype == "Docs" else "implementer"
            rework_text = None
            extra = {}
            if r["status"] == "rework":
                info = latest_rework(text)
                rework_text = bool(info and info["text"])
                extra["rework"] = info["heading"] if info else "none (a re-spec of started work)"
            model, over = choose_model(agent, r["risk"], self.cfg["models"], rework_text=rework_text)
            launches.append({"agent": agent, "id": rid, "row": r, "model": model, "over": over, "extra": extra,
                             "prepare": self.prepare_impl, "on_result": self.on_impl})
        self.follow = []
        self.run_group(launches)

    def prepare_impl(self, ln):
        rid, r = ln["id"], ln["row"]
        branch = r["branch"]
        if not branch:
            if not self.cfg.get("branchPrefix"):
                self.add_handoff(rid, "error", ln["agent"], "-", "-", "config branchPrefix")
                return False
            m = re.match(r"^[A-Za-z]+-(\d+)-(.+)\.md$", os.path.basename(r["ticket"]))
            if not m:
                self.add_handoff(rid, "error", ln["agent"], "-", "-", f"cannot name a branch from {r['ticket']}")
                return False
            branch = f"{self.cfg['branchPrefix']}-{m.group(1)}-{m.group(2)}"
        self.mark_dirty()
        p = self.bash("checkout.sh", "task", self.project, branch, f"origin/{self.cfg['baseBranch']}", check=False)
        if p.returncode != 0:
            first = (p.stderr.strip() or p.stdout.strip()).split("\n")[0]
            self.add_handoff(rid, "error", ln["agent"], "-", "-", f"checkout.sh exit {p.returncode}: {first}")
            return False
        self.set_row(rid, status="in_progress", branch=branch)
        r["branch"] = branch
        r["status"] = "in_progress"
        return True

    def on_impl(self, ln, v):
        rid, r = ln["id"], ln["row"]
        tip = v.keys.get("tip")
        if v.word == "needs_review" and self.is_commit(r["branch"], tip):
            self.set_row(rid, status="needs_review", branchTip=tip)
            return
        why = "bad tip" if v.word == "needs_review" else v.keys.get("reason", v.word)
        self.add_handoff(rid, "return", ln["agent"], ln["report"], v.word, why)

    # -- stage 3 --

    def stage3(self, rows):
        self.phase("review and acceptance-test")
        launches = []
        for rid, r in rows.items():
            if r["status"] not in ("needs_review", "reviewed"):
                continue
            if not self.deps_integrated(r, rows):
                self.add_handoff(rid, "state", why="dependsOn not integrated")
                continue
            info = latest_rework(self.read_ticket(r))
            r["delta"] = info if info and info["source"] else None
            if r["status"] == "needs_review":
                launches.append(self.review_launch(rid, r))
            else:
                ln = self.acceptance_launch(rid, r)
                if ln:
                    launches.append(ln)
        self.follow = []
        self.run_group(launches)
        self.run_followups()

    def review_launch(self, rid, r):
        d = r.get("delta")
        extra = {"risk": r["risk"]}
        delta_text = False
        if d and d["text"] and d["gate"] == "review":
            extra["delta"] = d["bounced"]
            extra["delta_kind"] = "bounced"
            delta_text = True
        elif d and "review" in d["passed"]:
            extra["delta"] = d["passed"]["review"]
            extra["delta_kind"] = "passed"
        model, over = choose_model("review", r["risk"], self.cfg["models"], delta_text=delta_text)
        return {"agent": "review", "id": rid, "row": r, "model": model, "over": over, "extra": extra,
                "on_result": self.on_review}

    def acceptance_launch(self, rid, r):
        ttype = ticket_type(self.read_ticket(r))
        if r["risk"] == "low" or ttype == "Chore":
            self.mark_dirty()
            self.log(f"acceptance-test {rid}: skipped ({'low risk' if r['risk'] == 'low' else 'Chore'})")
            self.set_row(rid, status="tested")
            self.in_flight.discard(rid)
            return None
        extra = {"tip": r["branchTip"]}
        d = r.get("delta")
        if d and "acceptance-test" in d["passed"]:
            extra["delta"] = d["passed"]["acceptance-test"]
        model, over = choose_model("acceptance-test", r["risk"], self.cfg["models"])
        return {"agent": "acceptance-test", "id": rid, "row": r, "model": model, "over": over, "extra": extra,
                "on_result": self.on_acceptance}

    def on_review(self, ln, v):
        rid, r = ln["id"], ln["row"]
        if v.word == "APPROVE":
            if v.keys.get("tip") != r["branchTip"]:
                self.add_handoff(rid, "return", "review", ln["report"], v.word, "tip differs from branchTip")
                self.in_flight.discard(rid)
                return
            self.set_row(rid, status="reviewed")
            r["status"] = "reviewed"
            ln2 = self.acceptance_launch(rid, r)
            if ln2:
                self.follow.append(ln2)
            return
        if v.word == "REQUEST_CHANGES":
            self.bounce(ln, v, "review")
            return
        if v.word == "NEEDS_SPEC":
            self.respec(ln, v, gate="review")
            return
        self.add_handoff(rid, "return", "review", ln["report"], v.word, f"review {v.word}")
        self.in_flight.discard(rid)

    def on_acceptance(self, ln, v):
        rid, r = ln["id"], ln["row"]
        if v.word == "PASS":
            tip = v.keys.get("tip")
            if not self.is_commit(r["branch"], tip):
                self.add_handoff(rid, "return", "acceptance-test", ln["report"], v.word, "tip is not a commit")
            else:
                self.set_row(rid, status="tested", branchTip=tip)
            self.in_flight.discard(rid)
            return
        if v.word == "SKIPPED":
            self.set_row(rid, status="tested")
            self.in_flight.discard(rid)
            return
        if v.word == "IMPL_DEFECT":
            self.bounce(ln, v, "acceptance-test")
            return
        if v.word == "SPEC_GAP":
            self.respec(ln, v, gate="acceptance-test")
            return
        self.add_handoff(rid, "return", "acceptance-test", ln["report"], v.word, f"acceptance-test {v.word}")
        self.in_flight.discard(rid)

    def bounce(self, ln, v, gate, fixes=None, passed_none=False, bounced=None):
        """Writes the Rework section from the gate's Required fixes, then sets rework. The suite passes
        its own `### <id>` group's fixes, no passed tips, and its sha: as the bounced tip."""
        rid, r = ln["id"], ln["row"]
        open_fixes = v.fixes if fixes is None else fixes
        if not open_fixes:
            self.add_handoff(rid, "return", gate, ln["report"], v.word, "no Required fixes")
            return
        text_only = gate == "review" and v.keys.get("text-only") == "yes"
        text = self.read_ticket(r)
        secs = rework_sections(text)
        count = int(r["reworkCount"]) if r["reworkCount"].isdigit() else 0
        if not text_only:
            if count + 1 > self.cfg["reworkCap"]:
                self.add_handoff(rid, "return", gate, ln["report"], v.word, f"reworkCap {self.cfg['reworkCap']}")
                return
            nontext = sum(1 for s in secs if not s[3] and s[2] != "rebase")
            if nontext + 1 >= self.cfg["respecThreshold"]:
                self.add_handoff(rid, "return", gate, ln["report"], v.word,
                                 f"respecThreshold {self.cfg['respecThreshold']}")
                return
        n = len(secs) + 1
        prev = latest_rework(text)
        passed = dict(prev["passed"]) if prev and not passed_none else {}
        if gate == "acceptance-test":
            passed["review"] = r["branchTip"]
        passed.pop(gate, None)
        plist = ", ".join(f"{g}={passed[g]}" for g in GATE_ORDER if g in passed) or "none"
        bounced = bounced or v.keys.get("tip") or r["branchTip"]
        edits = [c for f in open_fixes for c in f.criteria]
        lines = text.split("\n")
        try:
            lines = apply_criteria(lines, edits, n)
        except ValueError as e:
            self.add_handoff(rid, "return", gate, ln["report"], v.word, f"criterion {e} past the list")
            return
        body = "\n".join(lines).rstrip("\n")
        date = datetime.date.today().isoformat()
        head = f"## Rework {n} - {date} ({gate}{', text' if text_only else ''})"
        src = f"Source: reports/{os.path.basename(ln['report'])}; passed tips: {plist}; bounced tip: {bounced}"
        section = "\n".join([head, src, "", "### Required fixes"] + [f.text for f in open_fixes])
        self.write_ticket(r, body + "\n\n" + section + "\n")
        p = self.lint_ticket(r)
        if p.returncode != 0:
            first = (p.stdout.strip() or p.stderr.strip()).split("\n")[0]
            self.add_handoff(rid, "error", gate, ln["report"], v.word, f"ticket-lint after Rework {n}: {first}")
            return
        cells = {"status": "rework"}
        if not text_only:
            cells["reworkCount"] = str(count + 1)
        self.set_row(rid, gate=gate, **cells)

    # -- stage 4: Batch gate, fast path --

    def fast_path(self, rows):
        """(row id, batch-risk output dict) for a fast-path batch, or (None, why) for any other tested set,
        or (None, None) when no row is tested."""
        tested = [rid for rid, r in rows.items() if r["status"] == "tested"]
        if not tested:
            return None, None
        if len(tested) > 1:
            return None, f"{len(tested)} tested rows"
        rid = tested[0]
        r = rows[rid]
        if r["pr"]:
            return None, f"has PR #{r['pr']}"
        for d in r["deps"]:
            if rows.get(d, {}).get("status") != "integrated":
                return None, f"dependency {d} not integrated"
        p = self.sh(["bash", self.script("batch-risk.sh"), r["branch"], r["risk"]], check=False)
        if p.returncode != 0:
            return None, f"batch-risk.sh exit {p.returncode}"
        risk = dict(line.split(": ", 1) for line in p.stdout.splitlines() if ": " in line)
        if risk.get("simplify") != "none":
            return None, f"simplify: {risk.get('simplify', 'missing')}"
        if risk.get("tech-lead") not in ("sonnet", "opus"):
            return None, "batch-risk.sh printed no tech-lead model"
        return rid, risk

    def stage4(self, rows):
        self.phase("batch gate")
        rid, risk = self.fast_path(rows)
        if rid is None:
            if risk:
                for tid, r in rows.items():
                    if r["status"] == "tested":
                        self.add_handoff(tid, "state", why=f"Batch gate not fast path: {risk}")
            return
        r = rows[rid]
        r["batch"] = f"{rid}-{rid}"
        r["tl_model"] = risk["tech-lead"]
        model, over = choose_model("suite", r["risk"], self.cfg["models"])
        self.follow = []
        self.run_group([{"agent": "suite", "id": rid, "row": r, "model": model, "over": over,
                         "report_id": f"batch-{r['batch']}", "extra": {"batch": r["batch"]},
                         "on_result": self.on_suite}])
        self.run_followups()

    def on_suite(self, ln, v):
        rid, r = ln["id"], ln["row"]
        sha = v.keys.get("sha")
        if sha is not None and sha != r["branchTip"]:
            self.add_handoff(rid, "return", "suite", ln["report"], v.word, f"suite sha {sha} is not branchTip")
            return
        if v.word == "BLOCKER":
            self.add_handoff(rid, "return", "suite", ln["report"], v.word, "suite BLOCKER")
            return
        if v.word == "PASS":
            if v.keys.get("environment") == "mismatch":
                self.log(f"issue: suite {rid}: runtime mismatch under Environment in "
                         f"{os.path.relpath(ln['report'], self.project)}")
            model, over = choose_model("tech-lead", r["risk"], self.cfg["models"], table=r["tl_model"])
            self.follow.append({"agent": "tech-lead", "id": rid, "row": r, "model": model, "over": over,
                                "report_id": f"batch-{r['batch']}", "no_rerun": True,
                                "extra": {"batch": r["batch"], "base": f"origin/{self.cfg['baseBranch']}"}, "on_result": self.on_tech_lead})
            return
        fails = [verdict.FAIL_VALUE.match(x).groups() for x in v.lists["fail"]]
        other = [t for t, _ in fails if t != rid]
        if other:
            self.add_handoff(rid, "return", "suite", ln["report"], v.word, f"fail: names another task {other[0]}")
            return
        cls = fails[0][1]
        if cls in ("stale-test", "impl-defect"):
            self.bounce(ln, v, "suite", fixes=[f for f in v.fixes if f.task == rid], passed_none=True,
                        bounced=sha)
        elif cls == "spec-gap":
            self.set_row(rid, gate="suite", status="needs_spec")
            self.add_handoff(rid, "return", "suite", ln["report"], v.word, "fail: spec-gap; re-spec with the finding")
        else:
            self.add_handoff(rid, "return", "suite", ln["report"], v.word, f"fail: {cls}")

    def on_tech_lead(self, ln, v):
        rid, r = ln["id"], ln["row"]
        if v.word != "OPENED":
            self.add_handoff(rid, "return", "tech-lead", ln["report"], v.word, f"tech-lead {v.word}")
            return
        prs = [x.split() for x in v.lists["pr"]]
        mine = [p for p in prs if p[0] == rid and p[3] == "new"]
        rest = [p for p in prs if p not in mine]
        if len(mine) == 1 and not self.record_pr(ln, r, mine[0][1], mine[0][2]):
            return
        cases = [] if len(mine) == 1 else [f"{len(mine)} new pr: lines for {rid}"]
        cases += [f"update pr: line #{p[1]}" if p[0] == rid else f"pr: line names {p[0]}" for p in rest]
        if cases:
            self.add_handoff(rid, "return", "tech-lead", ln["report"], v.word, "; ".join(cases))
            return
        n = mine[0][1]
        self.ci_wait(rid, n)
        if self.cfg["maxMergeRisk"]:
            self.add_handoff(rid, "auto-merge", why=f"#{n}")

    def record_pr(self, ln, r, n, sha):
        """Verifies the opened PR with gh pr view, then records it: the openPRs entry, the row, and
        the task checkout's origin tip. True when every step held."""
        rid = ln["id"]

        def fail(what, issue=False):
            if issue:
                self.log(f"issue: {rid} #{n} {sha}: {what}")
            self.add_handoff(rid, "error", "tech-lead", ln["report"], "OPENED", f"#{n} {sha}: {what}")
            return False

        try:
            repo = self.gh_repo()
        except NeedsManager as e:
            return fail(str(e))
        p = self.sh(["gh", "pr", "view", n, "--repo", repo, "--json", "headRefOid,isDraft,state"], check=False)
        if p.returncode != 0:
            return fail(f"gh pr view exit {p.returncode}")
        try:
            st = json.loads(p.stdout)
        except ValueError:
            return fail("gh pr view printed no JSON")
        if not isinstance(st, dict):
            return fail("gh pr view printed no JSON object")
        if st.get("state") != "OPEN":
            return fail(f"PR state {st.get('state')}")
        if st.get("isDraft") is not True:
            return fail("PR is not a draft")
        if st.get("headRefOid") != sha:
            return fail(f"PR head {st.get('headRefOid')}")
        if sha != r["branchTip"]:
            return fail(f"pr: sha is not branchTip {r['branchTip']}")
        try:
            self.add_open_pr(n, sha)
        except (OSError, ValueError) as e:
            return fail(f"checkpoint.json openPRs write failed: {e}", issue=True)
        try:
            self.set_row(rid, status="in_review", pr=n, branchTip=sha)
        except DriverError as e:
            return fail(f"graph set in_review failed: {e}", issue=True)
        self.moves[rid] = (f"in_review #{n}", None)
        p = self.bash("checkout.sh", "task", self.project, r["branch"], check=False)
        tips = [line.split()[-1] for line in p.stdout.splitlines()
                if line.split()[:1] in (["created"], ["updated"], ["reused"])]
        if p.returncode != 0:
            first = (p.stderr.strip() or p.stdout.strip()).split("\n")[0]
            return fail(f"checkout.sh task exit {p.returncode}: {first}", issue=True)
        if tips[-1:] != [sha]:
            return fail(f"checkout.sh task printed tip {tips[-1] if tips else 'none'}", issue=True)
        return True

    def add_open_pr(self, n, sha):
        path = os.path.join(self.project, "checkpoint.json")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        cp = json.loads(text)
        if not isinstance(cp, dict):
            raise ValueError("checkpoint.json is not an object")
        prs = cp.get("openPRs")
        if prs is None:
            prs = cp["openPRs"] = {}
        prs[str(n)] = {"headSha": sha}
        out = json.dumps(cp, indent=2, ensure_ascii=False) + ("\n" if text.endswith("\n") else "")
        self.mark_dirty()
        tmp = f"{path}.tmp-{os.getpid()}"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(out)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        self.touched.add(path)
        self.log(f"recorded openPRs.{n}.headSha {sha}")

    def ci_wait(self, rid, n):
        if not self.cfg["babysit"]:
            return
        timeout = int(self.env.get("CODE_FACTORY_DRIVER_CI_TIMEOUT") or 3600)
        self.phase(f"ci wait #{n}")
        p = subprocess.Popen(["bash", self.script("ci-wait.sh"), self.gh_repo(), n, "--factory", self.factory],
                             cwd=self.factory, env=self.env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        try:
            rc = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.wait()
            rc = 124
        if rc == 0:
            self.log(f"ci {n}: green")
        elif rc == CI_WAIT_CONFIG:
            self.add_handoff(rid, "error", "-", "-", str(rc), f"#{n}: autoMerge.requiredChecks unreadable (ci-wait.sh)")
        else:
            self.add_handoff(rid, "ci", "babysitter", "-", str(rc), f"#{n}")

    # -- end --

    def headline(self):
        if not self.move_order:
            return "drained"
        parts = []
        for rid in self.move_order:
            st, gate = self.moves[rid]
            parts.append(f"{rid} {st}" + (f" ({gate})" if gate else ""))
        return "; ".join(parts)

    def write_handoff(self):
        if not self.handoff:
            return
        self.mark_dirty()
        path = os.path.join(self.project, "reports", "driver-handoff.md")
        lines = []
        for k, item in enumerate(self.handoff, 1):
            why = re.sub(r"\s+", " ", item[5]).strip() or "-"
            line = f"h{k} " + " ".join(re.sub(r"\s+", "_", x) for x in item[:5]) + " " + why
            lines.append(line)
            self.log(f"handoff: {line}")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        self.touched.add(path)

    def porcelain(self):
        p = subprocess.run(["git", "-C", self.factory, "status", "--porcelain", "-uall", "--", self.project],
                           env=self.env, capture_output=True, text=True)
        out = set()
        for line in p.stdout.split("\n"):
            if len(line) > 3:
                path = line[3:]
                if " -> " in path:
                    path = path.split(" -> ", 1)[1]
                out.add(os.path.join(self.factory, path.strip('"')))
        return out

    def commit(self, ended):
        self.log(f"ended {self.now()} {ended}")
        if not self.dirty:
            return
        paths = sorted(self.touched | (self.porcelain() - self.porcelain_start))
        paths = [os.path.relpath(p, self.factory) for p in paths if os.path.exists(p) or p in self.touched]
        if not paths:
            return
        g = ["git", "-C", self.factory]
        subprocess.run(g + ["add", "--"] + paths, env=self.env, capture_output=True, check=True)
        r = subprocess.run(g + ["commit", "-q", "-m", f"code-factory: driver pass: {self.headline()}"],
                           env=self.env, capture_output=True, text=True)
        if r.returncode != 0 and "nothing to commit" not in r.stdout + r.stderr:
            raise DriverError(f"state commit failed: {(r.stderr or r.stdout).strip()}")
        if self.cfg.get("pushState"):
            p = self.bash("push.sh", self.factory, "HEAD", check=False)
            if p.returncode != 0:
                line = f"{self.now()} issue: state push failed (exit {p.returncode})"
                print(line, file=sys.stderr)
                with open(self.log_path, encoding="utf-8") as f:
                    log = f.read().rstrip("\n").split("\n")
                log.insert(len(log) - 1, line)
                with open(self.log_path, "w", encoding="utf-8") as f:
                    f.write("\n".join(log) + "\n")
                subprocess.run(g + ["commit", "-q", "--amend", "--no-edit", "--", self.log_path],
                               env=self.env, capture_output=True)

    # -- lock --

    def take_lock(self):
        if self.env.get("CODE_FACTORY_DRIVE_PASS") == "1" or self.dry_run:
            return
        owner = self.env.get("CODE_FACTORY_LOCK_OWNER")
        if not owner:
            owner = f"run-pass-{os.getpid()}"
            self.env["CODE_FACTORY_LOCK_OWNER"] = owner
        self.owner = owner
        p = self.bash("lock.sh", "acquire", self.project, "run", check=False)
        if p.returncode != 0:
            held = (p.stdout.strip() or p.stderr.strip()).split("\n")[0]
            raise LockHeld(held)
        self.lock_taken = True
        lease = self.env.get("CODE_FACTORY_LOCK_LEASE") or "60"
        every = max(1, (int(lease) if lease.isdigit() else 60) // 3)

        def renew():
            while not self.renew_stop.wait(every):
                self.bash("lock.sh", "renew", owner, check=False)

        self.renew_thread = threading.Thread(target=renew, daemon=True)
        self.renew_thread.start()

    def release_lock(self):
        if self.lock_taken:
            self.renew_stop.set()
            self.renew_thread.join()
            self.bash("lock.sh", "release", self.project, check=False)
            self.lock_taken = False

    # -- driver --

    def plan(self, rows):
        groups = [
            ("spec", [(("ticket-lint", "-") if r["risk"] == "low" else
                       ("spec-gate", choose_model("spec-gate", r["risk"], self.cfg["models"])[0]), rid)
                      for rid, r in rows.items() if r["status"] in ("draft", "needs_spec")]),
            ("implementer", [((("docs" if ticket_type(self.read_ticket(r)) == "Docs" else "implementer"),
                               choose_model("implementer", r["risk"], self.cfg["models"],
                                            rework_text=(None if r["status"] == "ready" else
                                                         bool((latest_rework(self.read_ticket(r)) or {})
                                                              .get("text"))))[0]), rid)
                             for rid, r in rows.items() if r["status"] in ("ready", "rework")
                             and self.deps_integrated(r, rows)]),
            ("review", [(("review", choose_model("review", r["risk"], self.cfg["models"])[0])
                         if r["status"] == "needs_review" else
                         ("acceptance-test", choose_model("acceptance-test", r["risk"], self.cfg["models"])[0]), rid)
                        for rid, r in rows.items() if r["status"] in ("needs_review", "reviewed")
                        and self.deps_integrated(r, rows)]),
        ]
        for stage, items in groups:
            if items:
                return [f"plan: {stage} {a} {rid} ({m})" for (a, m), rid in items]
        rid, _ = self.fast_path(rows)
        if rid:
            return [f"plan: batch suite {rid} ({choose_model('suite', rows[rid]['risk'], self.cfg['models'])[0]})"]
        return []

    def run(self):
        out = {"result": "ok", "reason": None}
        try:
            self.step = "config"
            self.read_config()
            self.step = "lock"
            self.take_lock()
            if not self.dry_run:
                self.step = "checkout clean"
                p = self.bash("checkout.sh", "clean", self.project, check=False)
                if p.returncode != 0:
                    raise NeedsManager(f"read failed: checkout.sh clean exit {p.returncode}")
            self.phase("prescan")
            self.prescan()
            rows = self.rows()
            self.start_status = self.bash("graph.sh", self.graph_path, "list", "status").stdout
            if self.dry_run:
                for line in self.plan(rows):
                    print(line)
                return out
            self.porcelain_start = self.porcelain()
            self.log("pick: run (driver)")
            for stage in (self.stage1, self.stage2, self.stage3, self.stage4):
                if self.limit_hit is not None:
                    break
                stage(self.rows())
            if self.limit_hit is not None:
                out.update(result="error", reason="usage-limit")
                for rid in sorted(self.in_flight):
                    self.add_handoff(rid, "state", why="usage-limit")
            self.write_handoff()
            if out["result"] == "ok" and self.handoff:
                out.update(result="needs-manager", reason=f"handoff: {len(self.handoff)} items")
            self.commit("error" if out["result"] == "error" else "handoff" if self.handoff else "ok")
        except NeedsManager as e:
            out.update(result="needs-manager", reason=str(e))
        except LockHeld as e:
            out.update(result="error", reason=f"lock held: {e}")
        except Exception as e:  # noqa: BLE001 - every uncaught exception ends here
            text = re.sub(r"\s+", " ", f"{type(e).__name__}: {e}").strip()
            out.update(result="error", reason=f"driver error at {self.step}: {text}")
            if self.dirty:
                try:
                    self.log(f"issue: driver error at {self.step}: {text}")
                    for rid in sorted(self.in_flight):
                        self.add_handoff(rid, "error", why=f"driver error at {self.step}")
                    self.write_handoff()
                    self.commit("error")
                except Exception as e2:  # noqa: BLE001
                    print(f"run-pass.py: cleanup failed: {e2}", file=sys.stderr)
        finally:
            self.release_lock()
        return out


class LockHeld(Exception):
    pass


def reset_epoch(when):
    if not when:
        return "unknown"
    p = subprocess.run(["date", "-d", when, "+%s"], capture_output=True, text=True)
    if p.returncode != 0 or not p.stdout.strip().isdigit():
        return "unknown"
    t, now = int(p.stdout.strip()), int(time.time())
    return str(t if t > now else t + 86400)


def _review_inputs(row, x):
    out = [f"Risk: {x.get('risk', row.get('risk'))}"]
    if x.get("delta_kind") == "bounced":
        out.append(f"Delta mode: the tip you bounced is {x['delta']} (a text-only rework).")
    elif x.get("delta"):
        out.append(f"Delta mode: the tip you last approved is {x['delta']}.")
    return out


def _acceptance_inputs(row, x):
    out = [f"Reviewed tip: {x.get('tip')}"]
    if x.get("delta"):
        out.append(f"Rework: the tip you last passed is {x['delta']}.")
    return out


def _impl_inputs(row, x):
    if "rework" in x:
        return [f"Rework: the latest Rework heading is {x['rework']}."]
    return []


def _ticket_inputs(row, x):
    return [f"Re-spec mode. Findings: {x['findings']}"]


def _suite_inputs(row, x):
    return [f"Batch: {x['batch']} (one task)",
            f"Top-of-stack SHA: {row['branchTip']}",
            f"Top branch: {row['branch']}",
            f"Tasks: {row['id']} on branch {row['branch']}"]


def _tech_lead_inputs(row, x):
    return [f"Batch: {x['batch']} (one task)",
            f"Tasks, bottom-up (task -> branch -> base): {row['id']} -> {row['branch']} -> "
            f"{x['base']}, **new**, risk {row['risk']}"]


LAUNCH_INPUTS = {
    "suite": _suite_inputs,
    "tech-lead": _tech_lead_inputs,
    "spec-gate": lambda row, x: [],
    "implementer": _impl_inputs,
    "docs": _impl_inputs,
    "review": _review_inputs,
    "acceptance-test": _acceptance_inputs,
    "ticket": _ticket_inputs,
}


def main(argv):
    usage = "usage: run-pass.py <PROJECT_DIR> [--max-parallel N] [--dry-run]"
    args, project, max_parallel, dry = list(argv), None, 4, False
    while args:
        a = args.pop(0)
        if a == "--dry-run":
            dry = True
        elif a == "--max-parallel":
            if not args or not re.fullmatch(r"[1-9][0-9]*", args[0]):
                print(usage, file=sys.stderr)
                return 2
            max_parallel = int(args.pop(0))
        elif a.startswith("-") or project is not None:
            print(usage, file=sys.stderr)
            return 2
        else:
            project = a
    if project is None or not os.path.isdir(project):
        print(usage, file=sys.stderr)
        return 2
    p = Pass(project, max_parallel, dry)
    out = p.run()
    for line in p.agent_lines:
        print(line)
    print(f"result: {out['result']}")
    print(f"changed: {'yes' if p.changed else 'no'}")
    print(f"cost: {round(p.cost, 6):g}")
    print(f"headline: {p.headline()}")
    if out["reason"]:
        print(f"reason: {out['reason']}")
    if out["reason"] == "usage-limit":
        print(f"limit: {p.limit_hit}")
    sys.stdout.flush()
    return {"ok": 0, "needs-manager": 10}.get(out["result"], 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
