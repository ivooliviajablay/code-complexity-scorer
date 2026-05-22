#!/usr/bin/env python3
"""
Code Complexity Scorer — Calculate cyclomatic complexity of Python files.
"""

import sys
import ast
import argparse
import json
from pathlib import Path


class ComplexityVisitor(ast.NodeVisitor):
    """AST visitor to calculate cyclomatic complexity."""

    def __init__(self):
        self.functions = []
        self._current = None

    def _count_complexity(self, node):
        """Count decision points in a node."""
        complexity = 1  # base
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.IfExp)):
                complexity += 1
            elif isinstance(child, (ast.For, ast.While, ast.AsyncFor)):
                complexity += 1
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
            elif isinstance(child, (ast.And, ast.Or)):
                complexity += 1
            elif isinstance(child, ast.Assert):
                complexity += 1
            elif isinstance(child, ast.comprehension):
                complexity += 1
        return complexity

    def visit_FunctionDef(self, node):
        complexity = self._count_complexity(node)
        self.functions.append({
            "name": node.name,
            "line": node.lineno,
            "complexity": complexity,
            "args": len(node.args.args),
        })
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef


def analyze_file(filepath):
    """Analyze a single Python file."""
    source = Path(filepath).read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return {"file": str(filepath), "error": f"SyntaxError: {e}", "functions": []}

    visitor = ComplexityVisitor()
    visitor.visit(tree)

    total_lines = len(source.splitlines())
    avg_complexity = sum(f["complexity"] for f in visitor.functions) / len(visitor.functions) if visitor.functions else 0

    return {
        "file": str(filepath),
        "lines": total_lines,
        "functions": len(visitor.functions),
        "avg_complexity": round(avg_complexity, 1),
        "max_complexity": max((f["complexity"] for f in visitor.functions), default=0),
        "details": sorted(visitor.functions, key=lambda x: x["complexity"], reverse=True),
    }


def rate_complexity(score):
    """Rate complexity score."""
    if score <= 5:
        return "✅ Simple"
    elif score <= 10:
        return "⚠️ Moderate"
    elif score <= 20:
        return "🔶 Complex"
    else:
        return "❌ Very Complex"


def main():
    parser = argparse.ArgumentParser(description="Calculate code complexity for Python files")
    parser.add_argument("paths", nargs="+", help="Python files or directories")
    parser.add_argument("--threshold", type=int, default=10, help="Complexity warning threshold")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--top", type=int, default=10, help="Show top N complex functions")
    args = parser.parse_args()

    files = []
    for p in args.paths:
        path = Path(p)
        if path.is_file() and path.suffix == ".py":
            files.append(path)
        elif path.is_dir():
            files.extend(path.rglob("*.py"))

    if not files:
        sys.exit("No Python files found")

    all_results = []
    all_functions = []

    for f in files:
        result = analyze_file(f)
        all_results.append(result)
        for func in result.get("details", []):
            func["file"] = str(f)
            all_functions.append(func)

    if args.json:
        print(json.dumps(all_results, indent=2))
        return

    # Summary
    total_funcs = sum(r["functions"] for r in all_results)
    total_lines = sum(r["lines"] for r in all_results)
    overall_avg = sum(r["avg_complexity"] * r["functions"] for r in all_results) / total_funcs if total_funcs else 0
    over_threshold = [f for f in all_functions if f["complexity"] > args.threshold]

    print(f"\n📊 Code Complexity Report")
    print(f"{'='*40}")
    print(f"Files: {len(files)}")
    print(f"Lines: {total_lines}")
    print(f"Functions: {total_funcs}")
    print(f"Avg complexity: {overall_avg:.1f} {rate_complexity(overall_avg)}")
    print(f"Over threshold ({args.threshold}): {len(over_threshold)}")

    # Top complex functions
    top = sorted(all_functions, key=lambda x: x["complexity"], reverse=True)[:args.top]
    if top:
        print(f"\nTop {len(top)} most complex functions:")
        for f in top:
            print(f"  {rate_complexity(f['complexity'])} {f['name']} ({f['file']}:{f['line']}) — complexity {f['complexity']}")


if __name__ == "__main__":
    main()
