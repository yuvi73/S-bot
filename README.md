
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


## Core Semiotic Rule Set
- Ambiguity avoidance: names must cue role/affordance (anti-words: data, info, tmp, obj, res).
- Polarity signalling: booleans adopt is/has/can/should to mark truth-value.
- Numeral legends: non-trivial numbers are named constants to provide a legend.
- Structural load: bound branching and function length to preserve chunking.
- Metasigns: TODO/FIXME and vague comments degrade trust/interpretation and should be resolved.
- Complexity of sign streams: overlong boolean expressions dilute signal; refactor into named predicates.
