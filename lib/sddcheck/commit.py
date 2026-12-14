"""sdd-check commit: commit message phải có dạng <type>(UC-NNN|BR-NNN): <mô tả>."""
import re

PATTERN = re.compile(r"^(feat|fix|refactor|test|docs|chore|perf|build|ci)\((UC|BR|ARD|ADR)-\d{3}\)!?: .{5,}")
SKIP = re.compile(r"^(Merge |Revert |fixup! |squash! )")


def run(args):
    if args[:1] == ["--file"] and len(args) > 1:
        msg = open(args[1], encoding="utf-8").read()
    elif args:
        msg = " ".join(args)
    else:
        print('Dùng: sdd-check commit "<message>" | --file <path>')
        return 2
    first = next((l for l in msg.splitlines() if l.strip() and not l.startswith("#")), "")
    if SKIP.match(first) or PATTERN.match(first):
        print("OK commit message")
        return 0
    print(f"ERROR V2 commit message sai chuẩn: '{first}'\n"
          "      Đúng: <type>(UC-NNN): <mô tả>, type ∈ feat|fix|refactor|test|docs|chore|perf|build|ci")
    return 1
