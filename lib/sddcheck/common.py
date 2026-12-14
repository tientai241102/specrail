"""Tiện ích chung: báo cáo lỗi, duyệt file, nhận diện file test."""
import json
import os
import re
import subprocess

SKIP_DIRS = {
    "node_modules", "target", "build", "dist", ".git", ".next", "coverage",
    "vendor", ".worktrees", "generated", ".gradle", ".idea", "out", "__pycache__",
    ".venv", "venv", ".claude", ".claude-flow", ".swarm",
}
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|src/test/")
TEST_NAME = re.compile(r"(\.test\.|\.spec\.|\.cy\.|Tests?\.(java|kt)$|IT\.(java|kt)$|^test_.*\.py$|_test\.(py|go)$)")


def is_test(path):
    norm = path.replace(os.sep, "/")
    if "/src/main/" in norm:
        return False
    return bool(TEST_PATH.search(norm) or TEST_NAME.search(os.path.basename(norm)))


def git_root(path):
    start = path if os.path.isdir(path) else os.path.dirname(os.path.abspath(path))
    res = subprocess.run(["git", "-C", start, "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else None


def changed_files(root):
    res = subprocess.run(["git", "-c", "core.quotePath=false", "-C", root, "status", "--porcelain", "-z",
                          "--untracked-files=all"], capture_output=True, text=True)
    out, entries = [], res.stdout.split("\0")
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        status, name = entry[:2], entry[3:]
        if "R" in status or "C" in status:
            i += 1          # bỏ qua tên cũ của file đổi tên
        if "D" not in status:
            out.append(os.path.realpath(os.path.join(root, name)))
    return out


def walk(path, exts):
    if os.path.isfile(path):
        if path.endswith(exts):
            yield path
        return
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name.endswith(exts):
                yield os.path.join(dirpath, name)


class Report:
    def __init__(self):
        self.items = []
        self.allowed = []

    def add(self, level, rule, path, line, msg):
        self.items.append({"level": level, "rule": rule, "file": path, "line": line, "msg": msg})

    def allow(self, rule, path, line, reason):
        self.allowed.append({"rule": rule, "file": path, "line": line, "reason": reason})

    @property
    def errors(self):
        return [i for i in self.items if i["level"] == "ERROR"]

    def print(self, as_json=False):
        if as_json:
            print(json.dumps({"items": self.items, "allowed": self.allowed}, ensure_ascii=False, indent=1))
            return
        for i in sorted(self.items, key=lambda x: (x["file"], x["line"])):
            print(f'{i["level"]:5} {i["rule"]:4} {i["file"]}:{i["line"]}  {i["msg"]}')
        for a in self.allowed:
            print(f'ALLOW {a["rule"]:4} {a["file"]}:{a["line"]}  {a["reason"]}')
        warns = len(self.items) - len(self.errors)
        print(f"\nTổng: {len(self.errors)} ERROR, {warns} WARN, {len(self.allowed)} ngoại lệ sdd-allow")

    def exit_code(self):
        return 1 if self.errors else 0
