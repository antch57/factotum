# pre-push-review Specification

## Purpose

Once per change, before its pull request is opened, the lead runs a code review and a security review in parallel, each by its own specialized group, and opens the pull request only when both are clear; later pushes of fixes that address review or CI findings do not run them again. Once the pull request has merged and every task is ticked, the lead always archives the change. This capability states that gate, the archive step, and how the lead, the roles and the docs carry them.

## Requirements

### Requirement: The lead sends both review groups in parallel

The built-in `flow.md` Finish step SHALL tell the lead to send the `review` and `security` groups in parallel, in one message. Text checks in this capability compare with runs of whitespace collapsed to one space. The always-on `lead.md` keeps only the `gate.review` rule and points at `flow.md`.

#### Scenario: Finish names both groups in parallel

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains ``send the `review` and `security` groups in parallel``
- **AND** it contains `one message, two Agent calls`

### Requirement: Security review runs on every change

The built-in `flow.md` Finish step SHALL state that the security review runs on every change, not only on changes that look security-relevant.

#### Scenario: No condition on the security review

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `it runs on every change`

### Requirement: The pull request waits for both reviews to be clear

The built-in `flow.md` SHALL make the pull request wait until both groups have reported `RESULT: done` with no Critical or Important finding left, and SHALL send such a finding to a build member as a fix that the raising group then checks. The push of the pull request SHALL still wait for the user's yes.

#### Scenario: Clear condition stated

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `no Critical or Important finding left`
- **AND** it contains `the group that raised it checks the fix`
- **AND** it contains `once per change, before its pull request opens`
- **AND** it contains `later pushes of fixes to an open pull request do not run them again`

### Requirement: Pushes of the branch wait for the reviews, with a narrow fix exception

The built-in `flow.md` SHALL state that no push of a change's branch happens before both reviews are clear. After the pull request opens, pushes of fixes that address review or CI findings within the reviewed files and behavior SHALL NOT re-run the reviews. Anything beyond that, or touching secrets, trust boundaries, command execution, dependencies or CI config, SHALL re-run both groups on the new changes before the push is offered.

#### Scenario: Push gate and exception bounded

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `No push of a change's branch, for a pull request or otherwise, before both reviews are clear`
- **AND** it contains `re-runs the `security` and `review` groups on the new changes before the push is offered`

### Requirement: The pull request records both reviews

The built-in `flow.md` SHALL tell the lead that the pull request summary names both reviews and their results.

#### Scenario: Trace line stated

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `the pull request summary names both reviews and their results`

### Requirement: Go mode offers both reviews

When every task of a change is ticked, the built-in `flow.md` Go mode SHALL tell the lead to offer the code and security reviews, not a single review.

#### Scenario: All-ticked hand-off

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `offer the code and security reviews`
- **AND** it does not contain `offer the review.`

### Requirement: The design role plans the step

The built-in design role SHALL tell the design group to put, in each change's `tasks.md`, a `## Workflow follow-up` bullet (not a checkbox) saying the lead will run review and security review in parallel once, before the pull request opens.

#### Scenario: Design prompt carries the step

- **GIVEN** a temporary home with no client role overrides
- **WHEN** the agents JSON is built for client `acme`
- **THEN** the `design` prompt, whitespace collapsed, contains `run review and security review in parallel once, before the pull request opens`

### Requirement: The security role covers every change and uses the shared scale

The built-in security role SHALL list every change before its pull request opens as a time it is used, and SHALL rank its findings as Critical, Important or Minor.

#### Scenario: Security prompt carries the rule and the scale

- **GIVEN** a temporary home with no client role overrides
- **WHEN** the agents JSON is built for client `acme`
- **THEN** the `security` prompt, whitespace collapsed, contains `Every change before its pull request opens`
- **AND** it contains `Critical, Important or Minor`

### Requirement: The review role knows it runs alongside security

The built-in review role SHALL say it runs alongside the security group once per change, before its pull request opens, and leaves exploit analysis to it.

#### Scenario: Review prompt names its partner

