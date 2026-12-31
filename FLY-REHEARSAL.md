# Boundary Bell: one safe rehearsal before the first class

A teacher can make a wrong worksheet look right by accidentally testing it in the wrong environment. This command checks two different things: whether the **synthetic** draft is mathematically equivalent to its reference, and whether a **read-only Fly connector sees any apps** in the contest sandbox. A visible app stops rehearsal. An error, revoked connector or internally inconsistent response is not a pass. An empty response permits only a rehearsal on synthetic data, not a real print.

This is an **optional general-prize route** for the existing classroom print gate. Existing Box and GitHub routes have not been used or authorized by this route. It does not require opening private GitHub repositories or buying API usage. It is not a printer, a bill monitor, a proof of zero networking, or an audit of other Fly organizations. A Sprite is not a Fly App. The official List Apps API counts only what the connector’s token can read. Pagination can omit apps created just before the first page. An empty response is a scoped snapshot, not proof that the organization or its production fleet is actually empty.

## Run inside the dedicated Sprite

1. In the existing Fly organization, provision one **Fly.io Machines** connector with **Read-only (list, inspect; no mutations)**. Never select the default read-write scope. Limit access by both the competition Sprite's name prefix and its existing contest label; do not allow all Sprites.
2. Use the official test and save the scoped connector. On Sprites 2 this Machines preset appears as a Custom API gateway. Discovery uses the official host `api.machines.dev`, not a guessed provider alias. Do not paste the provider token into the Sprite. No separate Fly App, Machine, database or credit card is required.
3. In the checkout on the authorized Sprite:

   ```sh
   python3 rehearse_print.py --org YOUR_CONTEST_ORG --scene rewrite
   python3 rehearse_print.py --org YOUR_CONTEST_ORG --scene boundary
   ```

   The harmless rewrite should give **REHEARSAL_READY** (exit 0) only if the live API snapshot shows no visible apps. The changed inequality gives **HOLD** (exit 2) even with an empty snapshot. Missing authorization gives **NO_DECISION** (exit 3). The command never prints, deploys, changes a resource or uploads the packet. Only one internal gateway GET is needed per run: `/v1/apps?org_slug=…&limit=1`. It discards app names/metadata and never sends the worksheet or its digest to Fly. The receipt reports the observation time; re-run immediately before a rehearsal rather than relying on yesterday's receipt.

## Observed contrast, not a simulated connector

At 07:06:59 and 07:07:02 UTC on 31 December 2026 an original executable ran inside the private contest Sprite. The read-only Fly Machines connector really returned an empty visible inventory in both runs. With the same connector and program, an equivalent rewrite returned **REHEARSAL_READY, exit 0**; changing `x² < 9` to `x² ≤ 9` returned **HOLD, exit 2**, with witnesses at +3 and −3 (false → true). Neither case sent a document, printed anything, or mutated a Fly resource. The program file itself was staged on the Sprite before the test.

The [sanitized results](sprite-rehearsal-results.json) omit account, app and gateway identifiers. No public reader needs another person's credentials or receipt database. The short demo deliberately renders the saved results over synthetic examples; it is not a recording of a real classroom and does not rely on a publicly exposed private Sprite.

### Rebuild and verify

Clone this repository, then run `python3 -m unittest discover -q` (42 unit tests) and `python3 build_rehearsal.py` (four small modules become one standard Python zipapp; no installer, package index or model). The build verifies 14 injected matrix cases in an otherwise empty directory and checks that a missing connector really returns NO_DECISION there. Neither local test is proof of a live Fly connection. Compare the SHA-256 of `boundary-bell-rehearsal.pyz` against the live receipt, then run the following in a Sprite you control with the scoped connector:

```sh
python3 boundary-bell-rehearsal.pyz --org YOUR_CONTEST_ORG --scene rewrite
python3 boundary-bell-rehearsal.pyz --org YOUR_CONTEST_ORG --scene boundary
```

The network adapter follows no redirects, has no direct-provider fallback, and reads no caller-supplied credential. A visible application holds rehearsal; a missing authorization yields NO_DECISION. Never change an actual production environment to make a sample match.

Official APIs: [Sprites 2 connector discovery](https://docs.fly.io/sprites/sprites-2/connectors), [list Fly Apps](https://docs.fly.io/api/machines/apps/list-apps), [contest requirements](https://fly.io/hackmas/).
