# Boundary Bell
**A personal print gate for math worksheets. A redline tells you what changed; a witness tells you why it matters.**

Someone copies `x² < 9` as `x² ≤ 9`. Both versions look plausible. Boundary Bell returns **x = 3: false in the reference, true in the draft**. It refuses to update the last-printable receipt. Replacing `2x + 2 ≤ 10` by `x ≤ 4` passes without another notification.

[Open the offline, self-contained demo](demo/preview.html). [One real, reproducible fixture receipt](demo/receipt-boundary.json). No student data, API keys, third-party model or AI inference at runtime. All exercises are synthetic originals written for this entry.

## Live Fly Sprite: what was actually run

[Watch the short demo](https://dongxiathing-hash.github.io/boundary-bell-hackmas/sprite-rehearsal-demo.mp4) · [See the two observed results](sprite-rehearsal-results.json) · [Reproduce the run](FLY-REHEARSAL.md).

On 31 December 2026 the same small Python program actually ran twice on a Fly Sprite. A **read-only Fly Machines connector** checked for visible apps before each synthetic worksheet rehearsal; both requests returned an empty scoped view. An equivalent rewrite was ready to rehearse (exit 0). The edit from `x² < 9` to `x² ≤ 9` was held (exit 2): at **x = 3**, false became true. The agent neither sent a worksheet nor changed a Fly resource in either run. An empty connector view is **not** proof that an entire production fleet is empty. This is a rehearsal, not permission to print.

The [single-file release](boundary-bell-rehearsal.pyz) was hash-checked on the Sprite. No Box, GitHub connector, student-data access or paid model API was used for these two runs. The demo ends with a readable rendering of the recorded receipt; it is not footage of a teacher or a classroom.

## Version 3 — exact bounded real intervals

The earlier integer engine remains unchanged in scope. V3 also accepts `Domain: reals -3..3` (rational endpoints such as `-1/3..4`). For real polynomials, CLEAR means complete sign-cell equivalence, not dense sampling. See [the mathematical argument and limits](PROOF.md).

    python3 agent.py demo irrational
    python3 agent.py demo realrewrite

The first returns an exact algebraic-root certificate for a missed inequality endpoint (x² < 2 becomes x² ≤ 2). The second proves the rewrite equivalent on the entire declared interval. The public HTML now offers seven cases. The older 22.5-second animated introduction covers the original integer cases; the new real receipt and poster show the added capability.

For unattended checks, V3 requires a teacher-approved trusted reference anchor: a full GitHub commit or a Box file SHA-256. See the deployment guides. The anchor is independent of changes to the draft. Never let a mutable source branch silently redefine your reference.

## Run it in two minutes
Python 3.10+; the agent and its 42-unit-test suite require only the standard library. The optional developer-only browser and SymPy oracle checks have separate local dependencies.

    python3 -m unittest -v
    python3 agent.py demo boundary
    python3 agent.py local examples/reference.md examples/draft-rewrite.md --db demo.sqlite
    python3 agent.py local examples/reference.md examples/draft-boundary.md --db demo.sqlite
    python3 agent.py recover local-packet restored-worksheet.md --db demo.sqlite
    python3 agent.py serve-demo --port 8080

The fourth command exits **2 intentionally**, meaning HOLD. Open http://127.0.0.1:8080 to replay any of seven cases. Or open `demo/preview.html` directly without a network connection. Each card comes from the same checker as the real worker. It does **not** assert that the Sprite or Box has been connected. `demo/receipt-boundary.json` lists the two witnesses +3 and −3; 33 integer/question pairs were checked.

## How the optional Box worksheet workflow works
1. Reads **two pinned Box files**: the trusted teacher's reference and the proposed revision. Versions are checked both before and after both downloads. A missing/revoked connector, changing version, malformed file or unsupported expression cannot yield CLEAR.
2. Compares question IDs, normalized whitespace-only prose, declared domains, and exact rational comparison results over every integer in each declared finite domain. A changed domain or prose goes to human review even if its arithmetic still passes. Questions may move; missing or extra IDs never silently pass.
3. Writes a content-addressed decision receipt to **private SQLite on the Sprite**. For a CLEAR decision, it saves the exact accepted UTF-8 draft bytes in the same transaction; `recover` rechecks their hash and writes a new file without overwriting an existing one. This works even when you can no longer access a paid cloud version-history feature. Treat the database as a private copy of the worksheet. Only CLEAR can advance that packet's last-printable pointer. HOLD leaves it untouched. Repeated identical reads do not accumulate duplicate receipts. Exit 3 means no current decision; **do not print a new draft on the strength of an old receipt**. The CLI is a preflight gate, not a physical printer controller.
4. A public demo route only replays bundled, synthetic source pairs. It cannot fetch live Box files, enable a connector, publish, or open your receipt database. Public and author workflows deliberately have separate entry points.

### A real limit, not a footnote
Boundary Bell is not an OCR engine, a full natural-language mathematician, or a universal equivalence prover. It checks bounded, structured integer or polynomial-real propositions. It does not decide whether the original problem was correct. Integer agreement alone is **not** real agreement; the separate real-domain mode checks exact sign cells and roots. Numbers not mentioned in supported expressions and changes in narrative wording are not silently interpreted. The reference file must remain trusted, and a human decides whether a HOLD reflects an error or an intended edit. This is an inspectable rule-based personal agent, not an LLM-backed chat app.

## Input
Save two UTF-8 Markdown files in this narrow format (no preamble). Consecutive sections are allowed:
```text
## Snowline
Does the score x unlock a snowflake badge?
Domain: integers -6..6
If: x^2 < 9
```
The `If:` line supports a single variable x, comparisons (including chains), +, −, *, /, abs, bounded nonnegative literal powers, parentheses, and ASCII/Unicode comparison signs. Use `x^2`, not superscript glyphs in the input. Maximum 24 questions, 401 integers per interval, and 96 KiB per file. Undefined or overly complex expressions are held. A stable question ID is essential; prose may be English or Chinese. Whitespace can reflow without forcing approval.

## Already using GitHub? Skip Box
The optional [GitHub connector route](GITHUB_ALTERNATIVE.md) uses one read-only worker path in the same public demo repo, pins both documents to the same commit, and requires no Box account. It targets the general awards, not a Box partner submission. Validate the real connector first.

## Box on a real Fly Sprite
See [DEPLOY.md](DEPLOY.md) for the operator checklist. Only the Box OAuth gateway is used; Box credentials never belong on the Sprite. No Box AI, paid API, model subscription or Codex process is used by the app. The private CLI requests only GET file metadata and GET file content. **The Fly Box OAuth grant itself is account-wide read/write**, even for read-only applications. Use a dedicated new test Box account with only these synthetic documents; do not grant your real-school or employer Box account.

## Repository map
- `core.py`: parser, exact arithmetic, acceptance predicate and witness selection; no arbitrary `eval`.
- `realcheck.py`: exact real polynomial sign-cell certificate; supported scope and proof in PROOF.md.
- `runtime.py`: Sprite connector discovery, two-file consistent read, receipt ledger.
- `agent.py`: local, Box, bounded watch, fixture replay and public-only demo commands.
- `web.py`, `scenes.py`: the web print desk, fixture generator.
- `test_agent.py`: result, policy, CLI, connector-contract and deterministic property checks.
- `examples/`, `demo/`: original input pairs and derived outputs. No real external account content.

### Optional developer rechecks
The 42 Python tests above run without external Python packages. If installed independently: `node test_web.cjs` checks the static demo controls; `python3 verify_real_oracle.py` uses SymPy as an independent oracle and writes `oracle-recheck.json` (or a chosen path); `python3 test_browser_local.py --chrome /path/to/chrome-headless-shell` uses Playwright and Chrome and writes only temporary screenshots unless `--out` is provided. No model or network calls are involved. Replays are local evidence, not live Fly deployment.
