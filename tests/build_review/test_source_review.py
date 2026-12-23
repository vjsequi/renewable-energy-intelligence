"""ST-10B. Check the shared review rules and the delivery-only PR build rule."""

import json
from pathlib import Path

import yaml

from ci.check_actions import WORKFLOW, unique

ROOT = Path(__file__).resolve().parents[2]


def test_source_review_covers_every_build_branch_without_bypasses():
    policy = json.loads((ROOT / "ci/source-review.json").read_bytes(), object_pairs_hook=unique)
    workflow = yaml.load((ROOT / WORKFLOW).read_text(), Loader=yaml.BaseLoader)
    refs = ["refs/heads/" + branch for branch in workflow["on"]["push"]["branches"]]
    assert refs == ["refs/heads/main", "refs/heads/codex/001-portfolio-lld"]
    assert policy["target"] == "branch"
    assert policy["enforcement"] == "active"
    assert policy["conditions"] == {"ref_name": {"include": refs, "exclude": []}}
    assert policy["bypass_actors"] == []

    # The source job only runs after a push or dispatch. Requiring it on a PR would
    # block the push that could produce the check in the first place.
    rules = {rule["type"]: rule for rule in policy["rules"]}
    assert len(policy["rules"]) == 3
    assert set(rules) == {"deletion", "non_fast_forward", "pull_request"}
    review = rules["pull_request"]["parameters"]
    assert type(review["required_approving_review_count"]) is int
    assert review["required_approving_review_count"] == 1
    assert review["require_last_push_approval"] is True
    assert review["dismiss_stale_reviews_on_push"] is True
    assert review["required_review_thread_resolution"] is True


def test_delivery_build_requires_only_the_observed_actions_job_on_delivery():
    policy = json.loads((ROOT / "ci/rei-pr-build.json").read_bytes(), object_pairs_hook=unique)
    workflow = yaml.load(
        (ROOT / ".github/workflows/rei-pr.yml").read_text(), Loader=yaml.BaseLoader
    )
    delivery = "codex/001-portfolio-lld"
    assert delivery in workflow["on"]["pull_request"]["branches"]
    assert policy["target"] == "branch"
    assert policy["enforcement"] == "active"
    assert policy["bypass_actors"] == []
    assert policy["conditions"] == {
        "ref_name": {"include": [f"refs/heads/{delivery}"], "exclude": []}
    }

    (rule,) = policy["rules"]
    assert rule["type"] == "required_status_checks"
    (check,) = rule["parameters"]["required_status_checks"]
    # GitHub Actions reported this app ID on PR 6. A same-name status from another
    # integration must not satisfy the rule.
    assert check == {"context": "pr-build", "integration_id": 15368}
    job = workflow["jobs"][check["context"]]
    assert "name" not in job and "if" not in job
