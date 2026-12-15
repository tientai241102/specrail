"""Đường dẫn dùng chung. Tính theo $HOME lúc gọi để thử được trong HOME tạm."""
import os

ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", ".."))
MARK_START = "<!-- specrail:start -->"
MARK_END = "<!-- specrail:end -->"
HOOK_FILE = os.path.join(ROOT, "hooks", "sdd_guard.py")
HOOK_MATCHER = "Edit|Write|MultiEdit|NotebookEdit|Bash"
BINARIES = ("sdd-check", "specrail", "diagram-png")


def home():
    return os.path.expanduser("~")


def claude_dir():
    return os.path.join(home(), ".claude")


def skills_dir():
    return os.path.join(claude_dir(), "skills")


def agents_dir():
    return os.path.join(claude_dir(), "agents")


def settings_file():
    return os.path.join(claude_dir(), "settings.json")


def claude_md():
    return os.path.join(claude_dir(), "CLAUDE.md")


def bin_dir():
    return os.path.join(home(), ".local", "bin")


def profile_file():
    return os.path.join(home(), ".config", "specrail", "profile.yaml")


def links():
    """(nguồn trong repo, đích trên máy) cho mọi thứ cần link."""
    out = []
    for name in sorted(os.listdir(os.path.join(ROOT, "skills"))):
        out.append((os.path.join(ROOT, "skills", name), os.path.join(skills_dir(), name)))
    for name in sorted(os.listdir(os.path.join(ROOT, "agents"))):
        out.append((os.path.join(ROOT, "agents", name), os.path.join(agents_dir(), name)))
    for name in BINARIES:
        out.append((os.path.join(ROOT, "bin", name), os.path.join(bin_dir(), name)))
    return out


def hook_command():
    return f'python3 "{HOOK_FILE}"'
