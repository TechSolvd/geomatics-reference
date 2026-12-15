"""Coordinator-only delivery to one reviewed task branch. Never merge or deploy."""

import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

from scripts.public_guard import check_history as scan_history
from scripts.public_guard import inspect_file
from scripts.publication import REPOSITORY
from scripts.review import Result, latest, removals

REPO = f"repos/{REPOSITORY}"
BRANCH = re.compile(
    r"(?:research|feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)/[a-z0-9]+(?:-[a-z0-9]+)*"
)
OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
HOOKS = Path(__file__).resolve().parents[1] / ".githooks"
TEMPLATE = Path(__file__).resolve().parents[1] / ".github/pull_request_template.md"


def git(*args):
    # Worktree-relative hooks would execute candidate code during a push.
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-c", f"core.hooksPath={HOOKS}", *args]
    )


def ref(*args):
    return git(*args).decode().strip()


def api(path, method="GET", **fields):
    command = ["gh", "api", "--hostname", "github.com", "--method", method, path]
    if fields:
        command += ["--input", "-"]
    return json.loads(
        subprocess.check_output(
            command, input=json.dumps(fields).encode() if fields else None
        )
    )


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ready(task, branch, revision, review, body, checks_passed, disclosure_cleared):
    require(
        checks_passed and disclosure_cleared,
        "Missing validation or disclosure clearance",
    )
    require(
        BRANCH.fullmatch(branch) and OID.fullmatch(revision),
        "Expected a task branch and full revision",
    )
    result = Result.model_validate(
        {key: review.get(key) for key in Result.model_fields}
    )
    require(
        result.task == task
        and review.get("role") in ("implementation", "research")
        and result.revision == revision
        and OID.fullmatch(review.get("launcher", ""))
        and review["launcher"] != revision
        and isinstance(review.get("scope"), list)
        and review["scope"]
        and all(isinstance(path, str) and path.strip() for path in review["scope"])
        and review.get("status") == "completed"
        and result.disposition == "approved"
        and all(f.severity in ("low", "informational") for f in result.findings),
        "Expected complete independent approval for this task and revision",
    )
    if review["role"] == "research":
        sources = review.get("source_digests")
        expected = {
            path.stem
            for path in map(Path, review["scope"])
            if path.parent == Path("research/sources") and path.suffix == ".yaml"
        }
        require(
            isinstance(sources, dict)
            and sources
            and expected == set(sources) == set(result.examined_sources)
            and all(re.fullmatch("[0-9a-f]{64}", value) for value in sources.values()),
            "Missing independent original-source review",
        )
    inspect_file("pull-request.md", body.encode())
    sections = re.split(r"^## (.+)$", body, flags=re.MULTILINE)
    required = re.findall(
        r"^## (.+)$", TEMPLATE.read_text(encoding="utf-8"), flags=re.MULTILINE
    )
    require(
        task in body
        and revision in body
        and "<!--" not in body
        and required
        and sections[1::2] == required
        and all(text.strip() for text in sections[2::2]),
        "Fill all PR template sections and include the task and full revision",
    )


def check_history(base, revision):
    """Check each proposed tree, including files deleted before the final head."""
    require(
        OID.fullmatch(base) and OID.fullmatch(revision) and base != revision,
        "Invalid commit range",
    )
    require(
        ref("rev-parse", "--is-shallow-repository") == "false",
        "Complete local history required",
    )
    git("merge-base", "--is-ancestor", base, revision)
    changed = (
        git(
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            "--no-renames",
            "--name-only",
            "-z",
            base,
            revision,
            "--",
        )
        .decode()
        .split("\0")
    )
    scan_history(base, revision)
    return set(changed) - {""}


def check_pr(pr, number, branch, sha, user_id):
    require(
        pr["number"] == number
        and pr["state"] == "open"
        and pr.get("auto_merge") is None
        and pr["user"]["id"] == user_id
        and pr["base"]["repo"]["full_name"]
        == pr["head"]["repo"]["full_name"]
        == REPOSITORY
        and pr["base"]["ref"] == "main"
        and pr["head"]["ref"] == branch
        and pr["head"]["sha"] == sha,
        "PR changed or is outside coordinator authority",
    )


def refresh_description(number, branch, previous, revision, user_id, body):
    path = f"{REPO}/pulls/{number}"
    for _ in range(10):
        current = api(path)
        if current["head"]["sha"] == revision:
            check_pr(current, number, branch, revision, user_id)
            updated = api(
                path,
                "PATCH",
                body=body + f"\n\nCI success has yet to be confirmed for `{revision}`.",
            )
            check_pr(updated, number, branch, revision, user_id)
            return
        # Only tolerate the exact pre-push head of this same owned PR.
        check_pr(current, number, branch, previous, user_id)
        time.sleep(2)
    raise TimeoutError("GitHub has not reflected the pushed revision")


