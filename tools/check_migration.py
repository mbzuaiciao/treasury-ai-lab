"""Compare migrated function ASTs and all research bytes with the original tree.

Run from the repository root. Exclusions cover only explicit provenance changes
and execution guards; they do not include financial or scoring functions.
"""
import ast
from pathlib import Path
import subprocess

COMMIT = "2921b851e431b4738185cd1c69b986d3b6e1a8ae"
EXCEPTIONS = {
    "exp003.py": {"verify_freeze"},
    "exp003_v2.py": {"load_data"},
    "exp003_runner.py": {"checked_manifest", "check_approval", "main", "OpenAITransport.__init__"},
    "exp003_meta_runner.py": {"checked_manifest", "check_approval", "main", "MetaTransport.__init__"},
    "exp004.py": {"checked_manifest", "check_approval", "main"},
}


def original(name):
    return subprocess.check_output(["git", "show", COMMIT + ":" + name])


def definitions(tree):
    found = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            found[node.name] = ast.dump(node, include_attributes=False)
        elif isinstance(node, ast.ClassDef):
            for method in node.body:
                if isinstance(method, ast.FunctionDef):
                    found[node.name + "." + method.name] = ast.dump(method, include_attributes=False)
    return found


def main():
    count = 0
    names = ("treasury.py", "scenarios.py", "exp002.py", "exp003.py", "exp003_v2.py",
             "audit_constraint_equivalence.py", "exp003_runner.py", "exp003_meta_runner.py", "exp004.py")
    for name in names:
        before = definitions(ast.parse(original(name)))
        after = definitions(ast.parse(Path("src/treasury_ai", name).read_text()))
        assert before.keys() == after.keys(), name
        for key in before:
            if key not in EXCEPTIONS.get(name, set()):
                assert before[key] == after[key], (name, key)
                count += 1
    print("Unchanged function/method ASTs:", count)
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", COMMIT, "--", "experiments"], text=True).splitlines()
    for name in paths:
        assert Path(name).read_bytes() == original(name), name
    print("Unchanged historical research files:", len(paths))


if __name__ == "__main__":
    main()
