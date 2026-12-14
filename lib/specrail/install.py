"""specrail install / uninstall: chạy lại nhiều lần cho cùng kết quả; sao lưu trước khi sửa file của user."""
import json
import os
import shutil
import time

from . import paths


class InstallError(Exception):
    pass


def install():
    try:
        _preflight()
    except InstallError as e:
        print(f"DỪNG: {e}\nChưa thay đổi gì trên máy.")
        return 1
    for src, dst in paths.links():
        _link(src, dst)
    _update_settings(add=True)
    _update_claude_md(add=True)
    _ensure_profile()
    print("\nXong. Chạy `specrail doctor` để kiểm, rồi `specrail init` trong từng repo.")
    return 0


def uninstall():
    try:
        _preflight()
    except InstallError as e:
        print(f"DỪNG: {e}\nChưa thay đổi gì trên máy.")
        return 1
    for src, dst in paths.links():
        if os.path.islink(dst) and os.path.realpath(dst) == os.path.realpath(src):
            os.remove(dst)
            print(f"gỡ   {dst}")
    _update_settings(add=False)
    _update_claude_md(add=False)
    print(f"\nĐã gỡ. Giữ nguyên profile: {paths.profile_file()}")
    return 0


def _preflight():
    path = paths.settings_file()
    if os.path.exists(path):
        try:
            json.load(open(path))
        except ValueError as e:
            raise InstallError(f"{path} không phải JSON hợp lệ ({e}). Sửa file rồi chạy lại.")
    md = paths.claude_md()
    text = open(md, encoding="utf-8").read() if os.path.exists(md) else ""
    if (paths.MARK_START in text) != (paths.MARK_END in text):
        raise InstallError(f"{md} chỉ có một trong hai dấu {paths.MARK_START} / {paths.MARK_END}. Sửa tay rồi chạy lại.")


def _ours(target):
    """Symlink do specrail (hoặc bộ 'standards' cũ) tạo: .../<specrail|standards>/<skills|agents|bin>/<tên>."""
    parts = os.path.normpath(target).split(os.sep)
    return len(parts) >= 3 and parts[-3] in ("specrail", "standards") and parts[-2] in ("skills", "agents", "bin")


def _link(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.islink(dst):
        if os.path.realpath(dst) == os.path.realpath(src):
            print(f"ok   {dst}")
            return
        if not _ours(os.readlink(dst)):
            print(f"BỎ QUA {dst}: là symlink riêng của bạn -> {os.readlink(dst)}")
            return
        os.remove(dst)
    elif os.path.exists(dst):
        print(f"BỎ QUA {dst}: đã có file/thư mục không phải symlink của specrail")
        return
    os.symlink(src, dst)
    print(f"link {dst} -> {src}")


def _backup(path):
    if os.path.exists(path):
        bak = f"{path}.specrail-bak-{time.strftime('%Y%m%d-%H%M%S')}-{time.time_ns() % 10**9:09d}"
        shutil.copy2(path, bak)
        print(f"sao lưu {bak}")


def _update_settings(add):
    path = paths.settings_file()
    data = json.load(open(path)) if os.path.exists(path) else {}
    pre = data.setdefault("hooks", {}).setdefault("PreToolUse", [])
    kept = _without_guard(pre)
    if add:
        kept.append({"matcher": paths.HOOK_MATCHER,
                     "hooks": [{"type": "command", "command": paths.hook_command(), "timeout": 10}]})
    if kept == pre:
        print(f"ok   hook trong {path}")
        return
    _backup(path)
    data["hooks"]["PreToolUse"] = kept
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{'thêm' if add else 'gỡ'} hook sdd_guard trong {path}")


def _without_guard(entries):
    out = []
    for e in entries:
        hooks = [h for h in e.get("hooks", []) if "sdd_guard.py" not in h.get("command", "")]
        if hooks:
            out.append({**e, "hooks": hooks})
    return out


def _update_claude_md(add):
    path = paths.claude_md()
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    block = open(os.path.join(paths.ROOT, "claude", "CLAUDE.block.md"), encoding="utf-8").read().strip()
    new = _strip_block(text)
    if add:
        new = new.rstrip("\n") + f"\n\n{paths.MARK_START}\n{block}\n{paths.MARK_END}\n"
    if new == text:
        print(f"ok   khối specrail trong {path}")
        return
    _backup(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(new.lstrip("\n"))
    print(f"{'cập nhật' if add else 'gỡ'} khối specrail trong {path}")


def _strip_block(text):
    start, end = text.find(paths.MARK_START), text.find(paths.MARK_END)
    if start == -1 or end == -1:
        return text
    return text[:start].rstrip("\n") + "\n" + text[end + len(paths.MARK_END):].lstrip("\n")


def _ensure_profile():
    path = paths.profile_file()
    if os.path.exists(path):
        print(f"ok   profile {path}")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    shutil.copy2(os.path.join(paths.ROOT, "profile.example.yaml"), path)
    os.chmod(path, 0o600)
    print(f"tạo  profile {path} — mở file và điền thông tin của bạn")