def monitor(number, branch, revision, user_id, attempts=180):
    for _ in range(attempts):
        check_pr(api(f"{REPO}/pulls/{number}"), number, branch, revision, user_id)
        response = api(f"{REPO}/commits/{revision}/check-runs?per_page=100")
        runs = response["check_runs"]
        require(len(runs) == response["total_count"], "Incomplete check-run response")
        passed = False
        pending = False
        for run in runs:
            require(run["head_sha"] == revision, "Check ran against a different commit")
            if run["status"] != "completed":
                pending = True
                continue
            required = (
                run["name"] == "verify" and run["app"]["slug"] == "github-actions"
            )
            require(
                run["conclusion"] == "success"
                or not required
                and run["conclusion"] in ("skipped", "neutral"),
                f"CI failure in check run {run['id']}",
            )
            passed |= required
        if passed and not pending:
            return
        time.sleep(10)
    raise TimeoutError(
        "No confirmed successful GitHub Actions verify check for this revision"
    )


def deliver(
    task, branch, review, body, *, checks_passed, disclosure_cleared, pr=None, plan=None
):
    revision = ref("rev-parse", "--verify", "HEAD^{commit}")
    ready(task, branch, revision, review, body, checks_passed, disclosure_cleared)
    require(
        ref("symbolic-ref", "--short", "HEAD") == branch
        and not git("status", "--porcelain"),
        "Use a clean assigned branch",
    )
    urls = {f"git@github.com:{REPOSITORY}", f"https://github.com/{REPOSITORY}"}
    for options in ([], ["--push"]):
        url = ref("remote", "get-url", *options, "--all", "origin")
        require(
            url.removesuffix(".git") in urls, "Unexpected origin or multiple remotes"
        )
    base = ref("rev-parse", "--verify", "refs/remotes/origin/main")
    changed = check_history(base, revision)
    if sorted(removals(base, revision)) != sorted(
        review.get("removed", {}).get(base, [])
    ):
        raise ValueError(
            "include main deletions in independent review with --base origin/main"
        )
    if review["role"] == "research" or branch.startswith("research/"):
        require(
            plan is not None and plan.id == task and review["role"] == "research",
            "matching research review and plan required",
        )
        plan.check_integration(changed=changed)
    records_changed = {
        path
        for path in changed
        if path.startswith("research/") and path.endswith(".yaml")
    }
    require(
        not records_changed
        or (review["role"] == "research" and records_changed <= set(review["scope"])),
        "Every changed research record requires independent source review",
    )
    require(
        changed <= set(review["scope"]),
        "Changed files outside independent review scope",
    )
    require(
        api(f"{REPO}/branches/main")["commit"]["sha"] == base,
        "Refresh origin/main and validate the updated revision",
    )
    user_id = api("user")["id"]
    target = f"refs/heads/{branch}"
    remote = ref("ls-remote", "--heads", "origin", target).split()
    if pr is not None:
        require(pr > 0 and remote, "Missing PR branch")
        check_pr(api(f"{REPO}/pulls/{pr}"), pr, branch, remote[0], user_id)
    else:
        require(
            not remote or remote[0] == revision,
            "Existing branches require their owned PR number",
        )
    if not remote or remote[0] != revision:
        git(
            "push",
            "--no-follow-tags",
            "--recurse-submodules=no",
            "origin",
            f"{revision}:{target}",
        )
    if pr is None:
        created = api(
            f"{REPO}/pulls",
            "POST",
            base="main",
            head=branch,
            title=ref("log", "-1", "--format=%s", revision),
            body=body,
        )
        pr = created["number"]
        check_pr(created, pr, branch, revision, user_id)
    else:
        refresh_description(pr, branch, remote[0], revision, user_id, body)
    path = f"{REPO}/pulls/{pr}"
    print(f"https://github.com/{REPOSITORY}/pull/{pr}", flush=True)
    monitor(pr, branch, revision, user_id)
    check_pr(api(path), pr, branch, revision, user_id)
    updated = api(
        path,
        "PATCH",
        body=body
        + f"\n\nGitHub Actions verify passed for `{revision}`. Automated review is separate from professional approval.",
    )
    check_pr(updated, pr, branch, revision, user_id)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("branch")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("body", type=Path)
    parser.add_argument("--pr", type=int)
    parser.add_argument("--checks-passed", action="store_true")
    parser.add_argument("--disclosure-cleared", action="store_true")
    args = parser.parse_args()
    review = latest(args.task)
    body = args.body.read_text(encoding="utf-8")
    if git("status", "--porcelain") or ref("rev-parse", "HEAD") == review["revision"]:
        raise ValueError("use a separate trusted clean delivery checkout")
    plan = None
    if review["role"] == "research" or args.branch.startswith("research/"):
        from scripts.stage import load_plan

        if not args.plan or review["role"] != "research":
            raise ValueError("research delivery requires a plan and original review")
        plan = load_plan(args.plan)
        require(plan.id == args.task, "assignment mismatch")
    os.chdir(args.workspace)
    deliver(
        args.task,
        args.branch,
        review,
        body,
        pr=args.pr,
        plan=plan,
        checks_passed=args.checks_passed,
        disclosure_cleared=args.disclosure_cleared,
    )


if __name__ == "__main__":
    main()
