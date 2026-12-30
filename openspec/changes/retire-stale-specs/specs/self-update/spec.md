# Spec Delta

## REMOVED Requirements

### Requirement: The source update touches only Factotum's own checkout
**Reason**: Factotum no longer updates its own checkout; it is installed and upgraded by Homebrew.
**Migration**: Upgrade with `brew upgrade factotum` (or `factotum-beta`); see the `release-channels` spec.
