
from __future__ import annotations
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any

AMBIGUOUS = re.compile(r'^(data|info|tmp|val|obj|item|res|arr|list|dict|flag|foo|bar|baz)$', re.I)
BOOL_PREFIX = re.compile(r'^(is|has|can|should)[A-Z_]')

@dataclass
class Issue:
    path: str
    line: int
    rule: str
    message: str
    severity: str = 'info'

@dataclass
class FileReport:
    path: str
    issues: List[Issue]


def analyze_js_file(path: Path) -> FileReport:
    code = path.read_text(encoding='utf-8', errors='ignore')
    issues: List[Issue] = []
    lines = code.splitlines()

    # 1) Ambiguous identifiers (var/let/const/function names)
    for i, line in enumerate(lines, start=1):
        for m in re.finditer(r'(?:var|let|const)\s+([a-zA-Z_$][\w$]*)', line):
            name = m.group(1)
            if AMBIGUOUS.match(name):
                issues.append(Issue(str(path), i, 'JS_AMBIGUOUS_NAME', f"Ambiguous identifier '{name}'"))
        for m in re.finditer(r'function\s+([a-zA-Z_$][\w$]*)\s*\(', line):
            name = m.group(1)
            if AMBIGUOUS.match(name):
                issues.append(Issue(str(path), i, 'JS_AMBIGUOUS_FUNC', f"Ambiguous function name '{name}'"))

    # 2) Boolean naming semantics (prefer is/has/can/should for booleans)
    for i, line in enumerate(lines, start=1):
        for m in re.finditer(r'(?:var|let|const)\s+([a-zA-Z_$][\w$]*)\s*=\s*(true|false)', line):
            name = m.group(1)
            if not BOOL_PREFIX.match(name):
                issues.append(Issue(str(path), i, 'JS_BOOL_NAME', f"Boolean '{name}' should use is/has/can/should prefix"))

    # 3) Magic numbers (excluding 0,1,-1,2)
    for i, line in enumerate(lines, start=1):
        for m in re.finditer(r'(?<![A-Za-z0-9_])(-?\d+(?:\.\d+)?)', line):
            val = m.group(1)
            if val not in {'0','1','-1','2'}:
                # ignore years in comments
                if re.search(r'^\s*//', line) and re.search(r'20\d{2}', line):
                    continue
                issues.append(Issue(str(path), i, 'JS_MAGIC_NUMBER', f"Magic number {val}; consider a named constant"))

    # 4) TODO/FIXME
    for i, line in enumerate(lines, start=1):
        if 'TODO' in line or 'FIXME' in line:
            issues.append(Issue(str(path), i, 'JS_TODO_FIXME', 'Unresolved TODO/FIXME present', 'warning'))

    # 5) Complex conditionals (count &&/||)
    for i, line in enumerate(lines, start=1):
        if line.count('&&') + line.count('||') >= 3:
            issues.append(Issue(str(path), i, 'JS_COMPLEX_CONDITION', 'Complex boolean expression', 'info'))

    return FileReport(str(path), issues)
