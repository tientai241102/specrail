"""sdd-check trace: mọi AC của UC đang hiệu lực đều có ít nhất một test mang UC-NNN và AC-n."""
import os
import re

from .common import Report, is_test, walk

UC_FILE = re.compile(r"UC-(\d{3})")
TEST_REF = re.compile(r"UC[-_]?(\d{3})\D{0,6}?AC[-_]?(\d+)", re.I)
AC_HEAD = re.compile(r"^### AC-(\d+):", re.M)
STATUS = re.compile(r"\*\*Status:\*\*\s*(\w+)")
SKIP_STATUS = {"draft", "deprecated"}
TEST_EXT = (".java", ".ts", ".tsx", ".js", ".jsx", ".py", ".kt")


def run(args):
    root = os.path.abspath(args[0] if args else ".")
    rep = Report()
    required = _required_acs(root, rep)
    covered = _covered(root)
    for (uc, ac), path in sorted(required.items()):
        if (uc, ac) not in covered:
            rep.add("ERROR", "V3", path, 1, f"UC-{uc} / AC-{ac} chưa có test")
    print(f"AC cần test: {len(required)}, đã có test: {len(set(required) & covered)}")
    rep.print()
    return rep.exit_code()


def _required_acs(root, rep):
    out = {}
    dirs = [d for d in (os.path.join(root, "specs"), os.path.join(root, "changes")) if os.path.isdir(d)]
    if not dirs:
        rep.add("WARN", "V3", root, 0, "repo chưa có thư mục specs/ hay changes/")
        return out
    paths = [p for d in dirs for p in walk(d, (".md",)) if "/archive/" not in p]
    for path in paths:
        m = UC_FILE.match(os.path.basename(path))
        if not m:
            continue
        text = open(path, encoding="utf-8").read()
        st = STATUS.search(text)
        if st and st.group(1).lower() in SKIP_STATUS:
            continue
        for ac in AC_HEAD.findall(text):
            out[(m.group(1), ac)] = path
    return out


def _covered(root):
    found = set()
    for path in walk(root, TEST_EXT):
        if not is_test(path):
            continue
        for line in open(path, encoding="utf-8", errors="replace"):
            for uc, ac in TEST_REF.findall(line):
                found.add((uc, ac))
    return found
