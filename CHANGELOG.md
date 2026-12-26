# Changelog

All notable changes to this project will be documented in this file. The format follows Keep a Changelog principles, and releases use Semantic Versioning.

## [Unreleased]

### Added

- `config/platform-fields.json`: machine-readable registry of the editorial output fields each of the 16 platform skills declares in its SKILL.md, extracted verbatim (first step of the platform field adapters roadmap item; publishing stays out of scope, field lengths/sizes remain un-hardcoded). `tests/test_platform_fields.py` keeps the registry, `config/platforms.json`, and the SKILL.md declarations in sync, and the repository validator now requires the registry file.
- macOS / Linux (bash) install instructions in `README.md` and `README.zh-CN.md`; installation was previously documented for Windows PowerShell only.

### Planned

- Extend platform field adapters while keeping publishing out of scope.

## [1.4.0] - 2026-11-28

### Added

- Secret-scan regression tests (`tests/test_secret_scan.py`): seven constructed true positives (one per pattern family) and benign near misses — short token look-alikes, environment references, angle-bracket placeholders, documented placeholder values, and ordinary prose. All samples are synthetic and assembled by concatenation so the test file itself never contains a credential-shaped literal; the suite grows from 29 to 44 tests.
- A placeholder exemption for the `assigned-secret` pattern only: values that are obviously documentation placeholders (for example `example-…`, `changeme-…`, `your-…`, repeated characters) no longer raise a finding. The high-confidence token patterns (private keys, GitHub/OpenAI/AWS/Google/Slack tokens) are never exempted, and the private denylist mechanism (`PUBLICATION_DENYLIST_FILE`) is unchanged and now covered by tests.

### Changed

- Repository validator now also requires the v1.4.0 release notes.

## [1.3.0] - 2026-11-14

### Added

- `scripts/check_behavioral_fixture.py`: standard-library-only behavioral regression check. A scenario bundles one synthetic fact packet, one synthetic project profile, the expected routing decision, and one draft record per target platform; the checker validates the packet and drafts with the repository's own validators, then asserts structural properties — routing coverage, fact-id grounding, unknown facts staying unknown, no promotional tail, preserved evidence status, and unexecuted checks staying UNKNOWN. Each failure names the property that broke.
- Bundled scenario `tests/fixtures/behavioral-scenario-sandblasting.json`: one synthetic fact packet drives three platform drafts (WeChat long-form, Zhihu Q&A, Xiaohongshu scene), plus four negative fixtures and nine new unit tests (suite grows from 20 to 29 tests).

### Changed

- Repository validator now also requires the v1.3.0 release notes and the behavioral fixture checker.

## [1.2.0] - 2026-10-31

### Added

- `scripts/validate_output_contract.py`: standard-library-only validation of recorded output-contract JSON against `schemas/output-contract.schema.json`, plus platform resolution against `config/platforms.json` (unknown platform ids and skill mismatches are rejected), duplicate `fact_ids_used` checks, and rejection of unknown keys.
- Synthetic example `examples/output-contract.example.json`, regression fixtures under `tests/fixtures/`, and nine new unit tests (suite grows from 11 to 20 tests).

### Changed

- Repository validator now also requires the v1.2.0 release notes, the output-contract validator, and its schema.

## [1.1.0] - 2026-10-14

### Added

- `scripts/validate_fact_packet.py`: standard-library-only validation of fact packets against `schemas/fact-packet.schema.json`, plus duplicate `fact_id` / `source_id` integrity checks.
- Regression fixtures under `tests/fixtures/` and seven new unit tests (suite grows from 4 to 11 tests).
- GitHub issue templates (bug report, feature request, platform skill request) and a pull request template aligned with the repository checks.

### Changed

- Repository validator now also requires the v1.1.0 release notes and the fact-packet validator.

## [1.0.0] - 2026-09-16

### Added

- One evidence-aware writing orchestrator and 16 Chinese platform writing skills.
- Generic project-profile and fact-packet schemas with synthetic examples.
- Deterministic manifest generation and repository validation.
- Checks for missing declarations, SKILL frontmatter, duplicate content, local absolute paths, obvious secrets, and SHA-256 consistency.
- GitHub Actions validation workflow and standard OSS governance files.

### Security

- Removed organization-specific names, private business facts, local paths, account context, and internal operational details from the controlled source release.
- Kept publishing, login, credentials, and account operations out of scope.

### Known limitations

- Platform policies change and must be verified from current first-party sources for each real task.
- The skills do not publish, operate accounts, guarantee platform outcomes, or independently verify user-provided facts.
