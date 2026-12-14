#!/usr/bin/env python3
"""VD-sim board helper: read and update the GitHub Project (backlog + sprints) over the REST API
(gh api; never GraphQL, which has a shared hourly limit).

  board.py show [sprint N|current|backlog]   sprint items by status with points, or the ranked backlog
  board.py add "<title>" [--type Story|Task|Bug|Epic] [--stage NN] [--body-file F] [--assignee U]
                         [--prio P0|P1|P2] [--size N] [--sprint N|current|backlog] [--label L]
  board.py set #<n> [--status Todo|"In Progress"|Done] [--prio P0|P1|P2|none]
                    [--size N|none] [--sprint N|current|backlog] [--assignee U]
  board.py sprints                           list sprints with dates

Project and repo come from _config/board.json:
  {"owner": "<login>", "owner_type": "users"|"orgs", "project": <number>, "repo": "<name>"}
Only `add` and `set` write; nothing is ever deleted. Issue type is stored as a label.
"""
import argparse, datetime, json, subprocess, sys
from pathlib import Path

CFG = json.loads((Path(__file__).resolve().parents[3] / "_config" / "board.json").read_text())
OWNER, REPO = CFG["owner"], CFG["repo"]
PROJECT = f'{CFG.get("owner_type", "users")}/{OWNER}/projectsV2/{CFG["project"]}'


def gh(*args, parse=True, body=None):
    """gh call; REST only (`gh api`)."""
    cmd = ["gh", *args] + (["--input", "-"] if body is not None else [])
    try:
        out = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=90,
                             input=json.dumps(body) if body is not None else None).stdout
    except subprocess.CalledProcessError as e:
        sys.exit(f"gh {args[0]} failed: {(e.stderr or '').strip() or e}")
    except subprocess.TimeoutExpired:
        sys.exit(f"gh {args[0]} timed out after 90 s")
    return json.loads(out) if parse and out.strip() else out


def paged(path):
    """All pages of a REST list as one list."""
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path], capture_output=True, text=True, timeout=180)
    if out.returncode:
        sys.exit(f"gh api failed: {out.stderr.strip()}")
    return [x for page in json.loads(out.stdout) for x in page]


def raw(v):
    return v.get("raw") if isinstance(v, dict) else v


def fields():
    """Field name -> {id, options|iterations}."""
    fs = {}
    for f in paged(f"{PROJECT}/fields"):
        d = dict(id=f["id"], type=f["data_type"])
        if f["data_type"] == "single_select":
            d["options"] = [dict(id=o["id"], name=raw(o["name"])) for o in f.get("options", [])]
        if f["data_type"] == "iteration":
            cfg = f.get("configuration") or {}
            d["iterations"] = [dict(id=i["id"], title=raw(i["title"]), startDate=i["start_date"], duration=i["duration"])
                               for i in cfg.get("iterations", [])]
        fs[f["name"]] = d
    return fs


def to_item(it):
    c = it.get("content") or {}
    by = {f["name"]: f.get("value") for f in it.get("fields", [])}
    sprint = by.get("Sprint")
    return dict(id=it["id"], title=c.get("title"), number=c.get("number"),
                status=raw((by.get("Status") or {}).get("name")) if by.get("Status") else None,
                priority=raw((by.get("Priority") or {}).get("name")) if by.get("Priority") else None,
                size=by.get("Size"), sprint=dict(iterationId=sprint["id"]) if sprint else None,
                assignees=[u["login"] for u in c.get("assignees") or []])


def items():
    fs = fields()
    q = "&".join(f"fields[]={fs[n]['id']}" for n in ("Status", "Priority", "Size", "Sprint") if n in fs)
    return [to_item(i) for i in paged(f"{PROJECT}/items?per_page=100&{q}") if i.get("content_type") in ("Issue", "PullRequest")]


def resolve_sprint(fs, value):
    if "Sprint" not in fs:
        sys.exit("the project has no Sprint (iteration) field; add one in the Project settings")
    its = fs["Sprint"]["iterations"]
    if value == "current":
        today = datetime.date.today()
        for i in its:
            start = datetime.date.fromisoformat(i["startDate"])
            if start <= today < start + datetime.timedelta(days=i["duration"]):
                return i
        sys.exit("no sprint covers today; run `board.py sprints`")
    for i in its:
        if i["title"] in (value, f"Sprint {value}"):
            return i
    sys.exit(f"unknown sprint {value!r}; known: {[i['title'] for i in its]}")


