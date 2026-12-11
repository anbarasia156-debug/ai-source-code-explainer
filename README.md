# AI Source Code Explainer (`AI-PR-015`)

An NLP and AST-based Python code analysis tool built for the **AI Source Code Explainer** internship task.

## Features Implemented
- **AST Code Parsing & Concept Extraction:** Detects imports, functions, classes, loops, conditionals, assignments, and return statements.
- **Line-by-Line Explanation:** Explains each line of Python code in plain English.
- **Code Summarization:** Generates a `pandas` summary table of code metrics.
- **Analysis History Tracking:** Stores analyzed results in memory using Python data structures (no external database required).

## Setup & Run Instructions
1. Install dependencies:
   ```bash
   pip install -r requirements.txt