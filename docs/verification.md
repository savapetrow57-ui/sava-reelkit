# Local verification (2027-01-01)

Initial release candidate tested on Linux / Python 3.12 with local FFmpeg.
GitHub Actions workflow is supplied but has not yet run on GitHub.

- Unit tests: 11 of 11 passed.
- Three synthetic shots: 6.00 s, 720×1280, 25 fps, H.264/AAC, full decode passed.
- Mixed landscape + vertical fixture, trimmed cuts, crop/pad, external pink-noise test signal and Cyrillic captions: 2.60 s, 1080×1920, 25 fps, H.264/AAC, full decode passed.
- Measured final test audio: approximately -16.31 LUFS, -6.63 dBTP.
- All 24 read-only catalog records parsed, no external code installed or executed.

Tests and sample sources are synthetic. These checks do not imply adoption or
production-readiness of third-party integrations. Visual review and listening
remain part of any real release.
