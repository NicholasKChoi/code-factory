#!/usr/bin/env python3
"""Creates, reuses, shares branches between, and removes the factory's checkouts. Each checkout is a
standalone clone of the code repo under $FACTORY_DIR/<worktreeRoot>/, so nothing writes the code
repo's .git (no worktrees, refs, or config).
Usage: checkout.py task   <PROJECT_DIR> <branch> [<base>]
         Task checkout at <root>/<branch>. Source order: the checkout already there, the code repo's
         refs/heads/<branch>, the commit another machine saved (`save`, below), origin/<branch>, a new
         branch from <base> (no upstream). <base> that
         begins origin/ is read as origin/<x>; any other <base> is a task branch, fetched (forced)
         into refs/heads/<base> on every call from a task checkout at <root>/<base>, else from
         origin/<base>. A reused checkout is checked out on <branch>, then reconciled with
         origin/<branch>: fast-forward; when diverged, reset when the branch tip is the
         origin/<branch> the checkout held before this call's fetch (no commit since that fetch,
         so a rebase pushed to origin is taken as is) or when `git cherry` finds no local-only
         commits, else rebase onto origin/<branch> (commits patch-identical to one on origin are
         dropped). The rebase runs only when the replay guard passes: the checkout held an
         origin/<branch> before this call's fetch (the previous origin tip), the branch descends
         from it, and every local-only commit is above it. A rebase that fails is aborted, leaving
         the branch, HEAD, and tree as they were, exit 4.
         Then a branch whose tip is in the saved history, but is not the newest saved commit or above
         it, moves to that commit: another machine went on from here. A tip with commits that were
         never saved stays. A saved commit that lacks a commit of origin/<branch> is never used.
         A guard stop with the previous origin tip equal to the fetched one also says this call's
         fetch moved nothing.
       checkout.py scratch <PROJECT_DIR> <name> <ref> [<task branch> ...]
         Throwaway checkout at <root>/<name>, always a fresh clone, HEAD detached at <ref>. Each
         listed task branch is fetched (forced) into refs/heads/<task branch> first, from the same
         source fetch uses. <ref> is origin/<x>, a listed task branch, or any other commit the new
         clone resolves (a SHA reachable from a listed branch or origin). An existing
         <root>/<name> is removed first only when it is this project's scratch checkout or a plain
         dir holding no checkout; anything else there is refused.
       checkout.py fetch  <PROJECT_DIR> <checkout dir> <task branch> ...
         Forced update of refs/heads/<task branch> in the checkout for each branch, in order, from
         the task checkout at <root>/<task branch>, else its saved commit, else origin/<task branch>.
         HEAD and tree stay.
       checkout.py save   <PROJECT_DIR>
         For another machine to go on from: keeps on origin the commits of this project's task branches
         that no branch there has yet (work with no PR). They go on the one branch code-factory-work
         (recordbranch.py), whose <slug>.json names each branch's newest commit, so no task branch and
         no PR changes. Takes the live rows of this project's TASK-GRAPH.md that have a task checkout,
         except debug/ branches, which are deleted on purpose; uncommitted files are not saved. Does nothing (`off`) unless REPO.md pushState is true, and
         does not contact origin when every commit is there already. Exit 1 when origin cannot be read
         or written, or this machine lost the manager lock (REPO.md globalLock).
       checkout.py remove <PROJECT_DIR> <name or branch>
         Deletes <root>/<name or branch> when it is a task or scratch checkout (no dirty or
         unpushed guard) or a plain dir holding no checkout, then removes parents left empty.
       checkout.py clean  <PROJECT_DIR>
         Reads branch and status of every row of every projects/*/TASK-GRAPH.md and ARCHIVE.md
         (rows with an empty branch skipped), then removes this project's .tmp-<slug>@* dirs
         directly under <root>, then walks <root> and judges each checkout: legacy worktree and
         untagged clone kept; this project's scratch removed, another project's left silently; a
         task checkout (branch = its path under <root>) kept when the branch is under debug/, on
         a live row (status not integrated, superseded, or discarded) of any TASK-GRAPH.md, or on
         no row; removed when it is only on retired or archived rows. Before any removal it also
         prints one `cleanup:` line when the code repo's .git/worktrees holds stale admin dirs
         (no gitdir file, an empty one, or a target that is gone; a dir with a `locked` file is not
         counted), naming the count and `git -C <code repo> worktree prune` to run from a normal
         shell. clean never prunes or writes the code repo.
       checkout.py convert <FACTORY_DIR>
         Turns legacy worktrees under <root> (any checkout whose .git is a file) into task clones,
         in sorted path order. Each is judged by the first matching case: a missing gitdir or no
         parseable gitdir: line is skipped (broken worktree link); a worktree of another repo is
         skipped (other repo); one whose admin dir records a rebase, merge, cherry-pick, or revert is
         skipped (operation in progress); a detached one is deleted with its admin dir, whatever
         it holds, uncommitted files included (an old scratch checkout); one whose HEAD branch is
         not its path under <root> is skipped (branch differs from path); the rest are converted in
         place on that branch, keeping commits and uncommitted files. Skips change nothing and do
         not change the exit code; a rerun prints them again. CODE_FACTORY_MOUNTINFO overrides the
         mount table path (/proc/self/mountinfo) for tests only.
The origin fetch that task, scratch, and fetch make runs under `timeout`: CODE_FACTORY_FETCH_TIMEOUT
seconds (a whole number of at least 1, default 30), then a hard kill 5 seconds later, with
GIT_TERMINAL_PROMPT=0. When that attempt times out (124, or 137 after the hard kill) or git exits
128, and origin's URL is scp-style `git@<host>:<owner>/<repo>` or
`ssh://git@<host>[:<port>]/<owner>/<repo>`, it retries once, bounded the same way, over
`https://<host>/<owner>/<repo>.git` with credentials from `gh auth git-credential`; origin's
configured URL is not changed. Any other status, and any URL with no HTTPS form, is not retried.
When no attempt succeeds, checkout.py warns and uses the code repo's last-fetched origin refs.
Stdout, one line per action: task prints `created|reused|updated <path> <sha>`; scratch prints
`created <path> <sha>`; fetch prints `fetched <branch> <sha>` per branch; save prints
`saved <branch> <sha>` per branch it wrote, else `current` or `off`; remove prints
`removed <path>` or `absent <path>`; clean prints `removed <path>` or `kept <path> (<reason>)`,
reason one of `live row`, `debug branch`, `no graph row`, `legacy worktree`, `no checkout tag`,
`remove failed`, and at most one `cleanup: <text>` line for stale admin dirs (not a kept
reason); convert prints `converted <path> <branch>`, `removed <path>`,
`skipped <path> (<reason>)` with reason one of `other repo`, `broken worktree link`,
`operation in progress`, `branch differs from path`, a `cleanup: <text>` line after a skip other
than `other repo` or when an admin dir cannot be removed, and `normal-shell:` followed by the
command to rerun. Warnings and errors go to stderr prefixed `checkout.py: `.
FACTORY_DIR is realpath <PROJECT_DIR>/../.. and must hold REPO.md. The project slug is the basename
of <PROJECT_DIR>; it must be non-empty and contain no `@`. <root> is $FACTORY_DIR/<worktreeRoot>
(REPO.md; missing or "" means worktrees). A task branch passes `git check-ref-format --branch` and
does not start with `.tmp-`; a scratch name matches ^[A-Za-z0-9][A-Za-z0-9._-]*$.
Only a clone whose own config has code-factory.checkout=task (or =scratch with a non-empty
code-factory.project) is a factory checkout; no subcommand removes any other clone.
Exit codes:
  0 done, including no-ops (`absent`, `reused`, a clean with nothing to do or no <root>, a clean that
    prints the stale-admin-dir `cleanup:` line, convert
    with nothing to convert or only skips); clean exits 0 after a `kept <path> (remove failed)`
  1 git or filesystem failure, no origin remote, a create that lost a race to the path; task at a
    path that is a plain dir, an untagged clone, or a scratch checkout; clean when a graph or
    archive cannot be read (nothing is removed); convert stops at the first worktree it fails to
    convert or remove, and those before it stay done
  2 usage or refused target: wrong arg count, bad name, bad project slug, no REPO.md; a bad
    CODE_FACTORY_FETCH_TIMEOUT given to task, scratch, or fetch (checked before any fetch or clone);
    task path
    inside another checkout or with the path or an ancestor below <root> a file or symlink, or
    <base> equal to <branch>; fetch into a dir that is not a factory checkout or whose HEAD is a
    listed branch; remove of an untagged clone, a plain dir holding a checkout, a non-directory,
    or a path inside another checkout; scratch at a path that is a task checkout, an untagged
    clone, another project's scratch, a plain dir holding a checkout, a file, or a symlink
  3 not found: <base>, <ref>, or a fetched or listed branch resolves nowhere; task without <base>
    for a branch that exists nowhere. For convert: a legacy .git file is a mount point (a sandbox
    mounts it read-only), so it prints `normal-shell:` and the command, before any change
  4 task would lose work: a move over a dirty tree or an untracked file, local-only commits the
    replay guard stops (not all above the previous origin tip), or a rebase of local-only commits
    onto origin/<branch> that conflicted or failed (aborted)
  5 legacy worktree (.git is a file) at the path, or at <root>/<branch> for a branch source
"""
import ctypes
import errno
import glob
import json
import os
import random
import re
import shutil
import signal
import string
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plugin  # noqa: E402

