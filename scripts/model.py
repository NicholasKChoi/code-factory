#!/usr/bin/env python3
"""Chooses the model for one agent launch (manage.md Risk and model choice). Stdlib only. Run by the
manager as a command and imported by run-pass.py.

Usage: model.py <PROJECT_DIR> <agent> <risk> [--text-delta] [--bounce correctness] [--respec mechanical|gaps|other]
  PROJECT_DIR  absolute path of the project state dir; FACTORY_DIR is its grandparent.
  agent        the agent name without the `code-factory:` prefix (`simplify` for the simplify pass).
  risk         the confirmed risk; a value outside low|standard|high is read as high.
  --text-delta          the delta review after a text-only rework (review only).
  --bounce correctness  a rework after a correctness or invariant bounce (implementer and docs only),
                        except the first fixes a review asks for on the ticket: they come with their
                        direction, and the review reads the result (rework.py, first_review);
  --respec mechanical   a ticket re-spec whose every finding is a decided owner answer, a design
                        change, a tech-lead test case, or a spec-gate gap tagged [mechanical];
  --respec gaps         the first re-spec of a ticket (it has no `## Re-spec` section) when its findings
                        are spec-gate gaps, none tagged [owner]: each names its fix, and spec-gate reads
                        the result before anything is built;
  --respec other        a ticket re-spec holding anything else (ticket only). No --respec: a new ticket.
Stdout: `model: <model> (table|frontmatter|REPO.md models)`, exit 0. Exit 2, nothing on stdout, the
reason on stderr: a usage error (an unknown or repeated flag, a flag for an agent it does not apply
to, an agent name outside [a-z][a-z-]*), a missing REPO.md, or a `models` value in no form below.

Table (source `table`):
  implementer, docs  low sonnet, standard sonnet, high opus; --bounce correctness: opus at every risk
  review             low sonnet, standard opus, high opus; --text-delta: sonnet at every risk
  tech-lead          low sonnet, standard sonnet, high opus (the risk is the batch risk)
  ticket             new sonnet, --respec mechanical sonnet, --respec other opus, at every risk;
                     --respec gaps: low sonnet, standard sonnet, high opus
Every other agent (source `frontmatter`): the `model:` line of agents/<agent>.md frontmatter; sonnet
when the file or the line is absent.

REPO.md `models` (source `REPO.md models`) wins over the table, the frontmatter, and every flag, for
the agents and tiers it lists; an unlisted agent or tier keeps the result above. Its forms: a flow map
`{}` / `{agent: model | {tier: model, ...}, ...}` (one nesting level, tier low|standard|high), or
`models:` then lines indented two spaces `agent: model` / `agent: {tier: model, ...}` up to the next
column-0 line (comment-only and blank lines skipped). A model name is [A-Za-z0-9._-]+.

REPO.md and PROJECT.md fields are column-0 `key: value` lines of the frontmatter (the whole file
when it has none); text from ` #` on is dropped; one pair of surrounding quotes is stripped.

Importable: choose(agent, risk, models=None, rework_text=None, delta_text=False, ticket="new",
table=None) -> (model, source). rework_text False is a correctness bounce; ticket is new, mechanical,
gaps, or other; table is a model another script decided (batch-risk.py for tech-lead), taking the table's
place. parse_models raises ValueError or IndexError on a form it does not know.
"""
import functools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.path.dirname(HERE)
TIERS = ("low", "standard", "high")
TICKET_KINDS = ("new", "mechanical", "gaps", "other")
MODEL_NAME = re.compile(r"^[A-Za-z0-9._-]+$")
AGENT_NAME = re.compile(r"^[a-z][a-z-]*$")
USAGE = ("usage: model.py <PROJECT_DIR> <agent> <risk> [--text-delta] [--bounce correctness] "
         "[--respec mechanical|gaps|other]")
FLAG_AGENTS = {"--text-delta": ("review",), "--bounce": ("implementer", "docs"), "--respec": ("ticket",)}


class UsageError(Exception):
    pass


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


def choose(agent, risk, models=None, rework_text=None, delta_text=False, ticket="new", table=None):
    tier = risk if risk in TIERS else "high"
    source = "table"
    if table:
        model = table
    elif agent in ("implementer", "docs"):
        model = "opus" if tier == "high" or rework_text is False else "sonnet"
    elif agent == "review":
        model = "sonnet" if tier == "low" or delta_text else "opus"
    elif agent == "tech-lead":
        model = "opus" if tier == "high" else "sonnet"
    elif agent == "ticket":
        if ticket not in TICKET_KINDS:
            raise ValueError(ticket)
        model = "opus" if ticket == "other" or (ticket == "gaps" and tier == "high") else "sonnet"
    else:
        model, source = frontmatter_model(agent), "frontmatter"
    over = (models or {}).get(agent)
    if isinstance(over, str):
        return over, "REPO.md models"
    if isinstance(over, dict) and tier in over:
        return over[tier], "REPO.md models"
    return model, source


def parse_args(argv):
    if len(argv) < 3:
        raise UsageError(USAGE)
    project, agent, risk, rest = argv[0], argv[1], argv[2], argv[3:]
    if not os.path.isabs(project) or not os.path.isdir(project):
        raise UsageError(f"PROJECT_DIR is not an absolute directory path: {project}")
    if not AGENT_NAME.match(agent):
        raise UsageError(f"bad agent name: {agent}")
    opts = {"rework_text": None, "delta_text": False, "ticket": "new"}
    seen = set()
    i = 0
    while i < len(rest):
        flag = rest[i]
        if flag not in FLAG_AGENTS or flag in seen:
            raise UsageError(f"unknown or repeated option: {flag}\n{USAGE}")
        seen.add(flag)
        if agent not in FLAG_AGENTS[flag]:
            raise UsageError(f"{flag} does not apply to {agent}")
        if flag == "--text-delta":
            opts["delta_text"] = True
            i += 1
            continue
        value = rest[i + 1] if i + 1 < len(rest) else None
        if flag == "--bounce" and value == "correctness":
            opts["rework_text"] = False
        elif flag == "--respec" and value in TICKET_KINDS[1:]:
            opts["ticket"] = value
        else:
            raise UsageError(f"bad value for {flag}: {value}\n{USAGE}")
        i += 2
    return project, agent, risk, opts


def main(argv):
    try:
        project, agent, risk, opts = parse_args(argv)
    except UsageError as e:
        print(f"model.py: {e}", file=sys.stderr)
        return 2
    repo_md = os.path.join(os.path.dirname(os.path.dirname(project)), "REPO.md")
    try:
        models = parse_models(*read_fields(repo_md))
    except OSError as e:
        print(f"model.py: cannot read REPO.md: {e}", file=sys.stderr)
        return 2
    except (ValueError, IndexError) as e:
        print(f"model.py: REPO.md models in no accepted form: {e}", file=sys.stderr)
        return 2
    model, source = choose(agent, risk, models, **opts)
    print(f"model: {model} ({source})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
