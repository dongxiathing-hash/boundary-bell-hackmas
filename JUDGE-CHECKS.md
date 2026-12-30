# The proof behind Boundary Bell
A missing equality sign can change the answer without changing a worksheet's appearance. Boundary Bell tests the meaning of the draft, not its punctuation. Try the [interactive fixture replay](https://dongxiathing-hash.github.io/boundary-bell-hackmas/demo/preview.html). The evidence in this update is public GitHub data and local acceptance testing, **not a claim of a hosted Fly connector run**.

| Change | Agent's decision | Why |
|---|---|---|
| Rewrite two integer inequalities equivalently | CLEAR | All 33 declared integer assignments agree. |
| Change `x² < 9` to `x² ≤ 9` | HOLD | Witness: x=3. |
| Expand the integer domain | HOLD | x=7 is now in scope. |
| Delete a question | HOLD | The packet is incomplete. |
| Change wording | HOLD | The agent sends unverified prose to a teacher, not a release. |
| Rewrite a real-domain condition equivalently | CLEAR | Critical points and intervening intervals agree. |
| Include only previously excluded irrational endpoints | HOLD | An isolating interval for a root of x²−2 gives an exact witness. |

[Download the auditable source and acceptance bundle](boundary-bell-judge-source.zip). No credentials, external Python dependencies or live accounts needed for the local tests. Unpack, then run `python -m unittest -v test_delivery test_stage` and `python build_service.py`. Open `evidence/public-contract.html` for the clearly labeled, non-live receipt. It records seven tested changes and nine Git file objects at a pinned revision, checked independently of the fixture page. The original 34 tests and 124 independent symbolic comparisons were also rerun.

**How to tell live evidence apart:** hosted mode only accepts a new receipt from the native in-Sprite GitHub connector. A separate uncredentialed public-data run cannot activate it. Without a real connector, the production endpoint returns HTTP 503. Only the public synthetic cases can be shown; no input fields, access keys, repository directories or real classroom materials are exposed. The ready-to-run Sprite service uses an ephemeral disk, with its deterministic source bundle in the service definition so a cold restart can rebuild the agent. A $0.20/month compute limit is an operator-side guard, not a promise of platform availability or an accounting guarantee.

This update adds independently runnable software; the fixture replay is still not a substitute for a real hosted entry.

## Can the agent actually recover yesterday's approved sheet?
This [real, isolated one-character proposal](https://github.com/dongxiathing-hash/boundary-bell-hackmas/commit/cf482235e2eee62cbd3b337260aa13b1231c42a9) changes the **same path** from an approved draft, not a different file picked after the fact. Only the demonstration branch contains the intentional mistake. A clean replay of those two public Git revisions ran the persistence and recovery logic: CLEAR → HOLD at x=3 → restored all 264 previously approved bytes, and observing the same HOLD twice did not advance or duplicate the receipt. [Inspect the record](history-replay.json) or [run the verifier](verify_history.py) in this repository after `git fetch origin demo-restore-boundary`. Add `--live` **inside a legitimately connected Sprite** to reproduce via the native Fly GitHub connector. The published record is an anonymous public-Git replay, not a live Fly run.