SELF = os.path.realpath(__file__)
PREFIX = "checkout.py: "
USAGE = ("usage: checkout.py task <PROJECT_DIR> <branch> [<base>] | scratch <PROJECT_DIR> <name> <ref> "
         "[<task branch> ...] | fetch <PROJECT_DIR> <checkout dir> <task branch> ... | save <PROJECT_DIR> | remove "
         "<PROJECT_DIR> <name or branch> | clean <PROJECT_DIR> | convert <FACTORY_DIR>")
SCP_URL = re.compile(r"git@([^:/]+):([^/][^:]*)", re.DOTALL)
SSH_URL = re.compile(r"ssh://git@([^:/]+)(?::[0-9]+)?/(.+)", re.DOTALL)
OWNER_REPO = re.compile(r"[^/]+/[^/]+", re.DOTALL)
RETRY_STATUSES = (124, 137, 128)
RETIRED = ("integrated", "superseded", "discarded")
MARKERS = ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD")
REPLAY_CONFIG = ("-c", "rerere.enabled=false", "-c", "rebase.autoStash=false", "-c", "rebase.updateRefs=false",
                 "-c", "rebase.autoSquash=false", "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null",
                 "-c", "core.editor=true")
ORIGIN_REFSPEC = "+refs/heads/*:refs/remotes/origin/*"
WORK_BRANCH = "code-factory-work"
WORK_REF = f"refs/remotes/origin/{WORK_BRANCH}"
RENAME_NOREPLACE = 1
AT_FDCWD = -100


class Ctx:
    slug = ""
    factory = ""
    root = ""
    code = ""
    origin_url = ""
    fetch_limit = "30"
    tmp = ""
    new_path = ""
    code_common = ""


C = Ctx()
_child = None
_signalled = None


# Output.

def out(line):
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def emit_prefixed(text):
    text = text.rstrip("\n")
    if text:
        sys.stderr.write("".join(PREFIX + line + "\n" for line in text.split("\n")))
        sys.stderr.flush()


def die(code, msg):
    emit_prefixed(msg)
    raise SystemExit(code)


def warn(msg):
    emit_prefixed("warn: " + msg)


def fail(cmd):
    """A git or filesystem failure: one `failed:` line naming the call, exit 1."""
    die(1, "failed: " + cmd)


def usage():
    die(2, USAGE)


# Processes. A SIGTERM or SIGINT while a child runs is passed on to it and acted on once it ends, so
# a `timeout` child can stop its own process group; outside a child it ends the script at once.

def _on_signal(signum, frame):
    global _signalled
    _signalled = signum
    child = _child
    if child is not None and child.poll() is None:
        try:
            child.send_signal(signal.SIGTERM)
        except ProcessLookupError:
            pass
        return
    raise SystemExit(128 + signum)


def run(argv, data=None, env=None, stdout=subprocess.PIPE, stderr=subprocess.PIPE):
    """(status, stdout, stderr) of one child; a status below 0 (killed by a signal) reads as 128+n."""
    global _child
    p = None
    try:
        try:
            p = subprocess.Popen(argv, stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
                                 stdout=stdout, stderr=stderr, env=env, text=True, errors="surrogateescape")
        except OSError as e:
            return 127, "", f"{argv[0]}: {e.strerror}\n"
        _child = p
        got_out, got_err = p.communicate(data)
    except BaseException:
        if p is not None and p.poll() is None:
            p.terminate()
            p.wait()
        raise
    finally:
        _child = None
    if _signalled is not None:
        raise SystemExit(128 + _signalled)
    rc = p.returncode
    return (128 - rc if rc < 0 else rc), got_out or "", got_err or ""


def git(*args, data=None):
    return run(["git", *args], data=data)


def call_text(args):
    return "git " + " ".join(args[2:] if args[:1] == ("-C",) else args)


def git_q(*args):
    """git with its output printed prefixed only on failure; True on success."""
    rc, merged, _ = run(["git", *args], stderr=subprocess.STDOUT)
    if rc != 0:
        emit_prefixed(merged)
    return rc == 0


def git_do(*args):
    if not git_q(*args):
        fail(call_text(args))


def git_p(*args, data=None):
    """git with its stderr printed prefixed; (status, stdout)."""
    rc, stdout, stderr = git(*args, data=data)
    emit_prefixed(stderr)
    return rc, stdout


def git_p_do(*args, data=None):
    rc, stdout = git_p(*args, data=data)
    if rc != 0:
        fail(call_text(args))
    return stdout


def quiet(*args):
    """stdout of a git call whose stderr is dropped, trailing newlines stripped; None on failure."""
    rc, stdout, _ = git(*args)
    return stdout.rstrip("\n") if rc == 0 else None


