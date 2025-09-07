
# Semiotic Code Review Bot

Analyzes code for misleading signifiers (names, structure, comments) and posts a PR comment.

## Usage (local)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m semiotic_review.cli --root .
```

## GitHub Action

Add this workflow at `.github/workflows/semiotic-review.yml`.
