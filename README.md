# SharkQA GitHub Action

Run a [SharkQA](https://sharkqa.com) test suite on every pull request. Report the result as a failed job, a commit status check, or a PR comment that's updated in place.

## Setup

1. In SharkQA, open the suite. Under **Triggers**, add a **Webhook** trigger.
2. Copy its **Webhook URL** and **Bearer Token** into your repository's Actions secrets as `SHARKQA_WEBHOOK_URL` and `SHARKQA_BEARER_TOKEN`.
3. Add a workflow:

```yaml
name: SharkQA

on:
  pull_request:
    branches: [main]

jobs:
  sharkqa:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      statuses: write
      pull-requests: write
    steps:
      - uses: Sharkbyte-Inc/sharkqa-action@v1
        with:
          webhook_url: ${{ secrets.SHARKQA_WEBHOOK_URL }}
          bearer_token: ${{ secrets.SHARKQA_BEARER_TOKEN }}
```

The suite tests whatever URL its environment points at. To test a preview deployment, run this job after the deploy, against a suite whose environment uses that preview URL.

## Modes

| `mode` | What happens |
| --- | --- |
| `live` (default) | The job prints each test as it finishes and fails if any test fails. |
| `pr-check` | The job always passes. The result goes on the commit as the **SharkQA Test Suite** status check, which you can require in branch protection. |
| `silent` | The job starts the suite and finishes straight away, without using runner minutes while it waits. SharkQA sets the status check and posts the PR comment itself when the run ends. |

In `live` and `pr-check` modes the action also posts the result as a PR comment, with a results table and the failed tests, and edits the same comment on later runs. Set `comment: false` to turn that off.

`silent` mode needs a token that still works after the job ends, so the job's own `GITHUB_TOKEN` won't do. Pass a fine-grained personal access token or a GitHub App token with **Commit statuses** and **Pull requests** write access, as `github_token`.

## Inputs

| Input | Default | Description |
| --- | --- | --- |
| `webhook_url` | required | Webhook URL of the suite trigger |
| `bearer_token` | required | Bearer token of the same trigger |
| `mode` | `live` | `live`, `pr-check` or `silent` |
| `timeout_minutes` | `30` | Minutes to wait for the run to finish |
| `poll_interval_seconds` | `15` | Seconds between status checks |
| `github_token` | `${{ github.token }}` | Token for commit statuses and PR comments |
| `comment` | `true` | Post and update a PR comment (`live` and `pr-check`) |
| `status_context` | `SharkQA Test Suite` | Name of the status check. Give each suite its own if you run several. |
| `show_edit_link` | `false` | Link to the suite in the summary and comment |
| `show_results_link` | `true` | Link to the results in the summary and comment |

## Outputs

| Output | Description |
| --- | --- |
| `suite_run_id` | ID of the suite run |
| `status` | `passed`, `failed`, `cancelled` or `timed_out` (empty in `silent` mode) |
| `passed` | `"true"` or `"false"` (empty in `silent` mode) |
| `results_url` | Link to the results in SharkQA |

## Other CI systems

Any CI can start a suite: send a `POST` to the webhook URL with the header `Authorization: Bearer <token>`. The response includes `suite_run_id`. You can then `GET <webhook URL>/runs/<suite_run_id>` with the same header until `terminal` is `true`.

## License

MIT