def option(fs, field, name):
    if field not in fs:
        sys.exit(f"the project has no {field!r} field; add it in the Project settings")
    for o in fs[field]["options"]:
        if o["name"].lower() == name.lower():
            return o["id"]
    sys.exit(f"{field} has no option {name!r}; options: {[o['name'] for o in fs[field]['options']]}")


def edit(item_id, field_id, value):
    gh("api", "-X", "PATCH", f"{PROJECT}/items/{item_id}", parse=False, body=dict(fields=[dict(id=field_id, value=value)]))


def apply(fs, item_id, a):
    if getattr(a, "status", None):
        edit(item_id, fs["Status"]["id"], option(fs, "Status", a.status))
    if a.prio:
        edit(item_id, fs["Priority"]["id"], None if a.prio == "none" else option(fs, "Priority", a.prio))
    if a.size:
        edit(item_id, fs["Size"]["id"], None if a.size == "none" else float(a.size))
    if a.sprint:
        edit(item_id, fs["Sprint"]["id"], None if a.sprint == "backlog" else resolve_sprint(fs, a.sprint)["id"])


def add_item(n):
    return gh("api", "-X", "POST", f"{PROJECT}/items", body=dict(type="Issue", owner=OWNER, repo=REPO, number=int(n)))["id"]


def line(i):
    who = ",".join(i.get("assignees") or []) or "unassigned"
    return f'  {i.get("priority") or "--"}  #{i["number"]:<5} {str(i.get("size") or "?"):>2} pts  {who:<18} {i["title"]}'


def cmd_show(a):
    its = [i for i in items() if i.get("number")]
    if a.which[:1] == ["backlog"]:
        rows = sorted((i for i in its if not i.get("sprint") and i.get("status") != "Done"),
                      key=lambda i: (i.get("priority") or "P9", i["number"]))
        print(f"Backlog ({len(rows)})")
        for i in rows:
            print(line(i))
        return
    fs = fields()
    sp = resolve_sprint(fs, a.which[1] if len(a.which) > 1 else "current")
    rows = [i for i in its if (i.get("sprint") or {}).get("iterationId") == sp["id"]]
    print(f'{sp["title"]} · starts {sp["startDate"]} · {len(rows)} items')
    for st in ("Todo", "In Progress", "Done"):
        group = [i for i in rows if (i.get("status") or "Todo") == st]
        if group:
            print(f"\n{st}")
            for i in sorted(group, key=lambda i: (i.get("priority") or "P9", i["number"])):
                print(line(i))


def cmd_add(a):
    labels = [a.type.lower()] + (a.label or []) + ([f"stage:{a.stage}"] if a.stage else [])
    body = dict(title=a.title, body=open(a.body_file).read() if a.body_file else "", labels=labels)
    if a.assignee:
        body["assignees"] = [a.assignee]
    issue = gh("api", "-X", "POST", f"repos/{OWNER}/{REPO}/issues", body=body)
    apply(fields(), add_item(issue["number"]), a)
    print(issue["html_url"])


def cmd_set(a):
    n = a.ref.lstrip("#").split("#")[-1]
    match = [i for i in items() if str(i.get("number")) == n]
    item_id = match[0]["id"] if match else add_item(n)
    if a.assignee:
        gh("api", "-X", "POST", f"repos/{OWNER}/{REPO}/issues/{n}/assignees", parse=False, body=dict(assignees=[a.assignee]))
    apply(fields(), item_id, a)
    print(f"#{n} updated")


def cmd_sprints(_):
    for i in fields().get("Sprint", {}).get("iterations", []):
        print(f'{i["title"]}: {i["startDate"]} · {i["duration"]} days')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show"); s.add_argument("which", nargs="*", default=["sprint", "current"]); s.set_defaults(f=cmd_show)
    common = argparse.ArgumentParser(add_help=False)
    for flag in ("--prio", "--size", "--sprint"):
        common.add_argument(flag)
    s = sub.add_parser("add", parents=[common]); s.add_argument("title")
    s.add_argument("--type", default="Task", choices=["Story", "Task", "Bug", "Epic"]); s.add_argument("--stage")
    s.add_argument("--body-file"); s.add_argument("--assignee"); s.add_argument("--label", action="append")
    s.set_defaults(f=cmd_add, status=None)
    s = sub.add_parser("set", parents=[common]); s.add_argument("ref"); s.add_argument("--status"); s.add_argument("--assignee")
    s.set_defaults(f=cmd_set)
    sub.add_parser("sprints").set_defaults(f=cmd_sprints)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
