# Security

This is an early development release, not a sandbox for hostile media.
Use only trusted local files and a maintained FFmpeg build. ReelKit doesn't use
shell=True, requires local asset paths within the project, and refuses an
existing output directory. FFmpeg and media codecs still have their own security
surface, so run untrusted material in an isolated, restricted environment.

No API keys are needed. Do not commit .env files, private assets, access tokens
or rendered private output. For vulnerabilities, use GitHub's private security
advisory mechanism if enabled; do not put secrets or exploit material in public issues.
