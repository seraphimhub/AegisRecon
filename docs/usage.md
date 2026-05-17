# Usage

All scans must be authorized.

```bash
aegis scan example.com --profile stealth
aegis crawl https://example.com --profile balanced
aegis discover example.com --profile stealth
aegis api-map https://example.com
aegis js-analyze https://example.com/app.js
```

Environment overrides use the `AEGIS_` prefix. See `.env.example`.
