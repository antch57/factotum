## MODIFIED Requirements

### Requirement: One deployment carries both channels
Every Pages workflow run SHALL build the stable docs from `main` and the beta docs from `beta`, place them at the site root and under `beta/`, and upload one artifact for one deployment. This holds whether the run was started by a push to `main`, a push to `beta` or by hand.

#### Scenario: A push to beta deploys both channels
- **WHEN** a push to `beta` starts the Pages workflow and the run succeeds
- **THEN** `https://antch57.github.io/factotum/beta/` serves the beta docs and `https://antch57.github.io/factotum/` still serves the stable docs

#### Scenario: A push to main keeps the beta docs
- **GIVEN** the Pages workflow on `main` is the version from this change
- **WHEN** a push to `main` starts it and the run succeeds
- **THEN** both the root and `/beta/` are served from that run's single deployment

#### Scenario: The workflow uploads one artifact
- **WHEN** `.github/workflows/pages.yml` is read
- **THEN** it triggers on pushes to `main` and `beta` and on `workflow_dispatch`, and uploads one Pages artifact from `site` after placing the beta build in `site/beta`

### Requirement: Every page has a version switcher
Every page of both channels SHALL show a version switcher with exactly two entries, `stable` and `beta`, with the channel being read marked as current. Each entry SHALL be a plain link to its channel's home, so the switcher still works without JavaScript. All switcher text SHALL be lowercase.

#### Scenario: A stable page shows the switcher
- **WHEN** the generated HTML of any stable page is read
- **THEN** it has the switcher with `stable` marked current and a `beta` link to `https://antch57.github.io/factotum/beta/`

#### Scenario: A beta page shows the switcher
- **WHEN** the generated HTML of any beta page is read
- **THEN** it has the switcher with `beta` marked current and a `stable` link to `https://antch57.github.io/factotum/`

### Requirement: Switching keeps the reader on the same page when it exists
With JavaScript on, choosing the other channel SHALL open the same page path in that channel when it exists there, and that channel's home when it does not.

#### Scenario: The page exists in the other channel
- **GIVEN** the reader is on `https://antch57.github.io/factotum/guides/plugin/` and `/beta/guides/plugin/` exists
- **WHEN** they choose `beta` in the switcher
- **THEN** the browser opens `https://antch57.github.io/factotum/beta/guides/plugin/`

#### Scenario: The page is missing in the other channel
- **GIVEN** the reader is on a beta page whose path does not exist in the stable docs
- **WHEN** they choose `stable` in the switcher
- **THEN** the browser opens `https://antch57.github.io/factotum/`

### Requirement: The beta docs are labelled
Every beta page SHALL show a lowercase banner that says these are the beta docs and links to the stable docs root, and the beta site's name SHALL read `factotum beta`. Stable pages SHALL NOT show the banner.

#### Scenario: A beta page shows the banner
- **WHEN** any page under `/beta/` is opened
- **THEN** it shows the beta banner with a working link to `https://antch57.github.io/factotum/`, and the header names the site `factotum beta`

#### Scenario: A stable page has no banner
- **WHEN** any page at the site root is opened
- **THEN** it has no beta banner and the header names the site `factotum`

### Requirement: Each channel has its own site URL and edit links
The beta build SHALL use `https://antch57.github.io/factotum/beta/` as its site URL and edit links on `beta`. The stable build SHALL use `https://antch57.github.io/factotum/` and edit links on `main`. The repository SHALL be written literally as `antch57/factotum` in the tracked `zensical.toml` and the helper; the helper and the workflow SHALL take no owner or repository argument.

#### Scenario: Prepared beta config
- **WHEN** a docs tree copied from the tracked `zensical.toml` is prepared for the beta channel
- **THEN** its config has site name `factotum beta`, site URL `https://antch57.github.io/factotum/beta/`, edit URI `edit/beta/docs/` and repository URL `https://github.com/antch57/factotum`

#### Scenario: Prepared stable config
- **WHEN** a docs tree copied from the tracked `zensical.toml` is prepared for the stable channel
- **THEN** its config has site name `factotum`, site URL `https://antch57.github.io/factotum/` and edit URI `edit/main/docs/`

#### Scenario: The switcher URLs come from the run
- **WHEN** a docs tree is prepared for either channel
- **THEN** its generated template holds `https://antch57.github.io/factotum/` and `https://antch57.github.io/factotum/beta/` as the two channel homes

#### Scenario: The helper refuses an owner argument
- **WHEN** `scripts/docs_site.py` is run with `--channel stable --tree <tree> --owner o --repo r`
- **THEN** it exits non-zero without changing the tree

#### Scenario: The tracked config has no placeholder
- **WHEN** the tracked `zensical.toml` and `.github/workflows/pages.yml` are read
- **THEN** `zensical.toml` contains neither `OWNER` nor `REPO`, its `repo_url` is `https://github.com/antch57/factotum`, and `pages.yml` contains neither `--owner` nor `--repo`

### Requirement: Preparation leaves tracked files alone and refuses conflicts
The channel preparation SHALL change only the checked-out copy used for the build, and only its config and generated template folder, never the docs pages. It SHALL stop with an error and a message, without building, if the tree already sets a theme `custom_dir` or has a `docs/beta` folder that would collide with the beta path.

#### Scenario: Docs pages are not rewritten
- **GIVEN** a docs tree with a page holding the text `https://github.com/antch57/factotum`
- **WHEN** it is prepared for either channel
- **THEN** that page is byte-for-byte unchanged

#### Scenario: A tree with its own custom_dir is refused
- **GIVEN** a docs tree whose config already sets `custom_dir`
- **WHEN** it is prepared for either channel
- **THEN** preparation exits non-zero and names `custom_dir`

#### Scenario: A tree with docs/beta is refused
- **GIVEN** a docs tree with a `docs/beta` folder
- **WHEN** it is prepared for the stable channel
- **THEN** preparation exits non-zero and names `docs/beta`