- **GIVEN** a temporary home with no client role overrides
- **WHEN** the agents JSON is built for client `acme`
- **THEN** the `review` prompt, whitespace collapsed, contains ``Once per change, before its pull request opens, you run alongside the `security` group``

### Requirement: User docs describe both reviews

The user docs SHALL describe the step before a pull request opens as a code review and a security review run in parallel by the `review` and `security` groups, on every change. These are checked in review, not by wording tests.

#### Scenario: A reviewer finds the step in the docs

- **GIVEN** the branch's `docs/concepts/workflow.md`, `docs/concepts/lead-and-roles.md`, `docs/security.md` and `README.md`
- **WHEN** the reviewer reads them
- **THEN** the workflow's review step names both groups running in parallel once per change, before its pull request opens, and pushes, pull requests and merges wait for the user
- **AND** the `security` row's "the lead calls it when" cell includes every change before its pull request opens
- **AND** no page says security review runs only when work touches secrets, trust boundaries or user data

### Requirement: The lead always archives a finished change

The built-in `flow.md` SHALL tell the lead to always archive a change once its pull request has merged into its target branch and every task in its `tasks.md` is ticked, without asking the user whether to. Its pull request rule SHALL point at that step instead of suggesting an archive.

#### Scenario: Archive is a standing step

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `always archive a change once its pull request has merged into its target branch`
- **AND** it contains `do not ask him whether to`
- **AND** it contains `archive the change (step 6 of the OpenSpec flow)`
- **AND** it does not contain `suggest archiving`

### Requirement: The lead never archives early

The built-in `flow.md` SHALL forbid archiving a change before its pull request has merged. It SHALL forbid archiving while any task in its `tasks.md` is unticked unless the user says in chat to archive with that task open, and otherwise SHALL tell the lead to name the open tasks to the user.

#### Scenario: Early archive ruled out

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `Never archive before the merge or while a task is unticked`
- **AND** it contains `unless he says in this chat to archive with that task open`
- **AND** it contains `tell him in one line which tasks are open`

### Requirement: The archive lands as its own chore pull request

The built-in `flow.md` SHALL have the archive made on a new ``chore/archive-<change>`` branch from the updated target, committed as ``chore(openspec): archive <change>``, and proposed as a small pull request into the same target whose push, pull request and merge wait for the user's yes like any other.

#### Scenario: Branch, commit and pull request stated

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `chore/archive-<change>`
- **AND** it contains `chore(openspec): archive <change>`
- **AND** it contains `wait for his yes, like any other`

### Requirement: The archive keeps only the OpenSpec artifacts

The built-in `flow.md` SHALL tell the lead that the archive commit drops the change's `brief.md`, sets `retire_capabilities: true` in the change's `.openspec.yaml` before archiving when a spec would be left empty, and checks the living specs with `openspec validate --specs --strict`.

#### Scenario: Archive mechanics stated

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains ``drops `brief.md` ``
- **AND** it contains `retire_capabilities: true`
- **AND** it contains `openspec validate --specs --strict`

### Requirement: The wrap-up summary leaves only the archive merge

The built-in `flow.md` wrap-up summary SHALL list the archive pull request's merge, not the archive itself, as what is left for the user.

#### Scenario: Summary wording

- **WHEN** the built-in `flow.md` is read with whitespace collapsed
- **THEN** it contains `the archive pull request to merge`

### Requirement: User docs describe the archive step

The user and contributor docs SHALL say the lead always archives a change after its pull request merges and every task is ticked, as its own ``chore(openspec)`` pull request, and never before the merge. These are checked in review, not by wording tests.

#### Scenario: A reviewer finds the archive step in the docs

- **GIVEN** the branch's `docs/concepts/workflow.md` and `AGENTS.md`
- **WHEN** the reviewer reads them
- **THEN** the workflow's archive step says the lead always archives once the pull request has merged and every task is ticked, on its own ``chore/archive-<change>`` pull request whose merge waits for the user
- **AND** it no longer says the archive is a step for the user
- **AND** the `AGENTS.md` OpenSpec bullet says to always archive after merge with a ``chore(openspec)`` commit on its own branch and pull request
