# CASE-006 · bauer-group/LIB-BG-MCPCore

[C0](https://github.com/bauer-group/LIB-BG-MCPCore/commit/b4c94776af8aa1f20175421aa06c4956d906e359) · [C1](https://github.com/bauer-group/LIB-BG-MCPCore/commit/f72f3540c342f49f75e5a39b6362b65bf9cd32ad) · [C2](https://github.com/bauer-group/LIB-BG-MCPCore/commit/433604ae1d8c6d1d5d176f862bede8dbaa87962a)

[Interval Run](https://github.com/bauer-group/LIB-BG-MCPCore/actions/runs/26756913083) · [Later Success](https://github.com/bauer-group/LIB-BG-MCPCore/actions/runs/26757104241)

`.github/workflows/teams-notifications.yml` · `notify-teams` · Reusable teams-notifications call

## What broke

Notification events including upstream workflow completion. Expected operation — Start the reusable notification workflow. Reported failure — Startup rejection of requested read scopes.

## Attribution and repair

Deny all caller scopes. Caller permissions were empty while the callee requested reads. C2 removes the empty block and relies on inherited scopes.

13 intervening commits. The workflow was byte-identical to C1 immediately before correction. See [the three diffs](changes.diff) and [commit history](commits.json).

Targeted property after C2 — **Fully reverted**. This judgment is local to the selected operation.

## Corrective commit excerpt

> fix(ci): removed permissions:{} that broke the Teams workflow call
> 
> The teams-notifications caller pinned `permissions: {}` (a wrongly-applied
> least-privilege "improvement"). The reusable automation-templates workflow
> requests actions/contents/issues/pull-requests: read, so denying all scopes made
> every run a startup_failure ("requesting 'read' but only allowed 'none'").
> 
> NocoDB_SimpleClient has no permissions block here (it inherits the default token
> scopes the reusable workflow needs). Restored that, with a comment explaining why
> the block must not be added.

## Run context and uncertainty

`{"before": {}, "interval": {"startup_failure": 16}, "after": {"success": 41}}`

Counts use time windows, including other branches or events. A run conclusion alone cannot identify the cause or establish a successful side effect. The remote callee references mutable main. No earlier successful run was returned. Historical inherited permissions are unknown.

High confidence in documented attribution. No controlled reproduction.
