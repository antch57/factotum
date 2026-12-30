# Tasks

Branch `feat/factotum-bar` from current `origin/beta`; PR into `beta` (squash). The `feat` commits cut a beta prerelease, so the merge waits for the user. Tests first in every group: write the group's tests, watch them fail for the right reason, then make them pass. Read `brief.md` first. Test budget: at most 8 new Python tests and 4 mod tests. Each spec scenario maps to one test, a table row, or the manual check named below.

## 1. Connector names and the state check (Python)

Commit: `feat(launch): check each connector's state for the factotum bar`

- [x] 1.1 Write these tests in `tests/test_core.py`, in a new `BarTests(CoreTestCase)` class that borrows `load`, `make_client` and `stub` from `LaunchTests` (4 tests). Never subclass a class that has test methods: unittest re-runs them and inflates the count. Group 2's 3 new tests join this same class:
  - names: one table test for "Order, repeats and cleaning", plus a `subTest` for "Broken files give no names quietly"
  - `connector-state` maps words and hides error text: one stub `claude` script answering `connected`, `needs-auth`, `failed` and `pending`, with an `error` holding `s3cret`. Covers "Each status maps to its word" and "Error text is never printed".
  - the quiet command: the stub records its argv and every stdin line. Covers "The command and input are quiet".
  - the stuck stub: it never answers; patch the limit constants short. Covers "A stuck or missing claude gives an empty answer".
  - The stub is a small Python script written into `self.home / "stubbin"`. It reads stdin lines and answers `control_request` lines with a `control_response` whose `response.mcpServers` is the fixed list. No real `claude`.
- [x] 1.2 In `factotum.py`:
  - move the connector-file list out of `claude_launch()` into `mcp_files(client)`, and use it there
  - add `bar_names(client)` (design D2)
  - add `connector_state(client)`, which prints the JSON and returns 0 (design D3)
  - add the hidden `connector-state <client>` path in `main()` next to `hook`/`setup`, with the client name checked by `CLIENT_NAME` and the client folder, and `connector-state` added to `RESERVED`
  - add the constants `PROBE_WAIT = 20`, `PROBE_POLL = 2`, `PROBE_LIMIT = 25`, `CONNECTOR_NAME_MAX = 24`
- [x] 1.3 Run the full suite and `python3 scripts/package.py --check`; commit.

## 2. The `bar` setting and launch wiring (Python)

Commit: `feat(launch): load the factotum bar mod in the lead's session`

- [x] 2.1 Write these tests (3 new tests, plus 2 edits to existing tests):
  - launch: a client connector file with `jira` holding `s3cret` in `url`, `headers` and `env`. Assert `--plugin-dir <ROOT>/mods/factotum-bar` and the exact `FACTOTUM_BAR` (`client`, `connectors`, `check` = `[sys.executable, str(SCRIPT), "connector-state", "acme"]`), and that `s3cret` is absent. Covers "The flag and the variable are added" and "Tokens stay out of the variable". Read `FACTOTUM_BAR` by patching `os.execv` on the loaded module; `lead_command()` alone does not set it.
  - `bar: false` adds neither the flag nor the variable. Covers "Off adds neither".
  - `config` shows `bar` as `true` from `built-in`. Covers "config shows the default".
  - Edit, asked for here: add `{"bar": "no"}` to the table in `test_wrong_typed_settings_give_one_line_errors`. Make `test_wrong_typed_status_line_says_true_or_false` loop over `status_line` and `bar`. Covers "A wrong-typed value stops with one line".
  - "The status line still names the client" is covered by the existing `test_status_line_names_the_client` (the bar is on by default). No new test.
- [x] 2.2 In `factotum.py`:
  - add `"bar"` to `KEYS`
  - add a type check in `load_settings()` (`"%s: bar must be true or false"`)
  - add `rows.append(("bar",) + nearest("bar", True))` in `resolve()`
  - in `claude_launch()`, append `--plugin-dir` when `bar` is true
  - in `launch()`, set `os.environ["FACTOTUM_BAR"]` just before `os.execv`, only when `bar` is true (design D2)
