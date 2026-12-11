import ast
import re
import json
import warnings
from collections import defaultdict
import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

warnings.filterwarnings("ignore")

for pkg in ["punkt", "stopwords", "wordnet"]:
    try:
        nltk.data.find(f"corpora/{pkg}")
    except LookupError:
        nltk.download(pkg, quiet=True)


class SourceCodeExplainer:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words("english"))
        self.explanation_templates = self.load_templates()
        self.history = []

    def load_templates(self):
        return {
            "FunctionDef": "Function '{name}' takes arguments ({args}) and returns {returns}.",
            "ClassDef": "Class '{name}' defines a blueprint with methods and attributes.",
            "Import": "Imports module '{name}' to reuse external functionality.",
            "Assign": "Assigns value to '{target}'.",
        }

    def extract_concepts(self, tree: ast.AST) -> list:
        concepts = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                concepts.add("Modules & Imports")
            elif isinstance(node, ast.FunctionDef):
                concepts.add("Functions")
            elif isinstance(node, ast.ClassDef):
                concepts.add("Object-Oriented Programming (Classes)")
            elif isinstance(node, (ast.For, ast.While)):
                concepts.add("Loops & Iteration")
            elif isinstance(node, ast.If):
                concepts.add("Conditional Logic")
            elif isinstance(node, ast.Assign):
                concepts.add("Variables & Assignment")
            elif isinstance(node, ast.Return):
                concepts.add("Return Values")
        return sorted(list(concepts))

    def explain_line_by_line(self, code: str) -> list:
        lines = code.splitlines()
        tree = ast.parse(code)
        line_map = {}

        for node in ast.walk(tree):
            lineno = getattr(node, "lineno", None)
            if not lineno:
                continue
            if isinstance(node, ast.Import):
                names = ", ".join(a.name for a in node.names)
                line_map[lineno] = f"Imports module(s): {names}"
            elif isinstance(node, ast.ImportFrom):
                names = ", ".join(a.name for a in node.names)
                line_map[lineno] = f"Imports {names} from '{node.module}'"
            elif isinstance(node, ast.FunctionDef):
                args = ", ".join(a.arg for a in node.args.args)
                line_map[lineno] = f"Defines function '{node.name}' with parameters ({args})"
            elif isinstance(node, ast.ClassDef):
                line_map[lineno] = f"Defines class '{node.name}'"
            elif isinstance(node, ast.Assign):
                targets = []
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        targets.append(t.id)
                    elif isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name):
                        targets.append(f"{t.value.id}.{t.attr}")
                if targets:
                    line_map[lineno] = f"Assigns a value to '{', '.join(targets)}'"
            elif isinstance(node, ast.Return):
                line_map[lineno] = "Returns a result from the function"

        explanations = []
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped:
                explanations.append((idx, line, "Blank line for readability"))
            elif stripped.startswith("#"):
                explanations.append((idx, line, "Comment explaining code intent"))
            elif idx in line_map:
                explanations.append((idx, line, line_map[idx]))
            else:
                explanations.append((idx, line, "Executes a statement or expression inside a block"))
        return explanations

    def summarize_code(self, code: str) -> pd.DataFrame:
        tree = ast.parse(code)
        metrics = {
            "Total Lines": len(code.splitlines()),
            "Functions": sum(isinstance(n, ast.FunctionDef) for n in ast.walk(tree)),
            "Classes": sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree)),
            "Imports": sum(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(tree)),
            "Assignments": sum(isinstance(n, ast.Assign) for n in ast.walk(tree)),
        }
        return pd.DataFrame(list(metrics.items()), columns=["Metric", "Count"])

    def analyze_code(self, code: str) -> dict:
        tree = ast.parse(code)
        result = {
            "concepts": self.extract_concepts(tree),
            "line_by_line": self.explain_line_by_line(code),
            "summary_df": self.summarize_code(code),
        }
        self.history.append(result)
        return result


if __name__ == "__main__":
    with open("sample_target.py", "r", encoding="utf-8") as f:
        source_code = f.read()

    explainer = SourceCodeExplainer()
    output = explainer.analyze_code(source_code)

    print("=== Code Summary ===")
    print(output["summary_df"].to_string(index=False))

    print("\n=== Detected Concepts ===")
    print(", ".join(output["concepts"]))

    print("\n=== Line-by-Line Explanation ===")
    for line_no, raw_line, desc in output["line_by_line"]:
        print(f"Line {line_no:2d}: {raw_line}  -->  {desc}")

    print(f"\nTotal analyses: {len(explainer.history)}")