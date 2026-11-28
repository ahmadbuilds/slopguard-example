# SlopGuard Python example

This small Python project shows how SlopGuard reviews dependency changes in pull requests. The
workflow scans metadata from the base and pull request revisions. It does not install candidate
packages or run pull request code.

## Workflow

The [SlopGuard workflow](.github/workflows/slopguard.yml) runs only on `pull_request`. It checks out
the full history with a SHA-pinned checkout action, grants read access to repository contents, and
uses the released `ahmadbuilds/SlopGuard@v1` action. The workflow enables the sticky pull request
comment, so it also grants `pull-requests: write`. It uses the block policy in `slopguard.toml` from
the pull request's base branch.

The base policy contains one example-only allow-list entry to make its reason and expiry visible in
the result. Replace it with an exception reviewed for your own project before copying this policy.

## Example pull requests

These small changes demonstrate both safe and suspicious dependency additions:

| Change | Expected result | Pull request |
| --- | --- | --- |
| Add the established `requests` package | Pass; no SlopGuard comment is created. | [Clean dependency](https://github.com/ahmadbuilds/slopguard-example/pull/1) |
| Add the one-edit look-alike `reqeusts` | Block; the check fails, an annotation points to the changed dependency, and a sticky comment is created. | [Look-alike dependency](https://github.com/ahmadbuilds/slopguard-example/pull/2) |
| Add a plausible package name that is absent from PyPI | Warn at score 60; no close look-alike is found, so the block threshold is not reached. | [Unpublished package](https://github.com/ahmadbuilds/slopguard-example/pull/3) |
| Add `reqeusts` while changing the policy to warn | Still block under the base-branch policy; the summary reports that configuration changed. | [Policy change](https://github.com/ahmadbuilds/slopguard-example/pull/4) |
| Add the allow-listed `legacy-sqlite-auth` dependency | Pass; the summary includes the example reason and expiry. | [Allow-list exception](https://github.com/ahmadbuilds/slopguard-example/pull/5) |

A second push to the look-alike pull request runs the workflow again. SlopGuard updates the existing
comment rather than creating a duplicate.

## Reproduce a scan locally

The workflow compares a pull request head with the merge base of its target branch. To reproduce
the look-alike scenario locally, clone this repository and SlopGuard, then fetch the example branch
and calculate the same two revisions:

```sh
git clone https://github.com/ahmadbuilds/slopguard-example.git
git clone --branch v1 https://github.com/ahmadbuilds/SlopGuard.git slopguard
cd slopguard-example
git fetch origin main example/lookalike
BASE_SHA="$(git merge-base origin/main origin/example/lookalike)"
HEAD_SHA="$(git rev-parse origin/example/lookalike)"
uv run --project ../slopguard --locked slopguard scan \
  --repo . \
  --base "$BASE_SHA" \
  --head "$HEAD_SHA" \
  --config slopguard.toml \
  --report /tmp/slopguard-report.json \
  --summary /tmp/slopguard-summary.md
```

To reproduce another scenario, replace `example/lookalike` in the fetch and revision commands with
the branch from the matching pull request above.

The scan reads package names and PyPI metadata only. Never install or register the suspicious names
used in the pull requests. PyPI names can be registered at any time, so check candidate names with
the PyPI JSON API before reproducing a scenario.
