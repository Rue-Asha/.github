import datetime
import re

from lib import gh_graphql, gh_rest, load_contract, scenario

PROJECT_FIELDS = """
id number title closed public
fields(first: 50) { nodes {
  __typename
  ... on ProjectV2FieldCommon { name }
  ... on ProjectV2SingleSelectField { options { name } }
} }
views(first: 20) { nodes {
  name layout filter
  verticalGroupByFields(first: 5) { nodes { ... on ProjectV2FieldCommon { name } } }
  groupByFields(first: 5) { nodes { ... on ProjectV2FieldCommon { name } } }
} }
workflows(first: 20) { nodes { name enabled } }
"""


def _projects():
    owner = load_contract()["owner"]
    data = gh_graphql(
        "query($login: String!) { user(login: $login) { projectsV2(first: 50) { nodes { %s } } } }" % PROJECT_FIELDS,
        login=owner)
    return data["data"]["user"]["projectsV2"]["nodes"]


def _board():
    c = load_contract()
    number = c["project"]["number"]
    assert number, ("contract.yml project.number is null; create the Project: gh project create --owner %s "
                    "--title \"%s\" --format json, then write its number into contract.yml"
                    % (c["owner"], c["project"]["title"]))
    for p in _projects():
        if p["number"] == number:
            return p
    raise AssertionError("no Project #%s under %s; fix project.number in contract.yml or create it: "
                         "gh project create --owner %s --title \"%s\"" % (number, c["owner"], c["owner"], c["project"]["title"]))


def _field(board, name):
    for f in board["fields"]["nodes"]:
        if f.get("name") == name:
            return f
    raise AssertionError("field %s is missing; create it: gh project field-create %s --owner %s --name %s "
                         "--data-type SINGLE_SELECT --single-select-options ..."
                         % (name, board["number"], load_contract()["owner"], name))


def _options(board, name):
    return [o["name"] for o in _field(board, name).get("options", [])]


@scenario("Board exists under the contract number")
def board_exists():
    c = load_contract()
    board = _board()
    assert board["title"] == c["project"]["title"] and not board["closed"], \
        "Project #%s is %r, closed=%s; expected an open %r" % (board["number"], board["title"], board["closed"], c["project"]["title"])
    same = [p["number"] for p in _projects() if p["title"] == c["project"]["title"] and not p["closed"]]
    assert same == [board["number"]], \
        "open Projects titled %r: %s; close or delete the extras: gh project delete N --owner %s" % (c["project"]["title"], same, c["owner"])


@scenario("Status options match the lifecycle")
def status_options():
    want = load_contract()["status"]["options"]
    got = _options(_board(), "Status")
    assert got == want, ("Status options are %s, expected %s; fix: updateProjectV2Field with singleSelectOptions "
                         "(task 3.3)" % (got, want))


@scenario("Contract fields exist with their options")
def contract_fields():
    board = _board()
    for name, want in load_contract()["fields"].items():
        got = _options(board, name)
        assert got == want, ("%s options are %s, expected %s; fix: gh project field-create %s --owner %s --name %s "
                             "--data-type SINGLE_SELECT --single-select-options \"%s\""
                             % (name, got, want, board["number"], load_contract()["owner"], name, ",".join(want)))
    _field(board, "Repository")


def _filter_values(filt):
    m = re.match(r"^\s*status:(.*)$", filt or "")
    if not m:
        return None
    return [a or b for a, b in re.findall(r'"([^"]*)"|([^,"]+)', m.group(1))]


