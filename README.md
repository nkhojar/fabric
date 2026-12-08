# Fabric ALM demonstration

An isolated, synthetic example of safe collaboration in Microsoft Fabric.
No customer data, secrets, external connections, persistent data writes, or
scheduled jobs are included.

## Architecture

```text
Dev-A <--> feature/strict-validation ---- pull request ---+
                                                        |
Dev-B <--> feature/release-banner ------- pull request --> protected main
                                                             |
                                                       Update from Git
                                                             |
                                                        Integration
                                                             |
                                                   Fabric deployment pipeline
                                                             |
                                                            Test
                                                             |
                                                   validate + human approval
                                                             |
                                                     DEMO Production
```

| Fabric workspace | Git branch | Git folder |
| --- | --- | --- |
| Fabric-ALM-Demo-Dev-A | feature/strict-validation | /fabric |
| Fabric-ALM-Demo-Dev-B | feature/release-banner | /fabric |
| Fabric-ALM-Demo-Integration | main | /fabric |
| Fabric-ALM-Demo-Test | No Git connection | Not applicable |
| Fabric-ALM-Demo-Production | No Git connection | Not applicable |

Use the Fabric deployment pipeline `Fabric-ALM-Demo-Release` for
Integration -> Test -> demo Production. Creating a GitHub commit does not
automatically update or deploy a Fabric workspace.

## Synthetic workload

`SyntheticSales` computes exact-decimal totals using three synthetic orders:
North 225.00, South 150.00, grand total 375.00.
`RunSyntheticSales` orchestrates the notebook.

Developer A's feature enables the existing optional strict validation by
default. Developer B's feature changes the release banner independently.
Both PRs are intentionally left open for a real reviewer.

## Validation gate

This demonstration uses the approved manual, exact-commit check
`Local synthetic sales tests`; it installs no background runner or service.

For code you have reviewed and trust, from a clean checkout:

```powershell
python scripts\validate_and_publish.py
```

The script uses the current GitHub CLI identity, verifies that the commit exists
in this repository, runs the six tests, and publishes the result against that
SHA. A dirty or changed checkout is rejected. Do not execute untrusted PR code
on a workstation holding credentials.

To run tests without publishing a status:

```powershell
python -m unittest discover -s tests -v
```

Main requires that check and one independent PR approval. A manually published
developer-controlled status is a demo compromise, not an independently
controlled enterprise CI system. Use a governed CI runner for real deployments.

## Presentation walkthrough

1. Show the five workspaces and each developer's separate Git connection.
2. Compare Developer A's strict-validation change with Developer B's banner.
   The Integration workspace remains on unchanged main.
3. Open the PRs and show test status plus the independent-review gate.
4. After a real reviewer approves, merge a PR and explicitly update Integration
   from Git. Confirm no unexplained uncommitted changes.
5. Deploy Integration to Test through `Fabric-ALM-Demo-Release`.
6. Run `RunSyntheticSales` in Test and verify completion and expected totals.
7. Record the approved version, obtain human release approval, and do not edit
   Test after validation. If anything changes, retest.
8. Deploy Test to demo Production and run the same synthetic smoke test.

Fabric deployment pipelines promote the source workspace's current content,
not an automatically pinned Git tag. Permissions and release discipline must
prevent drift. The pipeline alone is not an independent approval gate.

## Boundaries and operational notes

- These are regular workspaces on one existing F2 capacity, not dedicated
  developer capacities. Compute is shared.
- The two developer workspaces belong to one demo owner; two real developer
  identities and security groups have not been provisioned.
- The capacity is paused after setup, as requested. Resume it before presenting
  and pause it afterwards. Compute cannot run while paused; storage and other
  charges may continue.
- Git contains supported item definitions, not a backup or copy of lakehouse data.
- For real data engineering, add isolated writable storage, environment-specific
  configuration, explicit migration/recovery procedures, and runtime permissions.
- Keep provisioning authentication separate from troubleshooting/telemetry
  authentication and verify actual caller identities.
- Fine-grained GitHub PATs require selected repository access and **Contents:
  Read and write**. Enter tokens only in Fabric, never in source control.
