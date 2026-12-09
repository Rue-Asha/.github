import base64
import re

from lib import gh_graphql, gh_rest, load_contract, scenario, check

POINTER = "https://github.com/Rue-Asha/.github"


def _contents(owner, repo, path):
    try:
        return gh_rest("repos/%s/%s/contents/%s" % (owner, repo, path))
    except AssertionError as e:
        if "404" in str(e) or "Not Found" in str(e):
            return None
        raise


def _text(owner, repo, path):
    data = _contents(owner, repo, path)
    if data is None:
        return None
    return base64.b64decode(data["content"]).decode()


def _tickets_section(text):
    m = re.search(r"^## Tickets\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


@scenario("Out repos opt out of the default forms")
def out_repos_opt_out():
    c = load_contract()
    missing = [r for r in c["repos"]["out"]
               if _contents(c["owner"], r, ".github/ISSUE_TEMPLATE/config.yml") is None]
    assert not missing, ("no .github/ISSUE_TEMPLATE/config.yml on the default branch of %s; run README "
                         "Ship runbook R1" % ", ".join(missing))


@scenario("Every other in-scope repo has the pointer")
def pointers():
    c = load_contract()
    bad = []
    for r in c["repos"]["in"]:
        if r == ".github":
            continue
        for path in ["AGENTS.md", "CLAUDE.md"]:
            text = _text(c["owner"], r, path)
            if text is not None:
                break
        else:
            bad.append("%s (no AGENTS.md or CLAUDE.md)" % r)
            continue
        section = _tickets_section(text)
        if section is None or POINTER not in section:
            bad.append("%s (%s has no `## Tickets` section linking %s)" % (r, path, POINTER))
    assert not bad, "missing pointer in: %s; run README Post-merge runbook R2" % "; ".join(bad)


@check("Rue-Asha/.github is public")
def dot_github_public():
    c = load_contract()
    data = _contents_repo(c["owner"])
    assert data is not None, "repo %s/.github does not exist; run README Ship runbook R0" % c["owner"]
    assert data["private"] is False, "%s/.github is private; the default forms need it public" % c["owner"]


def _contents_repo(owner):
    try:
        return gh_rest("repos/%s/.github" % owner)
    except AssertionError as e:
        if "404" in str(e) or "Not Found" in str(e):
            return None
        raise


@check("default forms are offered")
def default_forms():
    c = load_contract()
    data = gh_graphql(
        "query($owner: String!, $name: String!) { repository(owner: $owner, name: $name) "
        "{ issueTemplates { name } } }", owner=c["owner"], name="Rues-Arcade")
    got = [t["name"] for t in data["data"]["repository"]["issueTemplates"]]
    want = [f["name"] for f in c["forms"].values()]
    missing = [w for w in want if w not in got]
    assert not missing, ("Rues-Arcade offers %s, lacks %s; is the main branch of %s/.github pushed with the forms "
                         "(README Ship runbook R0)? If the API leaves out inherited defaults, check by hand: "
                         "open a new issue in Rues-Arcade" % (got, missing, c["owner"]))
