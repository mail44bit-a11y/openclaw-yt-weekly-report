# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-03-19

### Added
- Initial release of YouTube Weekly Report skill
- OAuth 2.0 authentication with auto token refresh
- YouTube Data API v3 integration (channel info, video details)
- YouTube Analytics API integration (views, watch time, engagement)
- YouTube Reporting API integration (CTR, traffic sources)
- Automatic Shorts vs Long-form classification (≤120s threshold)
- Week-over-week comparison with trend arrows (≥5% change)
- Actionable recommendations based on data
- Detailed setup guide (`references/setup-guide.md`)
- Security levels documentation (Personal/Team/Enterprise)
- Pre-flight checks for dependencies
- Troubleshooting guide
- Recovery scenarios documentation
- SHA256 checksums for integrity verification
- Security policy (`SECURITY.md`)

### Security
- Secrets management guidance (3 security levels)
- File permissions recommendations (`chmod 600`)
- SecretRefs examples (1Password, Vault, AWS Secrets Manager)
- OAuth Publishing mode requirement documented
- API key rotation schedule recommended

### Documentation
- Comprehensive `README.md`
- Step-by-step `references/setup-guide.md` (16 pages)
- Quick start guide (`QUICK-START.md`)
- Skill description (`SKILL.md`)
- Example report (`references/monthly-report.md`)
- Security policy (`SECURITY.md`)
- This changelog

### Scripts
- `weekly_report_v2.py` - Main report generator
- `get_oauth_token.py` - OAuth setup assistant
- `create_reporting_jobs.py` - Reporting API jobs creator
- `list_reporting_jobs.py` - Jobs verification
- `get_channel_id.py` - Channel ID discovery (3 methods)
- `lib/auth.py` - OAuth token refresh
- `lib/data.py` - Data aggregation and storage

### Known Limitations
- Reporting API data has 24-48h delay (by design)
- First report incomplete (no week-over-week data)
- OAuth "Testing" mode blocks CTR data (must use "Published")
- YouTube Data API quota: 10,000 units/day

### Dependencies
- Python 3.8+
- google-api-python-client ≥2.100.0
- google-auth ≥2.23.0
- google-auth-oauthlib ≥1.1.0
- google-auth-httplib2 ≥0.1.1
- requests ≥2.31.0

---

## [Unreleased]

### Planned Features
- Multi-channel support
- Custom date ranges
- Email delivery option
- PDF export
- Video-level deep dive reports
- Competitor tracking
- A/B testing insights

---

[1.0.0]: https://github.com/mail44bit-a11y/openclaw-yt-weekly-report/releases/tag/v1.0.0
