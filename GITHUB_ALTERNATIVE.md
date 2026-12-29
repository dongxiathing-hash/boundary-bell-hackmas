# Optional no-Box route: a single GitHub identity for code, Fly login and connector
Use this alternative if you want to enter the main contest without granting Box account-wide access. **You must still create or sign into Fly, approve the real GitHub connector, meet the terms, supply the public demo and post on an accepted social platform.** Do not claim the Box prize/path if it was not implemented on a real Sprite.

The archive already puts `github_check.py` and `test_github.py` alongside `agent.py`. The implementation uses only standard Python plus the included modules.
- Publicly publish only the sanitized demo repository after owner approval; it needs the synthetic `examples/` files. Never use private academic, employer or work repositories as a demo.
- On your real Fly Sprite, find/connect the **GitHub** provider for the correct account using Fly's [official discovery instructions](https://docs.fly.io/sprites/sprites-2/connectors). Review the actual OAuth scopes and Sprite access policy: choose only the intended test repo, name/label, and read-only routes if those restrictions are available. Do not auto-grant broad personal or school repo access. If the presented consent is broader than the owner is comfortable with, stop or use a dedicated demo account. No GitHub PAT or password belongs in the Sprite.
- The adapter only performs GET of one branch ref, then two Markdown contents at that immutable commit through `connector.gateway_base_url`. It does not call GitHub directly and does not trigger CI or write issues. If the connector refuses the required paths, it stops rather than falling back to public API access and calling that contest-compliant.
- In the deployed source folder, replace OWNER/REPO with your public test repo and confirm its default branch:
```sh
python3 -m unittest discover -v
python3 github_check.py OWNER/REPO --ref main --reference examples/reference.md --draft examples/draft-boundary.md --db /home/sprite/boundary-gh.sqlite
```
Expect exit code 2 (HOLD) with x=3. For a separate check, pass `--draft examples/draft-rewrite.md` and expect CLEAR, exit 0. For a full last-printable regression, on the owner-authorized repo make two revisions of **the same** draft path and run after each, first CLEAR then HOLD, then use `agent.py recover STREAM OUTPUT --db ...` (STREAM comes from the receipt). Do not claim this last scenario ran remotely unless it did.
- Public demo and social publication use steps 7 and onward in DEPLOY.md / 中文参赛交接; put **GitHub** in the form's connector field if that is what actually ran. It is not necessary to open Box for this alternative. The public replay is fixture-only; attach a true live GitHub run receipt/video (strip any unrelated personal identifiers). 
- Official endpoint specifications: [GitHub get a reference](https://docs.github.com/en/rest/git/refs#get-a-reference), [repository contents](https://docs.github.com/en/rest/repos/contents#get-repository-content).
- Local validation: native Dot-only implementation; three gateway-contract/bad-input tests, deterministic synthetic data; no live provider token, deployment, registration or fee.

## New: unattended reference anchoring (v3)
Pass `--trusted-commit TEACHER_APPROVED_FULL_SHA` to read the reference at that exact historical commit rather than a moving branch. Use a verified 40-hex commit, never a guessed value. The draft is read from the current selected branch commit. For bounded unattended checking add `--cycles 6 --interval 300`; multi-cycle runs require a trusted anchor. Duplicate unchanged commits do not emit duplicate CHECKED logs. If the reference pin is lost or denied, the run stops giving new release decisions.
