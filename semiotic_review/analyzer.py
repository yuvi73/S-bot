
from __future__ import annotations
import ast
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Any

from radon.complexity import cc_visit

AMBIGUOUS_NAME_RE = re.compile(r'^(data|info|tmp|val|obj|item|res|arr|list|dict|flag|foo|bar|baz)$', re.I)
BOOLEAN_MISLEAD_RE = re.compile(r'^(is|has|can|should)(?![A-Z_]).*', re.I)
MAGIC_NUMBER_EXCEPTIONS = {0, 1, -1, 2, 42}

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


def _walk_files(root: Path) -> List[Path]:
    return [p for p in root.rglob('*') if p.suffix in {'.py','.js','.ts'} and '.venv' not in p.parts and '.git' not in p.parts]


def analyze_file(path: Path) -> FileReport:
    code = path.read_text(encoding='utf-8', errors='ignore')
    issues: List[Issue] = []
    try:
        tree = ast.parse(code)
    except SyntaxError:
        issues.append(Issue(str(path), 1, 'PARSE_ERROR', 'File has syntax errors', 'warning'))
        return FileReport(str(path), issues)

    # 1) Ambiguous identifiers
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            name = node.id
            if AMBIGUOUS_NAME_RE.match(name):
                issues.append(Issue(str(path), getattr(node, 'lineno', 1), 'AMBIGUOUS_NAME', f"Ambiguous name '{name}' — signifier lacks denotation; readers may project unintended meanings"))
        if isinstance(node, ast.arg):
            name = node.arg
            if AMBIGUOUS_NAME_RE.match(name):
                issues.append(Issue(str(path), getattr(node, 'lineno', 1), 'AMBIGUOUS_PARAM', f"Ambiguous parameter '{name}' — sign fails to cue role/affordance"))

    # 2) Boolean naming semantics
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and BOOLEAN_MISLEAD_RE.match(t.id):
                    issues.append(Issue(str(path), node.lineno, 'BOOLEAN_NAME', f"Boolean-like name '{t.id}' suggests truth-value sign but denotes a non-boolean; interpretant likely mismatched"))

    # 3) Deep nesting / cyclomatic complexity
    ccs = cc_visit(code)
    for c in ccs:
        if c.complexity >= 10:
            issues.append(Issue(str(path), c.lineno, 'HIGH_COMPLEXITY', f"{c.name} high branching ({c.complexity}) — structural sign overload; hard to parse", 'warning'))

    # 4) Long functions
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            end = getattr(node, 'end_lineno', node.lineno)
            length = end - node.lineno + 1
            if length >= 50:
                issues.append(Issue(str(path), node.lineno, 'LONG_FUNCTION', f"Function '{node.name}' length {length} — sign cluster too large; harms chunking", 'warning'))

    # 5) Magic numbers
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            if node.value not in MAGIC_NUMBER_EXCEPTIONS:
                issues.append(Issue(str(path), getattr(node, 'lineno', 1), 'MAGIC_NUMBER', f"Magic number {node.value} — numeral without legend; name it to stabilize interpretation"))

    # 6) TODO/FIXME and vague comments
    for i, line in enumerate(code.splitlines(), start=1):
        l = line.strip()
        if l.startswith('#'):
            if 'TODO' in l or 'FIXME' in l:
                issues.append(Issue(str(path), i, 'TODO_FIXME', 'Unresolved TODO/FIXME — meta-sign announces incompleteness; destabilizes interpretation', 'warning'))
            if re.search(r'thing|stuff|obvious|simple', l, re.I):
                issues.append(Issue(str(path), i, 'VAGUE_COMMENT', 'Vague comment language', 'info'))

    # 7) Complex conditionals
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            cond_text = ast.get_source_segment(code, node.test) or ''
            if sum(1 for _ in ast.walk(node.test) if isinstance(_, ast.BoolOp)) >= 2:
                issues.append(Issue(str(path), node.lineno, 'COMPLEX_CONDITION', f"Complex condition — multiple boolean operators; competing signs increase misread risk: {cond_text[:80]}...", 'info'))

    return FileReport(str(path), issues)


def analyze_repo(root: Path) -> Dict[str, Any]:
    reports: List[FileReport] = []
    from .js_analyzer import analyze_js_file, FileReport as JSFileReport
    for p in _walk_files(root):
        
        if p.suffix == '.py':
            reports.append(analyze_file(p))
        else:
            jsr = analyze_js_file(p)
            # unify dataclass types by mapping JS issues to dicts later
            reports.append(JSFileReport(jsr.path, jsr.issues))
    total = sum(len(r.issues) for r in reports)
    return {
        'root': str(root),
        'files': [
            {'path': r.path, 'issues': [asdict(i) for i in r.issues]}
            for r in reports
        ],
        'summary': {'files': len(reports), 'issues': total}
    }
