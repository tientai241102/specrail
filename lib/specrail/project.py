"""specrail init: chuẩn bị một repo theo chuẩn SDD. Không ghi đè file đã có."""
import os
import shutil
import subprocess

from . import paths

DIRS = ("specs/business-requirements", "specs/use-cases", "specs/entities", "specs/architecture",
        "specs/adr", "specs/api", "specs/diagrams", "changes/archive")
GIT_HOOKS = ("commit-msg", "pre-commit")
TEMPLATES = os.path.join(paths.ROOT, "templates")


def init(path):
    root = _git(path, "rev-parse", "--show-toplevel")
    if not root:
        print(f"{path} chưa phải repo git. Chạy `git init` trước.")
        return 1
    for d in DIRS:
        _ensure_dir(root, d)
    _copy_if_missing(os.path.join(TEMPLATES, "project", "config", "environments.yaml"),
                     os.path.join(root, "config", "environments.yaml"))
    hooks_dir = os.path.join(root, _git(root, "rev-parse", "--git-path", "hooks"))
    for name in GIT_HOOKS:
        _install_git_hook(os.path.join(TEMPLATES, "githooks", name), os.path.join(hooks_dir, name))
    print(f"\nXong: {root}. Bắt đầu bằng skill std-brd (BRD) rồi std-srs.")
    return 0


def _git(cwd, *args):
    res = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""


def _ensure_dir(root, rel):
    full = os.path.join(root, rel)
    os.makedirs(full, exist_ok=True)
    if not os.listdir(full):
        open(os.path.join(full, ".gitkeep"), "w").close()
        print(f"tạo  {rel}/")


def _copy_if_missing(src, dst):
    if os.path.exists(dst):
        print(f"ok   {os.path.basename(dst)} đã có")
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    print(f"tạo  {dst}")


def _install_git_hook(src, dst):
    if os.path.exists(dst) and "specrail" not in open(dst, errors="replace").read():
        print(f"BỎ QUA git hook {os.path.basename(dst)}: repo đã có hook riêng — tự ghép lệnh trong {src}")
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    body = open(src).read().replace("__SDD_CHECK__", os.path.join(paths.ROOT, "bin", "sdd-check"))
    with open(dst, "w") as f:
        f.write(body)
    os.chmod(dst, 0o755)
    print(f"cài  git hook {os.path.basename(dst)}")
