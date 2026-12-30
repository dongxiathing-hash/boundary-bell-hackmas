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
