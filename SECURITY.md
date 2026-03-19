# Security Policy

## Integrity Verification

This skill provides cryptographic verification to ensure the code hasn't been tampered with.

### Verifying the Installation

**Before installing, verify the integrity:**

```bash
# 1. Clone the repository
git clone https://github.com/mail44bit-a11y/openclaw-yt-weekly-report.git
cd openclaw-yt-weekly-report

# 2. Verify SHA256 checksums
sha256sum -c SHA256SUMS

# Expected output: all files should show "OK"
# Example: ./scripts/weekly_report_v2.py: OK
```

**If ANY file shows "FAILED":**
- ❌ **DO NOT INSTALL**
- The repository may have been compromised
- Report to: security@openclaw.ai (or create GitHub issue)

---

## Version Verification

Each release is signed with GPG.

**Verify a release:**
```bash
# Import public key (first time only)
curl https://raw.githubusercontent.com/mail44bit-a11y/openclaw-yt-weekly-report/main/public-key.asc | gpg --import

# Verify signed tag
git tag -v v1.0.0

# Expected output:
# gpg: Good signature from "OpenClaw Community <crab@openclaw.ai>"
```

---

## Secrets Management

**NEVER store secrets in:**
- Git repository
- SKILL.md or other Markdown files  
- `/tmp` directories
- Environment variables without proper permissions

**Recommended:**
- Personal use: `~/.openclaw/secrets/.env` with `chmod 600`
- Team use: OpenClaw SecretRefs + 1Password/Vault
- Enterprise: HashiCorp Vault or AWS Secrets Manager

See `references/setup-guide.md` for detailed secrets management instructions.

---

## Reporting Security Issues

**If you find a security vulnerability:**

1. **DO NOT** create a public GitHub issue
2. Email: security@openclaw.ai (or contact repo maintainer privately)
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

**Response time:**
- Critical issues: 24 hours
- High severity: 72 hours
- Medium/Low: 1 week

---

## Security Audit History

| Date | Auditor | Scope | Result |
|------|---------|-------|--------|
| 2026-03-19 | Internal | Initial release | No issues found |

---

## Dependencies Security

This skill depends on:
- `google-api-python-client` (official Google library)
- `google-auth` (official Google library)
- `requests` (widely-used HTTP library)

**Dependency updates:**
- Check for updates: `pip list --outdated`
- Security advisories: https://github.com/advisories

---

## Best Practices Checklist

Before going to production:

- [ ] Verified SHA256 checksums
- [ ] Verified GPG signature (if using tagged release)
- [ ] Secrets stored securely (not in `.env` without permissions)
- [ ] OAuth consent in "Published" mode (not "Testing")
- [ ] API keys rotated regularly (every 90 days minimum)
- [ ] Monitoring enabled for unusual API activity
- [ ] Backup strategy for `token.json`
- [ ] Team knows emergency revoke procedure

---

## License

MIT License - see LICENSE file for details.

## Contact

- GitHub Issues: https://github.com/mail44bit-a11y/openclaw-yt-weekly-report/issues
- Security: security@openclaw.ai
