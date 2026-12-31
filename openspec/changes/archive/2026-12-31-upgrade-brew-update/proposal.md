# Proposal

## Why

`factotum upgrade --beta` right after a release reported the old version as already installed: brew's
own auto-update is throttled, so the tap had not been refreshed.

## What Changes

- `factotum upgrade` runs `brew update` before `brew upgrade`, and stops if the update fails.

## Capabilities

### Modified Capabilities

- `version-upgrade`: refresh Homebrew before upgrading.