def sha_of(ck, ref):
    return quiet("-C", ck, "rev-parse", "-q", "--verify", ref + "^{commit}")


def sha_must(ck, ref):
    sha = sha_of(ck, ref)
    if sha is None:
        fail(f"git rev-parse -q --verify {ref}^{{commit}}")
    return sha


def rm_rf(path):
    return run(["rm", "-rf", "--", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)[0] == 0


def script(name, *args):
    """(status, stdout, stderr) of a plugin script; 127 when neither form of it exists."""
    try:
        cmd = plugin.script_cmd(name, *args)
    except FileNotFoundError:
        return 127, "", f"no script named {name}\n"
    return run(cmd)


# Context.

def load_context(project_dir):
    trimmed = project_dir.rstrip("/")
    C.slug = os.path.basename(trimmed) if trimmed else ("/" if project_dir else "")
    if not C.slug or "@" in C.slug:
        die(2, f"bad project slug {C.slug}")
    load_factory(project_dir + "/../..")
    load_origin()


def repo_md_value(repo_md, key):
    with open(repo_md, encoding="utf-8", errors="surrogateescape") as f:
        lines = f.read().split("\n")
    for line in lines:
        m = re.match(key + r":\s*([^#]*)", line)
        if m:
            return m.group(1).replace('"', "").replace("'", "").rstrip()
    return ""


def load_factory(path):
    C.factory = os.path.realpath(path)
    repo_md = os.path.join(C.factory, "REPO.md")
    if not os.path.isfile(repo_md):
        die(2, f"no REPO.md in {C.factory}")
    wr = repo_md_value(repo_md, "worktreeRoot") or "worktrees"
    if wr.startswith("/") or "/../" in f"/{wr}/" or "/./" in f"/{wr}/":
        die(2, f"bad worktreeRoot {wr}")
    C.root = f"{C.factory}/{wr}"
    rc, stdout, stderr = script("code-repo", C.factory)
    emit_prefixed(stderr)
    if rc != 0:
        fail(f"code-repo {C.factory}")
    C.code = stdout.rstrip("\n")


def load_origin():
    url = quiet("-C", C.code, "remote", "get-url", "origin")
    if url is None:
        die(1, f"no origin remote in {C.code}")
    C.origin_url = url


def valid_branch(b):
    if b.startswith(".tmp-") or "@{" in b:
        return False
    return quiet("check-ref-format", "--branch", b) == b


def valid_scratch_name(name):
    return re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name, re.ASCII) is not None


def die_legacy(path):
    die(5, f"legacy worktree at {path}; run /code-factory:upgrade, or rerun python3 '{SELF}' convert '{C.factory}'")


# What is on disk.

def project_of(p):
    return quiet(f"--git-dir={p}/.git", "config", "--local", "--get", "code-factory.project") or ""


def kind_of(p):
    """absent, link, file, legacy, task, scratch, untagged, or plain."""
    dot_git = os.path.join(p, ".git")
    if os.path.islink(p):
        return "link"
    if not os.path.exists(p):
        return "absent"
    if not os.path.isdir(p):
        return "file"
    if os.path.islink(dot_git):
        return "untagged"
    if os.path.isfile(dot_git):
        return "legacy"
    if os.path.isdir(dot_git):
        tag = quiet(f"--git-dir={dot_git}", "config", "--local", "--get", "code-factory.checkout") or ""
        if tag == "task":
            return "task"
        return "scratch" if tag == "scratch" and project_of(p) else "untagged"
    return "untagged" if os.path.exists(dot_git) else "plain"


def rel_path(p):
    return p[len(C.root) + 1:] if p.startswith(C.root + "/") else p


def ancestors(rel):
    """Each dir strictly between <root> and <root>/<rel>, outermost first."""
    d = C.root
    for seg in rel.split("/")[:-1]:
        d = f"{d}/{seg}"
        yield d


def blocked_ancestor(rel):
    """The first dir between <root> and the path that is a symlink or not a directory, or None."""
    for d in ancestors(rel):
        if os.path.islink(d) or (os.path.exists(d) and not os.path.isdir(d)):
            return d
    return None


def refuse_inside_checkout(rel):
    for d in ancestors(rel):
        if os.path.lexists(os.path.join(d, ".git")):
            die(2, f"inside checkout {d}")


def walk_checkouts(top):
    """Every checkout (an entry with .git) under a dir, depth-first in name order, skipping symlinks,
    and .tmp-* entries directly under <root>."""
    try:
        names = sorted(os.listdir(top), key=os.fsencode)
    except OSError:
        die(1, f"cannot list {top}")
    found = []
    for name in names:
        e = f"{top}/{name}"
        if os.path.islink(e) or not os.path.isdir(e):
            continue
        if top == C.root and name.startswith(".tmp-"):
            continue
        if os.path.lexists(os.path.join(e, ".git")):
            found.append(e)
        else:
            found += walk_checkouts(e)
    return found


def cleanup_parents(path):
    """rmdir each now-empty parent of a removed path, up to but not including <root>."""
    d = os.path.dirname(path)
    while d.startswith(C.root + "/"):
        try:
            os.rmdir(d)
        except OSError:
            return
        d = os.path.dirname(d)


def remove_path(path):
    """True when the path is gone afterwards (and its empty parents with it)."""
    if not rm_rf(path) or os.path.lexists(path):
        return False
    cleanup_parents(path)
    return True


def refuse_holding_checkouts(path):
    if walk_checkouts(path):
        die(2, f"{path} holds checkouts")


# Temp dirs and the move into place.

def on_exit():
    if C.tmp:
        shutil.rmtree(C.tmp, ignore_errors=True)
        if C.new_path:
            cleanup_parents(C.new_path)


def mkdtemp(prefix):
    """mktemp -d: a new 0700 dir named <prefix> plus six letters or digits."""
    chars = string.ascii_letters + string.digits
    for _ in range(100):
        path = prefix + "".join(random.choice(chars) for _ in range(6))
        try:
            os.mkdir(path, 0o700)
            return path
        except FileExistsError:
            continue
    raise FileExistsError(errno.EEXIST, "no free name", prefix)


def make_tmp(name):
    try:
        os.makedirs(C.root, exist_ok=True)
    except OSError:
        die(1, f"cannot create {C.root}")
    try:
        C.tmp = mkdtemp(f"{C.root}/.tmp-{C.slug}@{name}-")
    except OSError:
        die(1, f"cannot create a tmp dir in {C.root}")


def rename_noreplace(src, dst):
    """Moves src to dst unless dst exists, even as an empty dir (which os.rename would replace)."""
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        renameat2 = libc.renameat2
    except (OSError, AttributeError):
        renameat2 = None
    if renameat2 is not None:
        if renameat2(AT_FDCWD, os.fsencode(src), AT_FDCWD, os.fsencode(dst), RENAME_NOREPLACE) == 0:
            return
        if ctypes.get_errno() not in (errno.ENOSYS, errno.EINVAL):
            return
    if not os.path.lexists(dst):
        try:
            os.rename(src, dst)
        except OSError:
            pass


