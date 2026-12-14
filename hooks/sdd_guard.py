#!/usr/bin/env python3
"""Hook PreToolUse toàn cục cho SDD.

- Edit/Write/MultiEdit/NotebookEdit:
  * sdd-tests-lock: chỉ subagent `test-writer` được sửa file test.
  * sdd-spec-gate : sửa code trong repo git phải có ít nhất một changes/*/proposal.md đã duyệt.
- Bash: sdd-destructive-guard: chặn hoặc hỏi lại lệnh phá hoại.
Ngoại lệ: file `.sdd-skip` (ghi lý do) ở gốc repo. Lỗi nội bộ của hook → cho qua (fail-open).
"""
import glob
import json
import os
import re
import shlex
import sys

CODE_EXT = (".java", ".kt", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".go", ".cs",
            ".sql", ".rb", ".php", ".rs", ".scala", ".vue", ".swift")
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|e2e)(/|$)|/src/test/")
TEST_NAME = re.compile(r"(\.test\.|\.spec\.|\.cy\.|Tests?\.(java|kt)$|IT\.(java|kt)$|^test_.*\.py$|_test\.(py|go)$)")
APPROVED = re.compile(r"\*\*Status:\*\*\s*approved", re.I)
SAFE_ABS = ("/tmp/", "/private/tmp/", "/var/folders/")
SAFE_REL = {"node_modules", "dist", "build", "target", "coverage", ".next", "__pycache__"}
SHARED_BRANCH = re.compile(r"^\+?(refs/heads/)?(main|master|develop|dev|release/.+)$")

DENY_CMD = [
    (r"\brm\s+-\w*[rR]\w*\s+(-\w+\s+)*(/|~|\$HOME|/\*)(\s|$)", "xoá đệ quy thư mục gốc/home"),
    (r"\bargocd\s+app\s+delete\b", "xoá app Argo CD"),
    (r"\bkubectl\s+delete\b", "kubectl delete"),
    (r"\baz\s+(repos|pipelines|group|devops\s+project)\s+delete\b", "xoá tài nguyên Azure DevOps"),
    (r"(?i)\bdrop\s+(database|schema)\b", "DROP DATABASE/SCHEMA"),
    (r"\bmkfs\b|\bdd\s+if=.*\bof=/dev/", "ghi đè ổ đĩa"),
]
ASK_CMD = [
    (r"\bgit\s+push\b.*(--force|\s-f\b|\s\+\S)", "force push"),
    (r"\bgit\b(\s+-C\s+\S+)?\s+reset\s+--hard\b", "git reset --hard"),
    (r"\bgit\b(\s+-C\s+\S+)?\s+clean\s+-\w*f", "git clean -f"),
    (r"\bgit\b(\s+-C\s+\S+)?\s+branch\s+-D\b", "xoá nhánh"),
    (r"\bargocd\s+app\s+(sync|rollback|set|terminate-op|patch)\b", "thay đổi app Argo CD"),
    (r"(?i)\b(drop\s+table|truncate\s+(table\s+)?\w+)", "DROP/TRUNCATE bảng"),
    (r"(?i)\bdelete\s+from\s+\w[\w.]*\s*(;|\"|'|$)", "DELETE không có WHERE"),
]


def decide(decision, reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}, ensure_ascii=False))
    sys.exit(0)


def repo_root(path):
    cur = os.path.dirname(os.path.abspath(path))
    while cur and cur != os.path.dirname(cur):
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        cur = os.path.dirname(cur)
    return None


def is_test(rel):
    if "/src/main/" in "/" + rel:
        return False
    return bool(TEST_PATH.search("/" + rel) or TEST_NAME.search(os.path.basename(rel)))


def has_approved_change(root):
    for prop in glob.glob(os.path.join(root, "changes", "*", "proposal.md")):
        if "/archive/" in prop:
            continue
        try:
            if APPROVED.search(open(prop, encoding="utf-8").read()):
                return True
        except OSError:
            continue
    return False