@scenario("Both views exist with their layout and filter")
def views():
    board = _board()
    by_name = {v["name"]: v for v in board["views"]["nodes"]}
    for spec in load_contract()["views"]:
        if spec["name"] not in ("Board", "My desk"):
            continue
        v = by_name.get(spec["name"])
        assert v, "view %s is missing; fix: createProjectV2View / rename the default view (task 3.4)" % spec["name"]
        assert v["layout"] == spec["layout"], "view %s has layout %s, expected %s; fix: set it in the UI view menu" % (
            spec["name"], v["layout"], spec["layout"])
        grouped = [g["name"] for g in v["verticalGroupByFields"]["nodes"]]
        assert grouped == [spec["group_by"]], "view %s columns by %s, expected %s; fix: view menu > Column field > %s" % (
            spec["name"], grouped, spec["group_by"], spec["group_by"])
        if spec.get("show"):
            got = _filter_values(v["filter"])
            assert got is not None and sorted(got) == sorted(spec["show"]), \
                "view %s filter is %r, expected status:%s; fix: set the filter in the view" % (
                    spec["name"], v["filter"], ",".join('"%s"' % s if " " in s else s for s in spec["show"]))
        else:
            assert not v["filter"], "view %s has filter %r, expected none; fix: clear the filter in the view" % (
                spec["name"], v["filter"])


@scenario("Ideas view exists with its layout and filter")
def ideas_view():
    spec = next(v for v in load_contract()["views"] if v["name"] == "Ideas")
    fix = "create it in the Project UI: New view > Table, name Ideas, filter `%s` (README post-merge runbook R7)" % spec["filter"]
    v = {v["name"]: v for v in _board()["views"]["nodes"]}.get("Ideas")
    assert v, "view Ideas is missing; fix: " + fix
    assert v["layout"] == spec["layout"], "view Ideas has layout %s, expected %s; fix: %s" % (v["layout"], spec["layout"], fix)
    got = " ".join((v["filter"] or "").split())
    assert got == " ".join(spec["filter"].split()), "view Ideas filter is %r, expected %r; fix: %s" % (v["filter"], spec["filter"], fix)


@scenario("The three workflows are enabled")
def workflows():
    board = _board()
    have = {w["name"]: w["enabled"] for w in board["workflows"]["nodes"]}
    for w in load_contract()["workflows"]:
        assert have.get(w["name"]) is True, (
            "workflow %r is not enabled; fix (UI only): https://github.com/users/%s/projects/%s/workflows, "
            "enable it with target %s" % (w["name"], load_contract()["owner"], board["number"], w["target"]))


@scenario("Board is public")
def board_public():
    board = _board()
    assert board["public"] is True, "Project #%s is private; fix: gh project edit %s --owner %s --visibility PUBLIC" % (
        board["number"], board["number"], load_contract()["owner"])


@scenario("Public in-scope repos report the account-wide limit")
def interaction_limit():
    c = load_contract()
    now = datetime.datetime.now(datetime.timezone.utc)
    checked = 0
    for repo in c["repos"]["in"]:
        try:
            info = gh_rest("repos/%s/%s" % (c["owner"], repo))
        except AssertionError as e:
            if "404" in str(e) or "Not Found" in str(e):
                print("note - %s skipped: not on GitHub yet" % repo)
                continue
            raise
        if info.get("private"):
            print("note - %s skipped: private" % repo)
            continue
        data = gh_graphql(
            "query($o: String!, $n: String!) { repository(owner: $o, name: $n) "
            "{ interactionAbility { limit origin expiresAt } } }", o=c["owner"], n=repo)
        ia = data["data"]["repository"]["interactionAbility"]
        fix = "fix: gh api -X PUT /user/interaction-limits -f limit=collaborators_only -f expiry=six_months"
        assert ia and ia["limit"] == "COLLABORATORS_ONLY" and ia["origin"] == "USER", \
            "%s reports %s; %s" % (repo, ia, fix)
        exp = datetime.datetime.fromisoformat(ia["expiresAt"].replace("Z", "+00:00"))
        assert exp > now, "%s limit expired %s; %s" % (repo, ia["expiresAt"], fix)
        checked += 1
    assert checked, "no public in-scope repo was checked; every repo is private or missing"