def move_into_place(path):
    """Moves the tmp dir to the path, refusing to replace anything that appeared there meanwhile."""
    C.new_path = path
    parent = os.path.dirname(path)
    try:
        os.makedirs(parent, exist_ok=True)
    except OSError:
        die(1, f"cannot create {parent}")
    if os.path.lexists(path):
        die(1, f"lost a race: {path} appeared during create")
    rename_noreplace(C.tmp, path)
    if os.path.exists(C.tmp):
        die(1, f"lost a race: {path} appeared during create")
    C.tmp = ""


# Origin fetch.

def check_fetch_limit():
    v = os.environ.get("CODE_FACTORY_FETCH_TIMEOUT") or C.fetch_limit
    if not re.fullmatch(r"[1-9][0-9]*", v):
        die(2, f"CODE_FACTORY_FETCH_TIMEOUT must be a whole number of seconds of at least 1, got '{v}'")
    C.fetch_limit = v


def https_form(url):
    """The https:// form of an scp-style or ssh:// GitHub-style URL (same rule as push.py)."""
    m = SCP_URL.fullmatch(url) or SSH_URL.fullmatch(url)
    if not m:
        return None
    path = m.group(2)
    path = path[:-1] if path.endswith("/") else path
    path = path[:-4] if path.endswith(".git") else path
    if not OWNER_REPO.fullmatch(path):
        return None
    return f"https://{m.group(1)}/{path}.git"