def guard_edit(data):
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if not path.endswith(CODE_EXT + (".ipynb",)):
        return
    root = repo_root(path)
    if not root or os.path.exists(os.path.join(root, ".sdd-skip")):
        return
    rel = os.path.relpath(os.path.abspath(path), root).replace(os.sep, "/")
    if is_test(rel) and data.get("agent_type") != "test-writer":
        decide("deny", "sdd-tests-lock: chỉ subagent test-writer được sửa test. Test sai thì sửa spec/AC "
                       "rồi gọi test-writer. (Ngoại lệ có lý do: file .sdd-skip ở gốc repo)")
    if not has_approved_change(root):
        decide("deny", f"sdd-spec-gate: repo {os.path.basename(root)} chưa có changes/<tên>/proposal.md với "
                       "'**Status:** approved'. Viết spec theo std-brd/std-srs, chờ user duyệt rồi mới sửa code. "
                       "(Spike/script một lần: tạo .sdd-skip ghi lý do)")


def guard_bash(data):
    cmd = (data.get("tool_input") or {}).get("command", "")
    bare = re.sub(r"'[^']*'|\"[^\"]*\"", " ", cmd)          # bỏ nội dung chuỗi để không bắt nhầm
    sql_rules = {"DELETE không có WHERE", "DROP/TRUNCATE bảng", "DROP DATABASE/SCHEMA"}
    for rx, why in DENY_CMD:
        if re.search(rx, cmd if why in sql_rules else bare):
            decide("deny", f"sdd-destructive-guard: chặn {why}. Tự chạy tay nếu thật sự cần.")
    for words in _commands(cmd):
        _check_push(words)
        _check_rm(words)
    for rx, why in ASK_CMD:
        if re.search(rx, cmd if why in sql_rules else bare):
            decide("ask", f"sdd-destructive-guard: {why} — cần user xác nhận.")


def _commands(cmd):
    for part in re.split(r"&&|\|\||;|\||\n", cmd):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        if words:
            yield words


def _check_push(words):
    if words[:1] != ["git"] or "push" not in words:
        return
    args = words[words.index("push") + 1:]
    force = any(a in ("--force", "-f") or a.startswith("+") for a in args)
    delete = "--delete" in args or "-d" in args
    targets = [a.split(":")[-1] for a in args if not a.startswith("-")][1:]
    if (force or delete) and any(SHARED_BRANCH.match(t) for t in targets):
        decide("deny", "sdd-destructive-guard: chặn force push/xoá nhánh chung. Tự chạy tay nếu thật sự cần.")


def _check_rm(words):
    if words[:1] != ["rm"]:
        return
    flags = [w for w in words[1:] if w.startswith("-")]
    recursive = any(f in ("--recursive", "-R") or (not f.startswith("--") and "r" in f.lower()) for f in flags)
    if not recursive:
        return
    for t in (w for w in words[1:] if not w.startswith("-")):
        norm = os.path.normpath(os.path.expanduser(t))
        if norm in ("/", os.path.expanduser("~")) or t in ("/*", "~/*"):
            decide("deny", "sdd-destructive-guard: chặn xoá đệ quy thư mục gốc/home.")
        if not _safe_rm_target(t, norm):
            decide("ask", f"sdd-destructive-guard: xoá đệ quy {t} — cần user xác nhận.")


def _safe_rm_target(raw, norm):
    if "$" in raw or "*" in raw:
        return False
    parts = norm.split("/")
    if ".." in parts:
        return False
    if os.path.isabs(norm):
        return norm.startswith(SAFE_ABS)
    return parts[0] in SAFE_REL


def main():
    try:
        data = json.load(sys.stdin)
        tool = data.get("tool_name", "")
        if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
            guard_edit(data)
        elif tool == "Bash":
            guard_bash(data)
    except SystemExit:
        raise
    except Exception:  # sdd-allow: E1,E2 hook phải fail-open, lỗi nội bộ không được khoá Claude Code
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
