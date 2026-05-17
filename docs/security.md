# Security Notes

AegisRecon is intentionally defensive and passive-first.

Forbidden capabilities are not implemented: credential theft, exploitation modules, malware, persistence, backdoors, brute force systems, DDoS capabilities, authentication bypass, and unauthorized access tooling.

Operational guidance:

- Confirm written authorization and scope before running scans.
- Use `stealth` for third-party bug bounty targets unless a program explicitly permits higher volume.
- Keep `respect_robots_txt` enabled when crawling public websites.
- Treat secret-pattern matches as defensive leads requiring manual validation; do not use or test discovered credentials.
- Store reports securely because they may contain internal asset metadata.
