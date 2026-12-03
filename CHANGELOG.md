# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.17.13] - 2026-12-03

### Changed
- Bind the scion-sdk import-path test to its requirement with the spec marker.

## [0.17.12] - 2026-12-03

### Changed
- Record the scion-sdk import-path adoption row; imports already resolve on the 0.14 floor and the bound test passes.

## [0.17.11] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [0.17.9] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; `uv.lock` relocked.

## [0.17.7] - 2026-10-24

### Fixed
- The console script is named adguard-home-agent (the fleet name serve resolves) and mappings/source.yaml declares the ontology source the release generates from.

## [0.17.6] - 2026-10-24

### Changed
- Central connector migration: requires `agent-connector-sdk>=0.5.4`; server bootstrap, version, containers, ontology artifacts, security scaffold and pre-commit config are provided centrally.

## [0.17.5] - 2026-10-23

### Changed
- Requires `agent-connector-sdk>=0.4.1`; data sources are declared in code (`connector_sources`).

## [Unreleased]

- The client is now built on the SDK governed HTTP client (`BaseApiClient`); the own `requests` session and pin are removed. 429 backoff comes from the SDK.

## [0.17.1]

### Security
- TLS now comes from the SDK `resolve_tls_profile`: verification is always on, a per-instance CA is set with `ADGUARD_CA_BUNDLE`, and the insecure-request warning is no longer silenced. `ADGUARD_SSL_VERIFY` is removed.

### Added
-

### Changed
-

### Fixed
-

## [0.2.55] - 2026-04-29

### Added
- Initial release