def fetch_attempt(ck, *opts):
    """One bounded fetch of origin; `opts` are git options placed before `fetch`."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    argv = ["timeout", "--kill-after=5", C.fetch_limit, "git", "-C", ck, *opts, "fetch", "-q", "--prune", "origin"]
    return run(argv, env=env, stdout=None, stderr=subprocess.DEVNULL)[0]


def fetch_origin(ck, fallback, strict=True):
    """Fetches origin, retrying once over HTTPS after a timeout or exit 128 on an SSH URL; when that
    fails, takes the code repo's own refs/remotes/origin/* (with `fallback`). False when that take
    fails and not `strict`."""
    rc = fetch_attempt(ck)
    if rc == 0:
        return True
    url = quiet("-C", ck, "config", "--get", "remote.origin.url") or ""
    https_url = https_form(url) if rc in RETRY_STATUSES else None
    if https_url is not None:
        warn(f"fetch from origin failed in {ck} (status {rc}); retrying over HTTPS")
        rc = fetch_attempt(ck, "-c", f"url.{https_url}.insteadOf={url}",
                           "-c", "credential.helper=!gh auth git-credential")
        if rc == 0:
            return True
    warn(f"fetch from origin failed in {ck}; using the last-fetched refs")
    if fallback:
        args = ("-C", ck, "fetch", "-q", C.code, "+refs/remotes/origin/*:refs/remotes/origin/*")
        if not git_q(*args):
            if strict:
                fail(call_text(args))
            return False
    return True


# Clones.

def clone_into_tmp():
    """A local clone of the code repo with no alternates, no local branch, a detached HEAD, origin refs
    from origin, and the clone config table except the code-factory.checkout tag."""
    git_do("clone", "-q", "--no-checkout", "--dissociate", C.code, C.tmp)
    git_do("-C", C.tmp, "update-ref", "--no-deref", "HEAD", "HEAD")
    heads = git_p_do("-C", C.tmp, "for-each-ref", "--format=%(refname:short)", "refs/heads/")
    for ref in heads.splitlines():
        git_do("-C", C.tmp, "branch", "-q", "-D", ref)
    drop_origin_refs(C.tmp)
    set_clone_config(C.tmp)
    fetch_origin(C.tmp, True)


def drop_origin_refs(ck):
    """A clone of the code repo copies its local branches into refs/remotes/origin/*."""
    deletes = git_p_do("-C", ck, "for-each-ref", "--format=delete %(refname)", "refs/remotes/origin/")
    git_p_do("-C", ck, "update-ref", "--no-deref", "--stdin", data=deletes)


def set_clone_config(ck):
    """The clone config table, except the code-factory.checkout tag."""
    git_do("-C", ck, "config", "code-factory.repo", C.code)
    git_do("-C", ck, "config", "remote.origin.url", C.origin_url)
    git_do("-C", ck, "config", "--replace-all", "remote.origin.fetch", ORIGIN_REFSPEC)
    for key in ("user.name", "user.email"):
        value = quiet("-C", C.code, "config", "--get", key)
        if value:
            git_do("-C", ck, "config", key, value)


def saved_ref(ck, b):
    """A ref in the checkout at the commit `save` kept for a branch, or None. None too when that commit
    lacks a commit of origin/<branch>: the branch was pushed or rebased since."""
    text = quiet("-C", ck, "show", f"{WORK_REF}:{C.slug}.json")
    try:
        sha = json.loads(text or "{}")["branches"][b]
    except (ValueError, KeyError, TypeError):
        return None
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40,64}", sha) or sha_of(ck, sha) is None:
        return None
    origin = sha_of(ck, f"refs/remotes/origin/{b}")
    if origin is not None and not is_ancestor(ck, origin, sha):
        return None
    ref = f"refs/code-factory/saved/{b}"
    git_do("-C", ck, "update-ref", ref, sha)
    return ref


def branch_source(ck, b):
    """(repo, ref) to fetch a task branch from: the task checkout at <root>/<branch>, else its saved
    commit, else origin/<branch> in the target; None when the branch resolves nowhere."""
    p = f"{C.root}/{b}"
    if blocked_ancestor(b) is None and kind_of(p) == "task" and sha_of(p, f"refs/heads/{b}") is not None:
        return p, f"refs/heads/{b}"
    saved = saved_ref(ck, b)
    if saved is not None:
        return os.path.realpath(ck), saved
    if sha_of(ck, f"refs/remotes/origin/{b}") is not None:
        return os.path.realpath(ck), f"refs/remotes/origin/{b}"
    return None


def check_source_not_legacy(b):
    if blocked_ancestor(b) is None and kind_of(f"{C.root}/{b}") == "legacy":
        die_legacy(f"{C.root}/{b}")


def fetch_branch(ck, b, src):
    git_do("-C", ck, "fetch", "-q", src[0], f"+{src[1]}:refs/heads/{b}")
    return sha_must(ck, f"refs/heads/{b}")


# Reconcile.

def is_dirty(ck):
    rc, status = git_p("-C", ck, "status", "--porcelain", "--untracked-files=no")
    if rc != 0:
        die(1, f"git status failed in {ck}")
    return status.rstrip("\n") != ""


def untracked_hit(ck, frm, to):
    """The first untracked file in the tree that moving from one commit to another would overwrite."""
    rc, added = git_p("-C", ck, "diff", "-z", "--name-only", "--no-renames", "--diff-filter=A", frm, to)
    if rc != 0:
        die(1, f"git diff failed in {ck}")
    for f in [n for n in added.split("\0") if n]:
        prefix = ""
        for part in f.split("/"):
            prefix = f"{prefix}/{part}" if prefix else part
            full = f"{ck}/{prefix}"
            if os.path.islink(full) or (os.path.exists(full) and not os.path.isdir(full)):
                # A failed ls-files read counts as untracked.
                if git_p("-C", ck, "ls-files", "--", f":(literal){prefix}")[1].rstrip("\n") == "":
                    return prefix
        full = f"{ck}/{f}"
        if not os.path.islink(full) and os.path.isdir(full):
            rc, others = git_p("-C", ck, "ls-files", "--others", "--", f":(literal){f}")
            if rc != 0:
                die(1, f"git ls-files failed in {ck}")
            if others.rstrip("\n"):
                return f
    return None


def is_ancestor(ck, a, b):
    rc, _ = git_p("-C", ck, "merge-base", "--is-ancestor", a, b)
    if rc > 1:
        die(1, f"git merge-base failed in {ck}")
    return rc == 0


def decide_reconcile(ck, b, prev):
    """(action, ahead): none, ff, reset, or replay (diverged with local-only commits), and the
    local-only commit count. <prev> is origin/<branch> as the checkout held it before this call's
    fetch, or empty."""
    local_sha = sha_must(ck, f"refs/heads/{b}")
    remote_sha = sha_of(ck, f"refs/remotes/origin/{b}")
    if remote_sha is None:
        return "none", 0
    if local_sha == remote_sha or is_ancestor(ck, remote_sha, local_sha):
        return "none", 0
    if is_ancestor(ck, local_sha, remote_sha):
        return "ff", 0
    # No commit since the last fetch, so origin's rewrite (a rebase push) replaces nothing local.
    if prev and local_sha == prev:
        return "reset", 0
    rc, cherry = git_p("-C", ck, "cherry", remote_sha, local_sha)
    if rc != 0:
        die(1, f"git cherry failed in {ck}")
    cherry = cherry.rstrip("\n").split("\n")
    ahead = sum(1 for line in cherry if line.startswith("+"))
    if ahead == 0:
        return "reset", 0
    guard_replay(ck, b, prev, local_sha, cherry, remote_sha)
    return "replay", ahead


def guard_replay(ck, b, prev, local_sha, cherry, remote_sha):
    """Exits 4 unless every local-only commit in the cherry output is above <prev>. A squash-merged lower
    branch's commits sit below it, and a rebase would replay them over what origin changed since."""
    stop = f"{b} in {ck}: its local-only commits are not all above the origin tip this checkout last fetched"
    if not prev:
        die(4, f"{stop} (none); not replayed")
    note = ""
    if prev == remote_sha:
        note = (f"; this call's fetch did not move origin/{b} and {b} does not descend from it: its history was "
                "rewritten locally (for example a rebase onto a new base), or origin moved in an earlier call "
                "that fetched the move and stopped before reconciling")
    if not is_ancestor(ck, prev, local_sha):
        die(4, f"{stop} ({prev}){note}; not replayed")
    rc, above = git_p("-C", ck, "rev-list", f"{prev}..{local_sha}")
    if rc != 0:
        die(1, f"git rev-list failed in {ck}")
    above = {line for line in above.split("\n") if line}
    for line in cherry:
        if line.startswith("+ ") and line[2:] not in above:
            die(4, f"{stop} ({prev}); not replayed")


def replay(ck, b):
    """Rebases the checked-out branch onto origin/<branch>. User config that would change a plain
    rebase (rerere resolving a conflict, autostash, moving other branches, signing, hooks) is off."""
    return git_q("-C", ck, *REPLAY_CONFIG, "rebase", "-q", "--no-fork-point", f"refs/remotes/origin/{b}")


def undo_replay(ck, b, local_sha, head_ref, head_sha):
    """Puts the branch, HEAD, and tree back as they were before a failed replay; exit 1 when it cannot."""
    if os.path.exists(f"{ck}/.git/rebase-merge") or os.path.exists(f"{ck}/.git/rebase-apply"):
        if not git_q("-C", ck, "rebase", "--abort"):
            die(1, f"git rebase --abort failed in {ck}; finish it with git -C '{ck}' rebase --abort")
    now = sha_of(ck, f"refs/heads/{b}")
    if now is None:
        die(1, f"no branch {b} in {ck} after an aborted replay")
    if now != local_sha:
        die(1, f"{b} moved to {now} in {ck} after an aborted replay; it was {local_sha}")
    rc, now = git_p("-C", ck, "symbolic-ref", "-q", "HEAD")
    now = now.rstrip("\n")
    if rc != 0:
        die(1, f"HEAD is not on {b} in {ck} after an aborted replay")
    if now != f"refs/heads/{b}":
        die(1, f"HEAD is on {now}, not {b}, in {ck} after an aborted replay")
    if head_ref.startswith("refs/heads/") and head_ref != f"refs/heads/{b}":
        other = head_ref[len("refs/heads/"):]
        if not git_q("-C", ck, "checkout", "-q", other):
            die(1, f"cannot check out {other} again in {ck}")
    elif not head_ref and head_sha:
        if not git_q("-C", ck, "checkout", "-q", "--detach", head_sha):
            die(1, f"cannot detach HEAD at {head_sha} again in {ck}")


def guard_untracked(ck, frm, to):
    hit = untracked_hit(ck, frm, to)
    if hit is not None:
        die(4, f"moving {ck} to {to} would overwrite untracked {hit}")


def head_ref_of(ck):
    """refs/heads/<x> HEAD points at, or what a failed read printed (empty: detached)."""
    return git_p("-C", ck, "symbolic-ref", "-q", "HEAD")[1].rstrip("\n")


def reconcile(ck, b, prev):
    """Checks out <branch> if needed and reconciles it; every refusal happens before the first move."""
    head_ref = head_ref_of(ck)
    head_sha = sha_of(ck, "HEAD") or ""
    local_sha = sha_of(ck, f"refs/heads/{b}")
    if local_sha is None:
        die(1, f"no branch {b} in {ck}")
    action, ahead = decide_reconcile(ck, b, prev)
    on_branch = head_ref == f"refs/heads/{b}"
    if (not on_branch or action != "none") and is_dirty(ck):
        die(4, f"uncommitted changes in {ck}; {b} needs a move")
    if not on_branch and head_sha:
        guard_untracked(ck, head_sha, local_sha)
    if action != "none":
        guard_untracked(ck, local_sha, f"refs/remotes/origin/{b}")
    if not on_branch:
        git_do("-C", ck, "checkout", "-q", b)
    if action == "ff":
        git_do("-C", ck, "merge", "-q", "--ff-only", f"refs/remotes/origin/{b}")
    elif action == "reset":
        git_do("-C", ck, "reset", "-q", "--hard", f"refs/remotes/origin/{b}")
    elif action == "replay" and not replay(ck, b):
        undo_replay(ck, b, local_sha, head_ref, head_sha)
        die(4, f"replaying {ahead} local-only commit(s) of {b} onto origin/{b} conflicted or failed in {ck}; "
               f"aborted, {b} left at {local_sha}")


def take_saved(ck, b):
    """Moves the checked-out branch to the commit another machine saved, when nothing here is lost by it."""
    saved = saved_ref(ck, b)
    if saved is None:
        return
    local_sha = sha_must(ck, f"refs/heads/{b}")
    if is_ancestor(ck, saved, local_sha) or not is_ancestor(ck, local_sha, WORK_REF):
        return
    if is_dirty(ck):
        die(4, f"uncommitted changes in {ck}; {b} needs a move to the commit another machine saved")
    guard_untracked(ck, local_sha, saved)
    git_do("-C", ck, "reset", "-q", "--hard", saved)


def resolve_base(ck, base):
    """The base's sha in a checkout whose origin refs are fresh; exit 3 when it resolves nowhere."""
    if base.startswith("origin/"):
        sha = sha_of(ck, f"refs/remotes/{base}")
        if sha is None:
            die(3, f"no base {base}")
        return sha
    src = branch_source(ck, base)
    if src is None:
        die(3, f"no base {base}")
    return sha_must(*src)


def fetch_base(ck, base):
    if not base or base.startswith("origin/"):
        return
    src = branch_source(ck, base)
    if src is None:
        die(3, f"no base {base}")
    fetch_branch(ck, base, src)


# Subcommands.

def check_task_target(branch, base):
    path = f"{C.root}/{branch}"
    bad = blocked_ancestor(branch)
    if bad is not None:
        die(2, f"not a directory: {bad}")
    if os.path.islink(path) or (os.path.exists(path) and not os.path.isdir(path)):
        die(2, f"not a directory: {path}")
    refuse_inside_checkout(branch)
    if base and not base.startswith("origin/"):
        check_source_not_legacy(base)
    kind = kind_of(path)
    if kind == "legacy":
        die_legacy(path)
    if kind == "plain":
        die(1, f"not a checkout: {path}")
    if kind in ("untagged", "scratch"):
        die(1, f"not a task checkout: {path}")


def cmd_task(args):
    if len(args) not in (2, 3):
        usage()
    load_context(args[0])
    check_fetch_limit()
    branch, base = args[1], (args[2] if len(args) == 3 else "")
    path = f"{C.root}/{branch}"
    if not valid_branch(branch):
        die(2, f"bad branch name {branch}")
    if base and not base.startswith("origin/"):
        if not valid_branch(base):
            die(2, f"bad base {base}")
        if base == branch:
            die(2, f"{branch} cannot be its own base")
    check_task_target(branch, base)

    if kind_of(path) == "task":
        prev = sha_of(path, f"refs/remotes/origin/{branch}") or ""
        fetch_origin(path, False)
        if base:
            resolve_base(path, base)
        reconcile_existing(path, branch, base, prev)
        return

    make_tmp(branch.rsplit("/", 1)[-1])
    clone_into_tmp()
    if sha_of(C.code, f"refs/heads/{branch}") is not None:
        src = "code"
    elif saved_ref(C.tmp, branch) is not None:
        src = "saved"
    elif sha_of(C.tmp, f"refs/remotes/origin/{branch}") is not None:
        src = "origin"
    elif base:
        src = "base"
    else:
        die(3, f"no branch {branch}")
    base_sha = resolve_base(C.tmp, base) if base else ""
    fetch_base(C.tmp, base)
    if src == "code":
        git_do("-C", C.tmp, "fetch", "-q", C.code, f"+refs/heads/{branch}:refs/heads/{branch}")
    elif src == "saved":
        git_do("-C", C.tmp, "update-ref", f"refs/heads/{branch}", f"refs/code-factory/saved/{branch}")
    elif src == "origin":
        git_do("-C", C.tmp, "update-ref", f"refs/heads/{branch}", f"refs/remotes/origin/{branch}")
    else:
        git_do("-C", C.tmp, "update-ref", f"refs/heads/{branch}", base_sha)
    git_do("-C", C.tmp, "symbolic-ref", "HEAD", f"refs/heads/{branch}")
    git_do("-C", C.tmp, "reset", "-q", "--hard")
    reconcile(C.tmp, branch, "")
    git_do("-C", C.tmp, "config", "code-factory.checkout", "task")
    local_sha = sha_must(C.tmp, f"refs/heads/{branch}")
    move_into_place(path)
    out(f"created {path} {local_sha}")


def reconcile_existing(path, branch, base, prev):
    before = sha_of(path, f"refs/heads/{branch}") or ""
    if head_ref_of(path) != f"refs/heads/{branch}":
        reconcile(path, branch, prev)
        fetch_base(path, base)
    else:
        fetch_base(path, base)
        reconcile(path, branch, prev)
    take_saved(path, branch)
    after = sha_must(path, f"refs/heads/{branch}")
    if before != after:
        out(f"updated {path} {after}")
    else:
        if is_dirty(path):
            warn(f"uncommitted changes in {path}")
        out(f"reused {path} {after}")


def cmd_fetch(args):
    if len(args) < 3:
        usage()
    load_context(args[0])
    check_fetch_limit()
    target, branches = args[1], args[2:]
    for b in branches:
        if not valid_branch(b):
            die(2, f"bad branch name {b}")
    if kind_of(target) not in ("task", "scratch"):
        die(2, f"not a checkout: {target}")
    if not os.path.realpath(target).startswith(os.path.realpath(C.root) + "/"):
        die(2, f"not a checkout under {C.root}: {target}")
    head = git_p("-C", target, "symbolic-ref", "-q", "--short", "HEAD")[1].rstrip("\n")
    for b in branches:
        if b == head:
            die(2, f"{b} is checked out in {target}")
    for b in branches:
        check_source_not_legacy(b)
    fetch_origin(target, False)
    for b in branches:
        src = branch_source(target, b)
        if src is None:
            die(3, f"no branch {b}")
        out(f"fetched {b} {fetch_branch(target, b, src)}")


def unsaved_branches(live):
    """(branch, checkout, tip) of this project's live branches whose tip no branch on origin holds."""
    found = []
    for b in sorted(live):
        ck = f"{C.root}/{b}"
        if b.startswith("debug/") or not valid_branch(b) or blocked_ancestor(b) is not None or kind_of(ck) != "task":
            continue
        tip = sha_of(ck, f"refs/heads/{b}")
        if tip is None:
            continue
        holders = git_p_do("-C", ck, "for-each-ref", "--format=%(refname)", "--contains", tip,
                           "refs/remotes/origin/")
        if not [ref for ref in holders.split() if ref != WORK_REF]:
            found.append((b, ck, tip))
    return found


def cmd_save(args):
    if len(args) != 1:
        usage()
    load_context(args[0])
    if repo_md_value(f"{C.factory}/REPO.md", "pushState") != "true":
        out("off")
        return
    live = read_rows(C.slug)[0]
    unsaved = unsaved_branches(live)
    if not unsaved:
        out("current")
        return
    why = plugin.lock_lost(args[0])
    if why:
        die(1, f"not saved: {why}")
    import recordbranch  # here, so a copy of this script without it still does the rest
    wrote = False
    for b, ck, tip in unsaved:
        def decide(record, b=b, tip=tip):
            old = record["branches"] if record else {}
            if old.get(b) == tip:
                return None
            return {"branches": {**{k: v for k, v in old.items() if k in live}, b: tip}}
        try:
            branch = recordbranch.Branch(ck, WORK_BRANCH, lambda r: {"branches": dict(r["branches"])})
            new = branch.change(C.slug, decide, lambda record, b=b: f"save {b}", tip)
        except recordbranch.Unknown as e:
            die(1, f"not saved: {b}: {e}")
        if new is not None:
            wrote = True
            out(f"saved {b} {tip}")
    if not wrote:
        out("current")


def cmd_remove(args):
    if len(args) != 2:
        usage()
    load_context(args[0])
    name = args[1]
    path = f"{C.root}/{name}"
    if not (valid_branch(name) or valid_scratch_name(name)):
        die(2, f"bad name {name}")
    bad = blocked_ancestor(name)
    if bad is not None:
        die(2, f"not a directory: {bad}")
    refuse_inside_checkout(name)
    kind = kind_of(path)
    if kind == "absent":
        out(f"absent {path}")
        return
    if kind in ("link", "file"):
        die(2, f"not a directory: {path}")
    if kind == "legacy":
        die_legacy(path)
    if kind == "untagged":
        die(2, f"untagged clone {path}")
    if kind == "plain":
        refuse_holding_checkouts(path)
    if not remove_path(path):
        die(1, f"could not remove {path}")
    out(f"removed {path}")


def clear_scratch_path(path):
    """Judges an existing <root>/<name> before any change; removes it only when it is a leftover this
    project owns."""
    kind = kind_of(path)
    if kind == "absent":
        return
    if kind in ("link", "file"):
        die(2, f"not a directory: {path}")
    if kind == "legacy":
        die_legacy(path)
    if kind == "task":
        die(2, f"task checkout at {path}")
    if kind == "untagged":
        die(2, f"untagged clone {path}")
    if kind == "scratch":
        project = project_of(path)
        if project != C.slug:
            die(2, f"scratch checkout of project {project} at {path}")
    if kind == "plain":
        refuse_holding_checkouts(path)
    if not remove_path(path):
        die(1, f"could not remove {path}")


def resolve_ref(ck, ref, branches):
    if ref.startswith("origin/"):
        return sha_of(ck, f"refs/remotes/{ref}")
    if ref in branches:
        return sha_of(ck, f"refs/heads/{ref}")
    return sha_of(ck, ref)


def cmd_scratch(args):
    if len(args) < 3:
        usage()
    load_context(args[0])
    check_fetch_limit()
    name, ref, branches = args[1], args[2], args[3:]
    path = f"{C.root}/{name}"
    if not valid_scratch_name(name):
        die(2, f"bad scratch name {name}")
    if not ref or ref.startswith("-"):
        die(2, f"bad ref {ref}")
    for b in branches:
        if not valid_branch(b):
            die(2, f"bad branch name {b}")
    for b in branches:
        check_source_not_legacy(b)
    clear_scratch_path(path)

    make_tmp(name)
    clone_into_tmp()
    for b in branches:
        src = branch_source(C.tmp, b)
        if src is None:
            die(3, f"no branch {b}")
        fetch_branch(C.tmp, b, src)
    sha = resolve_ref(C.tmp, ref, branches)
    if sha is None:
        die(3, f"no ref {ref}")
    git_do("-C", C.tmp, "update-ref", "--no-deref", "HEAD", sha)
    git_do("-C", C.tmp, "reset", "-q", "--hard")
    git_do("-C", C.tmp, "config", "code-factory.checkout", "scratch")
    git_do("-C", C.tmp, "config", "code-factory.project", C.slug)
    move_into_place(path)
    out(f"created {path} {sha}")


def read_rows(slug=None):
    """(live, retired) branches of the graph rows of one project, or of every project; exit 1 when any graph or archive cannot
    be read, so a missed live row never lets a checkout be removed."""
    live, retired = set(), set()
    projects = glob.escape(C.factory) + f"/projects/{glob.escape(slug) if slug else '*'}/"
    files = sorted(glob.glob(projects + "TASK-GRAPH.md")) + sorted(glob.glob(projects + "ARCHIVE.md"))
    for f in files:
        rc, rows, _ = script("graph", f, "list", "branch", "status")
        if rc != 0:
            die(1, f"cannot read rows of {f}")
        for line in rows.split("\n"):
            fields = line.split("\t", 2)
            if len(fields) < 3 or not fields[1]:
                continue
            b, status = fields[1], fields[2]
            if os.path.basename(f) == "ARCHIVE.md" or status in RETIRED:
                retired.add(b)
            else:
                live.add(b)
    return live, retired


def clean_remove(path):
    out(f"removed {path}" if remove_path(path) else f"kept {path} (remove failed)")


def judge_checkout(path, live, retired):
    kind = kind_of(path)
    if kind == "legacy":
        out(f"kept {path} (legacy worktree)")
    elif kind == "scratch":
        if project_of(path) == C.slug:
            clean_remove(path)
    elif kind == "task":
        b = rel_path(path)
        if b.startswith("debug/"):
            out(f"kept {path} (debug branch)")
        elif b in live:
            out(f"kept {path} (live row)")
        elif b in retired:
            clean_remove(path)
        else:
            out(f"kept {path} (no graph row)")
    else:
        out(f"kept {path} (no checkout tag)")


def first_line(path):
    """The file's first line without its newline; empty when it cannot be read."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return ""
    return os.fsdecode(data.split(b"\n", 1)[0])


def report_stale_admin_dirs():
    """Prints one cleanup: line when the code repo holds admin dirs `git worktree prune` would remove
    (no gitdir, an empty one, or a target that is gone; a locked dir is skipped). Never writes the repo."""
    rc, common = git_p("-C", C.code, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if rc != 0:
        die(1, f"cannot read the git dir of {C.code}")
    common = common.rstrip("\n")
    stale = 0
    for admin in sorted(glob.glob(glob.escape(common) + "/worktrees/*/")):
        admin = admin.rstrip("/")
        if not os.path.isdir(admin) or os.path.exists(f"{admin}/locked"):
            continue
        line = first_line(f"{admin}/gitdir") if os.path.isfile(f"{admin}/gitdir") else ""
        if line and not line.startswith("/"):
            line = f"{admin}/{line}"
        if not line or not os.path.exists(line):
            stale += 1
    if stale:
        out(f"cleanup: {stale} stale worktree admin dir(s) in {common}/worktrees; from a normal shell run: "
            f"git -C '{C.code}' worktree prune")


