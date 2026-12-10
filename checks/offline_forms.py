import os

import yaml

from lib import ROOT, load_contract, scenario

DIR = os.path.join(ROOT, ".github", "ISSUE_TEMPLATE")
HEADINGS = ["Why", "Description", "Outcome", "Scope", "Acceptance", "Steps to reproduce", "Open questions"]
FORMS = ["idea", "fix", "change"]


def _load(name):
    path = os.path.join(DIR, name + ".yml")
    assert os.path.isfile(path), "%s is missing" % os.path.relpath(path, ROOT)
    with open(path) as f:
        return yaml.safe_load(f)


def _textareas(form):
    return [f for f in form.get("body") or [] if f.get("type") == "textarea"]


def _required(name):
    return [f["attributes"]["label"] for f in _textareas(_load(name))
            if (f.get("validations") or {}).get("required") is True]


@scenario("Every form renders the seven headings in order")
def headings_in_order():
    assert load_contract()["headings"] == HEADINGS, "contract headings are %s" % load_contract()["headings"]
    for name in FORMS:
        labels = [f["attributes"]["label"] for f in _textareas(_load(name))]
        assert labels == HEADINGS, "%s.yml labels are %s" % (name, labels)


@scenario("Idea form requires only Why")
def idea_required():
    assert _required("idea") == ["Why"], "idea.yml requires %s" % _required("idea")


@scenario("Fix form requires Why, Description, Steps to reproduce and Acceptance")
def fix_required():
    got = _required("fix")
    assert sorted(got) == sorted(["Why", "Description", "Steps to reproduce", "Acceptance"]), "fix.yml requires %s" % got


@scenario("Change form requires Why, Description, Outcome, Scope and Acceptance")
def change_required():
    got = _required("change")
    assert sorted(got) == sorted(["Why", "Description", "Outcome", "Scope", "Acceptance"]), "change.yml requires %s" % got


@scenario("Forms follow the issue-form syntax")
def issue_form_syntax():
    forms = load_contract()["forms"]
    for name in FORMS:
        form = _load(name)
        for key in ("name", "description"):
            assert isinstance(form.get(key), str) and form[key].strip(), "%s.yml has no %s" % (name, key)
        assert form["name"] == forms[name]["name"], "%s.yml name is %r, contract says %r" % (name, form["name"], forms[name]["name"])
        body = form.get("body")
        assert isinstance(body, list) and body, "%s.yml has no body" % name
        ids = []
        for field in body:
            assert field.get("type") in ("markdown", "textarea"), "%s.yml has field type %r" % (name, field.get("type"))
            attrs = field.get("attributes") or {}
            if field["type"] == "textarea":
                assert isinstance(field.get("id"), str) and field["id"], "%s.yml has a textarea without id" % name
                assert isinstance(attrs.get("label"), str) and attrs["label"].strip(), "%s.yml field %s has no label" % (name, field["id"])
                ids.append(field["id"])
            else:
                assert isinstance(attrs.get("value"), str) and attrs["value"].strip(), "%s.yml has a markdown field without value" % name
        assert len(ids) == len(set(ids)), "%s.yml has duplicate ids: %s" % (name, ids)
        assert [f["id"] for f in _textareas(form)] == ["why", "description", "outcome", "scope", "acceptance", "repro", "open-questions"], "%s.yml ids are %s" % (name, ids)
        for f in _textareas(form):
            assert f.get("validations") is None or isinstance(f["validations"].get("required"), bool), "%s.yml %s has a non-boolean required" % (name, f["id"])
        by = {f["attributes"]["label"]: f["attributes"] for f in _textareas(form)}
        scope = by["Scope"].get("placeholder", "")
        assert scope.startswith("In:") and "Out:" in scope, "%s.yml Scope placeholder is not In:/Out:" % name
        assert by["Acceptance"].get("placeholder", "").startswith("- [ ]"), "%s.yml Acceptance placeholder is not a checklist" % name


@scenario("Every field has the same description in every form")
def field_descriptions():
    seen = {}
    for name in FORMS:
        for f in _textareas(_load(name)):
            label, desc = f["attributes"]["label"], f["attributes"].get("description")
            assert isinstance(desc, str) and desc.strip(), "%s.yml %s has no description" % (name, label)
            assert seen.setdefault(label, desc) == desc, \
                "%s.yml %s description %r differs from %r" % (name, label, desc, seen[label])


@scenario("Untouched fields submit nothing")
def untouched_fields():
    for name in FORMS:
        for f in _textareas(_load(name)):
            assert "value" not in f["attributes"], \
                "%s.yml %s has a prefilled value; use placeholder so required and _No response_ still apply" % (name, f["id"])


@scenario("Forms point at the contract Project")
def forms_project():
    c = load_contract()
    want = ["Rue-Asha/%s" % c["project"]["number"]]
    assert want == ["Rue-Asha/2"], "contract project.number is %s, expected 2" % c["project"]["number"]
    for name in FORMS:
        got = _load(name).get("projects")
        assert got == want, "%s.yml projects is %s, expected %s" % (name, got, want)


@scenario("Idea form sets the idea label")
def idea_label():
    got = _load("idea").get("labels")
    assert got == ["idea"], "idea.yml labels is %s, expected ['idea']" % got
    want = [load_contract()["forms"]["idea"].get("label")]
    assert got == want, "idea.yml labels is %s, contract forms.idea.label gives %s" % (got, want)


@scenario("Fix and Change forms set no label")
def fix_change_no_label():
    for name in ["fix", "change"]:
        assert "labels" not in _load(name), "%s.yml has a labels key" % name


@scenario("Contract names only the idea label")
def contract_only_idea_label():
    found = []

    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if "label" in str(k).lower():
                    found.append((path + [str(k)], v))
                walk(v, path + [str(k)])
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, path + [str(i)])
    walk(load_contract(), [])
    assert found == [(["forms", "idea", "label"], "idea")], \
        "label entries in contract.yml are %s, expected only forms.idea.label: idea" % [(".".join(p), v) for p, v in found]


@scenario("Default config disables blank issues")
def config_blank_issues():
    path = os.path.join(DIR, "config.yml")
    assert os.path.isfile(path), ".github/ISSUE_TEMPLATE/config.yml is missing"
    with open(path) as f:
        cfg = yaml.safe_load(f)
    assert isinstance(cfg, dict) and cfg.get("blank_issues_enabled") is False, "blank_issues_enabled is %r" % (cfg or {}).get("blank_issues_enabled")
