import glob
import importlib.util
import json
import os
import subprocess
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_checks = []


def scenario(name):
    return _register("Scenario: " + name)


def check(name):
    return _register(name)


def _register(label):
    def deco(fn):
        _checks.append((label, fn))
        return fn
    return deco


def contract_path():
    return os.environ.get("CONTRACT") or os.path.join(ROOT, "contract.yml")


def load_contract():
    path = contract_path()
    assert os.path.isfile(path), "contract.yml not found at " + path
    with open(path) as f:
        return yaml.safe_load(f)


def _gh(args):
    r = subprocess.run(["gh"] + args, capture_output=True, text=True)
    assert r.returncode == 0, "gh " + " ".join(args[:2]) + " failed: " + r.stderr.strip()
    return json.loads(r.stdout)


def gh_graphql(query, **variables):
    args = ["api", "graphql", "-f", "query=" + query]
    for k, v in variables.items():
        args += ["-F", "%s=%s" % (k, v)]
    return _gh(args)


def gh_rest(path):
    return _gh(["api", path])


def run(patterns):
    for pattern in patterns:
        for path in sorted(glob.glob(os.path.join(ROOT, "checks", pattern))):
            spec = importlib.util.spec_from_file_location(
                os.path.basename(path)[:-3], path)
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
    failed = 0
    for label, fn in _checks:
        try:
            fn()
            print("ok - " + label)
        except Exception as e:
            failed += 1
            print("FAIL - %s: %s" % (label, e or type(e).__name__))
    if not _checks:
        print("FAIL - no checks: no check module matched " + ", ".join(patterns))
        return 1
    return 1 if failed else 0
