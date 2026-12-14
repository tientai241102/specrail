"""specrail doctor / update."""
import json
import os
import re
import shutil
import subprocess
import sys

from . import install, paths


def doctor():
    results = [_python(), _tool("git", required=True)]
    results += [_link_ok(src, dst) for src, dst in paths.links()]
    results += [_hook_ok(), _block_ok(), _profile_ok(), _tool("az"), _tool("argocd")]
    for level, msg in results:
        print(f"{level:5} {msg}")
    fails = sum(level == "FAIL" for level, _ in results)
    print(f"\n{fails} FAIL, {sum(level == 'WARN' for level, _ in results)} WARN")
    return 1 if fails else 0


def update():
    res = subprocess.run(["git", "-C", paths.ROOT, "pull", "--ff-only"], capture_output=True, text=True)
    print((res.stdout + res.stderr).strip())
    if res.returncode != 0:
        print("Không pull được (có thay đổi local?). Sửa rồi chạy lại.")
        return 1
    return install.install()


def _python():
    ok = sys.version_info >= (3, 9)
    return ("OK" if ok else "FAIL", f"python {sys.version.split()[0]} (cần ≥ 3.9)")


def _tool(name, required=False):
    if shutil.which(name):
        return "OK", f"{name} có trên PATH"
    return ("FAIL" if required else "WARN"), f"thiếu {name}"


def _link_ok(src, dst):
    if os.path.islink(dst) and os.path.realpath(dst) == os.path.realpath(src):
        return "OK", f"link {dst}"
    return "FAIL", f"chưa link {dst} — chạy `specrail install`"


def _hook_ok():
    path = paths.settings_file()
    try:
        pre = json.load(open(path)).get("hooks", {}).get("PreToolUse", [])
    except (OSError, ValueError):
        return "FAIL", f"không đọc được {path}"
    found = any(paths.hook_command() == h.get("command") for e in pre for h in e.get("hooks", []))
    return ("OK", "hook sdd_guard đã đăng ký") if found else ("FAIL", "chưa đăng ký hook sdd_guard")


def _block_ok():
    path = paths.claude_md()
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    ok = paths.MARK_START in text and paths.MARK_END in text
    return ("OK", "khối specrail có trong CLAUDE.md") if ok else ("FAIL", "thiếu khối specrail trong CLAUDE.md")


def _profile_ok():
    path = paths.profile_file()
    if not os.path.exists(path):
        return "FAIL", f"thiếu {path}"
    empty = sum(bool(re.search(r':\s*""', line)) for line in open(path, encoding="utf-8"))
    return ("WARN", f"profile còn {empty} mục trống: {path}") if empty else ("OK", "profile đã điền")