- [x] 2.3 Run the full suite and the package check; commit.

## 3. The mod and its packaging

Commit: `feat(bar): draw the client and connector states above the prompt`

- [x] 3.1 Write `mods/factotum-bar/tests/bar.test.ts` (4 tests; stub `env.get`, `process.run` and `session.start` the way `brief.md` says):
  - draws `factotum: acme` and `connectors: jira, datadog` before any check, then `connectors: jira ok, datadog reauth, github not connected, slack` after a check prints words. Covers "Client and connectors without state" and "Words follow names".
  - `connectorText` table: the cap (`a`..`f` gives `connectors: a, b, c, d +2 more`) and no connectors (`''`). The drawn row then holds only `factotum: acme`. Covers "More than four connectors" and "No connectors".
  - no variable draws nothing of its own, and a check whose process cannot start leaves `connectors: jira`. Covers "No variable, no row" and "A failed check shows names alone".
  - no overlap: while one `process.run` is pending, a timer tick starts no second one. Covers "No overlap".
- [x] 3.2 Write `mods/factotum-bar/.claude-plugin/plugin.json` (name `factotum-bar`, version `0.0.1`, description), `hooks/hooks.json` (`"modules": ["./register.js"]`) and `hooks/register.js` (design D1 and D4). Add `mods/factotum-bar/.claude-plugin/types/` and `mods/factotum-bar/tsconfig.json` to `.gitignore`.
- [x] 3.3 Python checks (1 new test, 1 edit):
  - In `tests/test_package.py`, add a test that `mods/factotum-bar/.claude-plugin/plugin.json` names `factotum-bar` and `hooks/hooks.json` lists `./register.js`. Covers "The shipped mod folder is a valid plugin".
  - Edit, asked for here: add `assertIn` lines for `mods/factotum-bar/hooks/register.js` and `mods/factotum-bar/.claude-plugin/plugin.json` to `test_build_contains_installable_source_files`. Covers "The release archive holds the mod". `scripts/package.py` needs no change: it archives every tracked file.
- [x] 3.4 Verify locally (CI has no `claude`): `claude plugin validate mods/factotum-bar` passes and lists `hooks: session.start, ui.render{component=AbovePrompt}`, and `claude plugin test mods/factotum-bar` shows `4 pass`. Paste both outputs in the PR summary. Run the full Python suite and the package check; commit.

## 4. Docs

Commit: `docs(bar): describe the factotum bar and its bar setting`

- [x] 4.1 Update:
  - `docs/reference/settings.md`: the table row for `bar`, the wrong-type row, the nearest-value list, and the sample `config` output
  - `docs/reference/files.md`: `mods/factotum-bar/` in the install tree, and the `FACTOTUM_BAR` variable
  - `docs/harness.md` and `DESIGN.md`: the launch adds `--plugin-dir` and the variable; the bar runs `connector-state` about once a minute
  - `docs/guides/connectors.md`: a "Check it" note about the bar's words and what `reauth` and `not connected` mean
  - `docs/reference/commands.md`: no entry, because `connector-state` is internal
- [x] 4.2 Run `zensical build --clean --strict` if it is installed (CI runs it), the full suite and the package check; commit.

## 5. Manual check (the user)

- [ ] 5.1 After the beta prerelease, follow the spec's "Manual check in a real session":
  - a scratch client with a `broken` server
  - `factotum scratch fresh`
  - the row shows `factotum: scratch` at the left and `connectors: broken`, then `connectors: broken not connected`, at the right
  - `/plugin` lists `factotum-bar`; a plain `claude` session does not
  - quit, then check that no `connector-state` process is left (`pgrep -f connector-state`)

## Follow-ups (not build tasks)

- Before the PR: run the `superpowers:requesting-code-review` skill and fix Critical and Important findings.
- Push, PR and merge wait for the user.
- After merge: archive the change with a `chore(openspec)` commit.
