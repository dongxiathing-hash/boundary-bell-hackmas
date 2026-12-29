# Run a real connector acceptance test, then decide whether to publish

**Status of this package:** local program and simulated connector tested. No real credentials were used. No deployment or entry has been made. A fixture replay or a mocked gateway alone does **not** satisfy Fly's contest requirement.

1. The entrant signs into [Fly Free](https://fly.io/app/sign-up/?plan=free). Email, Google or GitHub are supported. Confirm your own eligibility, limits and billing in the dashboard. As of 2026-12-29 Fly advertised **a seven-day $1 welcome credit with no card**, and $5 monthly only after adding a card; usage can go beyond a free allowance depending on the plan. See [current plan](https://fly.io/pricing?view=full). Do not add a card or buy credits merely to try this. If an existing account requires payment, stop and decide with the owner. No external model is needed.
2. Create a disposable [Box Individual](https://www.box.com/pricing/individual) account, or choose a dedicated test account you own. Upload **only** the package's `examples/reference.md` and `examples/draft-rewrite.md` as two separately named files. Record the numeric file IDs (not public share URLs). Keep them private. No Box versions-history endpoint, paid publishing, or Box developer API key is required by this program.
3. Use Fly's [Sprites 2 quickstart](https://docs.fly.io/sprites/quickstart) with an authorized organization, in the contest window. The following names are placeholders; operate as an individual, not on behalf of a university or employer.
```sh
ORG=YOUR_ORG
S=boundary-bell
fly sprites create -o "$ORG" "$S" --skip-console
# From this repository's root; supported syntax: fly sprites file push --recursive ./dist/ /srv/app/
fly sprites file push -o "$ORG" -s "$S" -p --recursive ./ /srv/boundary-bell/
fly sprites exec -o "$ORG" -s "$S" -- sh -lc 'cd /srv/boundary-bell && python3 -m unittest -v'
```
If your CLI places the source directory below the target, locate `agent.py` and use that path instead. For the hackathon, finish the build **on the Sprite within the event**: run the acceptance below, supply/verify a fresh synthetic regression using actual Box file versions, and correct any integration issues there.
4. In Fly dashboard, choose the organisation → Sprites → Connectors → Box → OAuth. The [Fly connector notes](https://fly.io/sprites/ecosystem/) explain that the provider grants **root_readwrite** for all files the Box account can access, even if we only request downloads. Grant the connector solely to the intended Sprite (only this unique name/prefix or a unique label; disable blanket access), save policy, then verify the account and ability to use it with `sprite-env connectors find box` **inside** the Sprite. Do not paste tokens, signed download links, or credentials into this code. No command below changes Box files.
5. Run a real read. Both source IDs must be positive, numeric, different and point to UTF-8 Markdown in the supported format. In a shell **inside** the Sprite:
```sh
cd /srv/boundary-bell
python3 agent.py box REFERENCE_ID DRAFT_ID --db /home/sprite/boundary-receipts.sqlite
```
The first CLEAR demonstrates the connector and receipt store. In the **dedicated** Box UI, as the account owner, upload a new version of the **same** draft file using `examples/draft-boundary.md` if version upload is available. Rerun the same command. Expect HOLD and x=3 as the first witness. If a Box interface will not replace the file, an alternative **independent** check is to upload `draft-boundary.md` as a third file and run `box REFERENCE_ID NEW_DRAFT_ID`: check HOLD and the witness, but do **not** claim that third file demonstrates continuity of the original stream. You can recover the last accepted exact bytes with `python3 agent.py recover box:REFERENCE_ID:DRAFT_ID /home/sprite/recovered-packet.md --db /home/sprite/boundary-receipts.sqlite`; use an output that does not exist. The SQLite file now contains private approved worksheet text as well as receipts. Save a non-sensitive local screenshot or digest of the two outcomes; never publish Box IDs or local receipts from private documents. Account availability/allowlisted endpoints may vary; on a denial, do not report a successful live integration.
6. For a bounded watcher while the Sprite is awake, calculate the SHA-256 of the known teacher-approved original independently, verify the Box file is that original, then use `python3 agent.py watch REFERENCE_ID DRAFT_ID --trusted-sha256 TEACHER_APPROVED_SHA256 --db /home/sprite/boundary-receipts.sqlite --interval 300 --cycles 6`. This anchor is mandatory for repeated cycles. If the reference changes, the agent reports NO_DECISION rather than releasing a compromised version. The worker reads only the selected pair; it cannot alter Box. A poller is not a guarantee of real-time delivery after suspension, and it can consume compute. Running one check on demand is enough to exercise the live path.
7. The demo service is safe to expose by design because it serves **only** known synthetic cases. Verify locally first. Only if the owner chooses public publication:
```sh
fly sprites services register -o "$ORG" -s "$S" http --port 8080 -- python3 /srv/boundary-bell/agent.py serve-demo --bind 0.0.0.0 --port 8080
fly sprites config update -o "$ORG" "$S" --url-auth public
fly sprites info -o "$ORG" "$S"
```
Inspect the actual URL from the command; privately verify the public demo, click both HOLD/CLEAR examples and confirm `/receipt/boundary` works while `/box` is 404. Never serve the repository directory itself with a generic static server. Choose only intentionally public code/assets for the GitHub repo. Truly private files and the receipt database must not be uploaded. The public URL, public GitHub repo and tagged public post are separate contest requirements.

Official references: [find a connector without putting the credential on the Sprite](https://docs.fly.io/sprites/sprites-2/connectors) · [Fly announces Box's connector](https://fly.io/changelog/more-sprites-connectors-nebius-box-and-nscale/) · [Box file metadata](https://developer.box.com/reference/get-files-id/) · [Box file download](https://developer.box.com/reference/get-files-id-content/) · [CLI file copy](https://docs.fly.io/flyctl/cmd/fly_sprites_file_push) · [Hack-mas](https://fly.io/hackmas/).

**Acceptance before submission:** two observed, actual Box decisions; tests run on Sprite; public demo opens without login; public code and public social post exist; entrant authorizes name/email and competition terms. Do not submit these placeholders as proof.
