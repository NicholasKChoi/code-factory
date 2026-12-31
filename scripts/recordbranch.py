"""Small JSON records kept on a branch of the code repo's origin, where every machine sees them. Used by
global-lock.py (who has a project) and checkout.py save (commits of task branches with no PR yet).
Import only; stdlib only.

The branch holds one file per record, <name>.json. Each change is a commit on top of the branch tip that was
read, pushed without force, so when two machines write at once origin rejects one, and that one reads again
(TRIES times in all). The branch is never deleted or rewritten, which a cloud session may not do. Its commits
have a fixed author and `[skip ci]`. The files, index, and local branches of the checkout used are not touched.

Each git call is ended after CODE_FACTORY_PUSH_TIMEOUT seconds (default 30), and one that fails over SSH is
tried once over HTTPS, as push.py does.
"""
import json
import os
import subprocess
import time

import plugin
import push

TRIES = 5
WHO = {"%s_%s" % (role, key): value for role in ("GIT_AUTHOR", "GIT_COMMITTER")
       for key, value in (("NAME", "code-factory"), ("EMAIL", "code-factory@users.noreply.github.com"))}


class Unknown(Exception):
    """The records cannot be read or changed."""


def last_line(text):
    return next((line.strip() for line in reversed(text.splitlines()) if line.strip()), "no message")


class Branch:
    """The branch on origin, read and written through a checkout's object store. parse(record) returns the
    record to use; its ValueError, KeyError, or TypeError means the record is unreadable."""

    def __init__(self, repo, branch, parse=dict):
        self.repo, self.branch, self.parse = repo, branch, parse
        self.ref = "refs/heads/" + branch
        self.limit = os.environ.get("CODE_FACTORY_PUSH_TIMEOUT") or "30"

    def git(self, *args, text=None):
        done = subprocess.run(["git", "-C", self.repo, *args], input=text, capture_output=True, text=True,
                              env={**os.environ, **WHO})
        if done.returncode:
            raise Unknown("git %s: %s" % (args[0], last_line(done.stderr)))
        return done.stdout.strip()

    def remote(self, *args):
        """A git call that reads origin."""
        url = push.origin_url(self.repo)
        https = push.https_form(url)
        forms = [[]] + ([["-c", "url.%s.insteadOf=%s" % (https, url), "-c", "credential.helper=!gh auth git-credential"]]
                        if https else [])
        why = ""
        for form in forms:
            done = subprocess.run(["timeout", "--kill-after=5", self.limit, "git", "-C", self.repo, *form, *args],
                                  capture_output=True, text=True, stdin=subprocess.DEVNULL)
            if done.returncode == 0:
                return done.stdout
            why = why or ("no answer in %s seconds" % self.limit if done.returncode in (124, 137, -9)
                          else last_line(done.stderr))
        raise Unknown("cannot read origin: " + why)

    def tip(self):
        """The branch's commit on origin, its objects fetched; "" when there is no branch."""
        out = self.remote("ls-remote", "origin", self.ref).split()
        if not out:
            return ""
        have = subprocess.run(["git", "-C", self.repo, "cat-file", "-e", out[0] + "^{commit}"], capture_output=True)
        if have.returncode:
            # Into no local ref: two managers in one checkout would fail on each other's update of it.
            self.remote("fetch", "-q", "--no-tags", "--no-write-fetch-head", "--refmap=", "origin", self.ref)
        return out[0]

    def records(self, tip):
        """{name: record} at commit `tip`."""
        out = {}
        for line in self.git("ls-tree", tip).splitlines() if tip else []:
            meta, path = line.split("\t", 1)
            if path.endswith(".json"):
                try:
                    record = self.parse(json.loads(self.git("cat-file", "blob", meta.split()[2])))
                except (ValueError, KeyError, TypeError):
                    raise Unknown("the record %s on %s is unreadable" % (path, self.branch))
                out[path[:-len(".json")]] = record
        return out

    def write(self, tip, name, record, note, keep):
        """Pushes one changed record on top of `tip`; origin's answer when it refuses, else None."""
        blob = self.git("hash-object", "-w", "--stdin", text=json.dumps(record, sort_keys=True) + "\n")
        path = name + ".json"
        kept = [line for line in (self.git("ls-tree", tip).splitlines() if tip else [])
                if line.split("\t", 1)[1] != path]
        tree = self.git("mktree", text="\n".join(kept + ["100644 blob %s\t%s" % (blob, path)]) + "\n")
        parents = [arg for sha in (tip, keep) if sha for arg in ("-p", sha)]
        commit = self.git("commit-tree", tree, *parents, "-m", "%s: %s [skip ci]" % (name, note(record)))
        done = subprocess.run(plugin.script_cmd("push", self.repo, "-q", "--no-verify", "%s:%s" % (commit, self.ref)),
                              capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if done.returncode == 0:
            return None
        if done.returncode != 1:
            raise Unknown("cannot push to origin: " + last_line(done.stderr))
        refused = [line for line in done.stderr.splitlines() if "rejected" in line]
        return refused[-1].strip() if refused else last_line(done.stderr)

    def change(self, name, decide, note, keep=""):
        """Pushes the record decide(current record or None) returns; None: nothing to push. Reads again when
        origin refuses it. note(record) ends the commit subject. `keep` is a commit of the checkout that the
        branch then holds too, as a second parent. Returns the record pushed."""
        refused = ""
        for left in reversed(range(TRIES)):
            tip = self.tip()
            new = decide(self.records(tip).get(name))
            if new is None:
                return None
            refused = self.write(tip, name, new, note, keep)
            if refused is None:
                return new
            if left:
                time.sleep(0.5)
        raise Unknown("origin refused the update %d times: %s" % (TRIES, refused))
