# Code Complexity Scorer

Calculate cyclomatic complexity of Python files. Identify overly complex functions.

## Usage

```bash
python3 scorer.py main.py
python3 scorer.py src/
python3 scorer.py . --threshold 15 --top 20
python3 scorer.py project/ --json
```

## Features

- Cyclomatic complexity per function
- File and project-level summaries
- Configurable threshold warnings
- Top N most complex functions
- JSON export for CI integration
