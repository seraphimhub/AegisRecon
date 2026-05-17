#!/usr/bin/env bash
set -euo pipefail

aegis scan example.com --profile stealth
aegis crawl https://example.com --profile balanced
aegis report artifacts/scan.json --output-dir artifacts/report