def cmd_clean(args):
    if len(args) != 1:
        usage()
    load_context(args[0])
    live, retired = read_rows()
    report_stale_admin_dirs()
    if not os.path.isdir(C.root) or os.path.islink(C.root):
        return
    for e in sorted(glob.glob(glob.escape(C.root) + "/.tmp-*")):
        name = e.rsplit("/.tmp-", 1)[1]
        if "@" in name and name.split("@", 1)[0] == C.slug:
            clean_remove(e)
    for e in walk_checkouts(C.root):
        judge_checkout(e, live, retired)


# Convert.

def mount_points():
    """Mount points from the mount table: field 5, with \\040 for a space."""
    table = os.environ.get("CODE_FACTORY_MOUNTINFO") or "/proc/self/mountinfo"
    try:
        if not os.access(table, os.R_OK):
            raise OSError(table)
        with open(table, encoding="utf-8", errors="surrogateescape") as f:
            lines = f.read().split("\n")
    except OSError:
        warn(f"cannot read mount table {table}; assuming no .git file is a mount point")
        return set()
    points = set()
    for line in lines:
        fields = line.split()
        if len(fields) >= 5:
            points.add(fields[4].replace("\\040", " "))
    return points


def classify_legacy(p):
    """(verdict, admin dir, HEAD branch) of one legacy worktree; verdict is broken, other, operation,
    detached, differs, or branch, and the dir and branch are empty when unknown."""
    gitdir = ""
    try:
        with open(f"{p}/.git", encoding="utf-8", errors="surrogateescape") as f:
            for line in f.read().split("\n"):
                if line.startswith("gitdir: "):
                    gitdir = line[len("gitdir: "):]
                    break
    except OSError:
        pass
    if gitdir and not gitdir.startswith("/"):
        gitdir = f"{p}/{gitdir}"
    common = quiet("-C", p, "rev-parse", "--path-format=absolute", "--git-common-dir") \
        if gitdir and os.path.isdir(gitdir) else None
    if common is None:
        return "broken", "", ""
    gitdir, common = os.path.realpath(gitdir), os.path.realpath(common)
    if common != C.code_common:
        return "other", "", ""
    # Anything but <common>/worktrees/<name> (a gitdir: line naming the main .git) is never removed.
    if os.path.dirname(gitdir) != f"{common}/worktrees":
        return "broken", "", ""
    admin = gitdir
    if any(os.path.exists(f"{admin}/{m}") for m in MARKERS):
        return "operation", admin, ""
    head = first_line(f"{admin}/HEAD")
    if re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", head):
        return "detached", admin, ""
    if head.startswith("ref: refs/heads/") and len(head) > len("ref: refs/heads/"):
        branch = head[len("ref: refs/heads/"):]
        rel = rel_path(p)
        return ("branch" if branch == rel else "differs"), admin, branch
    return "broken", admin, ""


