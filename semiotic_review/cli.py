
from __future__ import annotations
import json
from pathlib import Path
import argparse
from .analyzer import analyze_repo
from .report import to_markdown


def main() -> None:
    parser = argparse.ArgumentParser(description='Semiotic Code Review Bot')
    parser.add_argument('--root', type=str, default='.', help='Repo root to analyze')
    parser.add_argument('--out-json', type=str, default='semiotic_report.json', help='JSON output path')
    parser.add_argument('--out-md', type=str, default='semiotic_report.md', help='Markdown report path')
    args = parser.parse_args()

    root = Path(args.root).resolve()
    report = analyze_repo(root)
    Path(args.out_json).write_text(json.dumps(report, indent=2))
    Path(args.out_md).write_text(to_markdown(report))
    print(f"Wrote {args.out_json} and {args.out_md}")

if __name__ == '__main__':
    main()
