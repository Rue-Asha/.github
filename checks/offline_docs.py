import glob
import os
import re

from lib import ROOT, load_contract, scenario

SECTIONS = ["Filing a ticket", "How the board works", "Definition of Ready", "Protection",
            "Ship runbook", "Post-merge runbook"]
RUNBOOKS = ["Ship runbook", "Post-merge runbook"]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^```.*?^```", re.M | re.S)


def _readme_path():
    return os.environ.get("README") or os.path.join(ROOT, "README.md")


def _read(path):
    assert os.path.isfile(path), "%s not found" % os.path.relpath(path, ROOT)
    with open(path) as f:
        return f.read()


def _sections(text):
    out = {}
    name = None
    fenced = False
    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        m = None if fenced else re.match(r"^## (.+?)\s*$", line)
        if m:
            name = m.group(1)
            out[name] = []
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def _readme_sections():
    return _sections(_read(_readme_path()))


def _spec_alternatives(target):
    parts = target.replace("\\", "/").split("/")
    if parts[:2] != ["openspec", "specs"]:
        return []
    rest = "/".join(parts[2:])
    pattern = os.path.join(ROOT, "openspec", "changes", "*", "specs", rest)
    return glob.glob(pattern)


@scenario("README has every section")
def readme_sections():
    secs = _readme_sections()
    for s in SECTIONS:
        assert s in secs, "README.md has no `## %s` heading" % s
    for s in RUNBOOKS:
        found = re.findall(r"<[^<>\n]*>", secs[s])
        assert not found, "`## %s` holds placeholder %s" % (s, found[0])


@scenario("Relative links in the docs resolve")
def relative_links():
    for name in ["README.md", "AGENTS.md"]:
        path = os.path.join(ROOT, name)
        text = FENCE.sub("", _read(path))
        for target in LINK.findall(text):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            rel = target.split("#")[0]
            if not rel:
                continue
            full = os.path.normpath(os.path.join(ROOT, rel))
            ok = os.path.exists(full) or bool(_spec_alternatives(os.path.relpath(full, ROOT)))
            assert ok, "%s links %s, which does not exist" % (name, target)


@scenario("Definition of Ready is documented where tickets are filed")
def ready_documented():
    section = _readme_sections().get("Definition of Ready")
    assert section is not None, "README.md has no `## Definition of Ready` heading"
    ready = load_contract()["ready"]
    for h in ready["required"] + ready["required_fix"]:
        assert "`%s`" % h in section, "Definition of Ready does not name `%s`" % h
    assert re.search(r"not a (Project )?draft", section, re.I), "Definition of Ready lacks the point: an issue in a repo, not a draft"
    assert "`Open questions`" in section and re.search(r"empty", section, re.I), "Definition of Ready lacks: Open questions is empty"
    assert "`Track`" in section, "Definition of Ready lacks: Track is set"


@scenario("This repo's AGENTS.md has the pointer")
def agents_pointer():
    secs = _sections(_read(os.path.join(ROOT, "AGENTS.md")))
    assert "Tickets" in secs, "AGENTS.md has no `## Tickets` heading"
    links = LINK.findall(secs["Tickets"])
    for want in ["openspec/specs/", "README.md"]:
        assert any(l.split("#")[0].lstrip("./") == want for l in links), "`## Tickets` does not link %s" % want
