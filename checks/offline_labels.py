import os
import stat
import subprocess
import tempfile

import yaml

from lib import ROOT, load_contract, scenario

SCRIPT = os.path.join(ROOT, "bin", "create-labels")


def _dry_run(env=None):
    r = subprocess.run([SCRIPT, "--dry-run"], capture_output=True, text=True,
                       env=dict(os.environ, **(env or {})))
    assert r.returncode == 0, "bin/create-labels --dry-run exits %d: %s" % (r.returncode, (r.stdout + r.stderr).strip())
    return r.stdout.splitlines()


def _lines(owner, label, repos):
    return ["gh label create %s --repo %s/%s --force" % (label, owner, r) for r in repos]


@scenario("Label script dry run lists one command per in-scope repo")
def dry_run_lists_repos():
    c = load_contract()
    got = _dry_run()
    want = _lines("Rue-Asha", "idea", c["repos"]["in"])
    assert len(want) == 11, "repos.in holds %d repos, expected 11" % len(want)
    assert got == want, "dry run printed %s, expected %s" % (got, want)


@scenario("Label script reads the repo list from the contract")
def dry_run_reads_contract():
    c = load_contract()
    c["repos"]["in"] = ["alpha", "beta"]
    c["owner"] = "Other-Owner"
    c["forms"]["idea"]["label"] = "spark"
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "contract.yml")
        with open(path, "w") as f:
            yaml.safe_dump(c, f)
        got = _dry_run({"CONTRACT": path})
    want = _lines("Other-Owner", "spark", ["alpha", "beta"])
    assert got == want, "dry run printed %s, expected %s" % (got, want)


@scenario("Label script dry run calls no gh")
def dry_run_calls_no_gh():
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "calls.log")
        stub = os.path.join(d, "gh")
        with open(stub, "w") as f:
            f.write('#!/bin/sh\necho "$@" >> "%s"\n' % log)
        os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
        _dry_run({"PATH": d + os.pathsep + os.environ["PATH"]})
        called = open(log).read() if os.path.exists(log) else ""
        assert called == "", "dry run called gh: %s" % called.strip()