def remove_admin_dir(admin):
    if not rm_rf(admin) or os.path.exists(admin):
        out(f"cleanup: rm -rf '{admin}'")


def convert_worktree(p, b, admin):
    """Builds a single-branch clone in a tmp dir inside the worktree, leaving the .git file alone, then
    swaps the .git file for the clone's .git dir, restoring the file if the move fails."""
    for left in sorted(glob.glob(glob.escape(p) + "/.cf-convert.*")):
        if os.path.lexists(left) and not rm_rf(left):
            die(1, f"cannot remove leftover {left}")
    try:
        C.tmp = mkdtemp(f"{p}/.cf-convert.")
    except OSError:
        die(1, f"cannot create a tmp dir in {p}")
    clone = f"{C.tmp}/clone"
    if not git_q("clone", "-q", "--no-checkout", "--single-branch", "-b", b, C.code, clone):
        die(1, f"cannot clone {b} from {C.code} for {p}")
    git_do("-C", clone, "config", "--replace-all", "remote.origin.fetch", ORIGIN_REFSPEC)
    drop_origin_refs(clone)
    set_clone_config(clone)
    git("-C", clone, "config", "--remove-section", f"branch.{b}")
    git_do("-C", clone, "config", "code-factory.checkout", "task")

    with open(f"{p}/.git", encoding="utf-8", errors="surrogateescape") as f:
        orig = f.read().rstrip("\n")
    if run(["rm", "-f", "--", f"{p}/.git"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)[0] != 0:
        die(1, f"cannot remove {p}/.git")
    moved = run(["mv", "-T", "--", f"{clone}/.git", f"{p}/.git"], stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL)[0] == 0
    if not moved:
        with open(f"{p}/.git", "w", encoding="utf-8", errors="surrogateescape") as f:
            f.write(orig + "\n")
        die(1, f"cannot move the new .git into {p}; restored its .git file")
    if not rm_rf(C.tmp):
        fail(f"rm -rf -- {C.tmp}")
    C.tmp = ""
    if not git_q("-C", p, "reset", "-q"):
        die(1, f"git reset failed in {p}; its .git is now a clone, run git -C '{p}' reset")

    if not fetch_origin(p, True, strict=False):
        warn(f"no origin refs fetched into {p}")
    remove_admin_dir(admin)
    out(f"converted {p} {b}")


def convert_one(p, rerun):
    verdict, admin, head_branch = classify_legacy(p)
    if verdict == "broken":
        out(f"skipped {p} (broken worktree link)")
        out(f"cleanup: {p} is a broken worktree; move its files out and delete it")
    elif verdict == "other":
        out(f"skipped {p} (other repo)")
    elif verdict == "operation":
        out(f"skipped {p} (operation in progress)")
        out(f"cleanup: {p} has a git operation in progress; finish or abort it, then run {rerun}")
    elif verdict == "differs":
        want = rel_path(p)
        out(f"skipped {p} (branch differs from path)")
        out(f"cleanup: {p} is on branch {head_branch}, not {want}; switch it to {want} or move its work out "
            f"and delete it, then run {rerun}")
    elif verdict == "detached":
        rm_rf(p)
        if os.path.exists(p):
            die(1, f"could not remove {p}")
        remove_admin_dir(admin)
        out(f"removed {p}")
    else:
        convert_worktree(p, head_branch, admin)


def cmd_convert(args):
    if len(args) != 1:
        usage()
    load_factory(args[0])
    if not os.path.isdir(C.root):
        return
    found = sorted(walk_checkouts(C.root), key=os.fsencode)
    legacy = [p for p in found if os.path.isfile(f"{p}/.git") and not os.path.islink(f"{p}/.git")]
    if not legacy:
        return
    rerun = f"python3 '{SELF}' convert '{C.factory}'"
    mounts = mount_points()
    for p in legacy:
        if f"{p}/.git" in mounts:
            out(f"normal-shell: the sandbox mounts {p}/.git read-only; run from a shell outside Claude Code:")
            out(f"  {rerun}")
            raise SystemExit(3)
    load_origin()
    rc, common = git_p("-C", C.code, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if rc != 0:
        die(1, f"cannot read the git dir of {C.code}")
    C.code_common = os.path.realpath(common.rstrip("\n"))
    for p in legacy:
        convert_one(p, rerun)


COMMANDS = {"task": cmd_task, "scratch": cmd_scratch, "fetch": cmd_fetch, "save": cmd_save, "remove": cmd_remove,
            "clean": cmd_clean, "convert": cmd_convert}


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="surrogateescape")
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        os.environ.pop(var, None)
    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, _on_signal)
    try:
        if not argv or argv[0] not in COMMANDS:
            usage()
        COMMANDS[argv[0]](argv[1:])
        return 0
    except OSError as e:
        emit_prefixed(f"failed: {e}")
        return 1
    finally:
        for signum in (signal.SIGTERM, signal.SIGINT):
            signal.signal(signum, signal.SIG_IGN)
        on_exit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
