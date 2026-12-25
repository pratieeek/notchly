# Security Policy

## Reporting a vulnerability

Please report security issues privately through GitHub Security
Advisories on this repository ("Security" tab → "Report a
vulnerability") rather than opening a public issue. You should get a
response within a few days.

## Scope

These helpers run entirely as your normal user, with no root, no
network access, and no credentials. Anything that lets a script
argument, file name, or calendar entry execute arbitrary code, or that
leaks local data off the machine, is in scope.

## Supported versions

Only the latest release on the `main` branch is supported.

## Update integrity (v2.6)
Releases are built by GitHub Actions from tagged source; verify the
release tag matches VERSION and download only from the official repo.
Update check is opt-in and never auto-installs.
