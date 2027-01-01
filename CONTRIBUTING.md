# Contributing to Sava ReelKit

1. Open a focused issue with expected behaviour and a reproducible manifest.
2. Use synthetic or explicitly redistributable fixtures. Never attach credentials,
   proprietary clips, or identifiable people's private footage.
3. Keep the offline path dependency-light. Add unit tests to tests/ and an
   integration fixture for rendering changes.
4. Run python3 -m unittest discover -s tests -v and the demo export in README.md.
5. Explain the change, limitations and actual verification in the pull request.

We welcome small fixes and useful feature proposals. External integrations
should be optional, documented, licensed, pinned to a reviewable revision and
disabled by default. Don't install external scripts from the catalog automatically.
