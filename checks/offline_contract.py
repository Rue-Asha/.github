import subprocess

from lib import ROOT, scenario


@scenario("Specs validate strictly")
def specs_validate():
    r = subprocess.run(["openspec", "validate", "--all", "--strict"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, (r.stdout + r.stderr).strip()
import os
import re

from lib import load_contract

STATUS = ["Inbox", "Ready", "Planning", "Plan review", "Approved", "In development",
          "In review", "Changes requested", "Blocked", "Done"]
REPOS_IN = ["Life-Manager", "Creative-Archive", "Notes-Archive", "Rues-Arcade",
            "Rues-Cooking-Hub", "Design-System", "dap-sync", "Homelab-Managment",
            "ci", "Rue-Asha.github.io", ".github"]
REPOS_OUT = ["work-dotfiles", "rue-dotfiles", "Rue-Asha"]


def _status():
    return load_contract()["status"]


@scenario("Renaming a Status option fails proof")
def status_options_pinned():
    options = _status()["options"]
    for i, want in enumerate(STATUS):
        got = options[i] if i < len(options) else None
        assert got == want, "Status option %d is %r, expected %r" % (i + 1, got, want)
    assert len(options) == len(STATUS), "extra Status options: %s" % options[len(STATUS):]


@scenario("Status kinds are pinned in the contract")
def status_kinds():
    s = _status()
    assert s["queue"] == ["Ready", "Approved", "Changes requested"], "queue is %s" % s["queue"]
    assert s["claim"] == ["Planning", "In development"], "claim is %s" % s["claim"]
    assert s["handback"] == ["Plan review", "In review", "Blocked"], "handback is %s" % s["handback"]
    assert s["initial"] == "Inbox", "initial is %s" % s["initial"]
    assert s["terminal"] == "Done", "terminal is %s" % s["terminal"]
    kinds = s["queue"] + s["claim"] + s["handback"] + [s["initial"], s["terminal"]]
    for o in STATUS:
        assert kinds.count(o) == 1, "%s belongs to %d kinds" % (o, kinds.count(o))
    assert len(kinds) == len(STATUS), "kinds hold options outside the ten"


@scenario("Next claim state by Track is pinned in the contract")
def next_claim():
    n = _status()["next_claim"]
    assert n["Ready"] == {"feature": "Planning", "default": "In development"}, "Ready maps to %s" % n["Ready"]
    assert n["Approved"] == "In development", "Approved maps to %s" % n["Approved"]
    assert n["Changes requested"] == "In development", "Changes requested maps to %s" % n["Changes requested"]
    assert len(n) == 3, "next_claim has extra keys: %s" % list(n)


@scenario("No release or deploy option")
def no_release_option():
    for o in _status()["options"]:
        assert not re.search(r"releas|deploy|appl(y|ied)|ship", o, re.I), "%s names a release or deploy step" % o


@scenario("Repo lists are pinned in the contract")
def repo_lists():
    r = load_contract()["repos"]
    assert r["in"] == REPOS_IN, "repos.in is %s" % r["in"]
    assert r["out"] == REPOS_OUT, "repos.out is %s" % r["out"]
    assert not set(r["in"]) & set(r["out"]), "repo in both lists: %s" % (set(r["in"]) & set(r["out"]))


@scenario("Ideas view is pinned in the contract")
def ideas_view():
    views = load_contract()["views"]
    want = {"name": "Ideas", "layout": "TABLE_LAYOUT", "filter": "is:issue label:idea -status:Done"}
    assert len(views) == 3 and views[2] == want, "views[2] is %s of %d views, expected %s" % (
        views[2] if len(views) > 2 else None, len(views), want)
    assert [v["name"] for v in views[:2]] == ["Board", "My desk"], "views[:2] are %s, expected Board, My desk" % [v["name"] for v in views[:2]]
    assert [v["name"] for v in views].count("Ideas") == 1, "Ideas appears more than once in views"


@scenario("Parent rule is pinned in the contract")
def parent_rule():
    got = load_contract()["automation"].get("claim_parents")
    assert got is False, "automation.claim_parents is %r, expected false" % got


@scenario("Automation write set is pinned in the contract")
def automation_writes():
    w = load_contract()["automation"]["writes"]
    assert w == ["Planning", "In development", "Plan review", "In review", "Blocked"], "writes is %s" % w
    assert "Done" not in w and not set(w) & {"Ready", "Approved", "Changes requested"}, "writes holds a queue state or Done"


@scenario("Branch, change and PR body derive from the issue")
def conventions_render():
    c = load_contract()["conventions"]
    v = {"nr": "12", "slug": "quick-add"}
    assert c["branch"].format(**v) == "agent/12-quick-add", "branch renders %s" % c["branch"].format(**v)
    assert c["change"].format(**v) == "12-quick-add", "change renders %s" % c["change"].format(**v)
    assert c["pr_body_prefix"].format(**v) == "Closes #12", "PR body prefix renders %s" % c["pr_body_prefix"].format(**v)


@scenario("Blocked comment shape is pinned in the contract")
def blocked_shape():
    b = load_contract()["conventions"]["blocked_comment"]
    assert b == ["### Blocked", "Needs:", "Tried:"], "blocked_comment is %s" % b


@scenario("Every Status option in contract.yml appears in the lifecycle spec")
def options_in_lifecycle_spec():
    spec = os.path.join(ROOT, "openspec", "specs", "ticket-lifecycle", "spec.md")
    if not os.path.isfile(spec):
        spec = os.path.join(ROOT, "openspec", "changes", "ticket-system", "specs",
                            "ticket-lifecycle", "spec.md")
    with open(spec) as f:
        text = f.read()
    options = load_contract()["status"]["options"]
    for o in options:
        assert "`%s`" % o in text, "%s is not named in %s" % (o, spec)
    kinds = "queue|claim|initial|handback|terminal"
    named = re.findall(r"^\| (?:%s) \| `([^`]+)`" % kinds, text, re.M)
    for o in named:
        assert o in options, "spec names Status option %s that contract.yml lacks" % o
