"""sdd-check doc: kiểm cấu trúc tài liệu theo các skill std-*."""
import os
import re

from .common import Report

SECTIONS = {
    "BR": ["Metadata", "Background", "Goal", "Success Metrics", "In Scope", "Out of Scope",
           "Related Use Cases", "Constraints", "Risks", "Open Questions", "History"],
    "UC": ["Metadata", "Actor", "Trigger", "Preconditions", "Main Flow", "Alternative Flows", "Exceptions",
           "Postconditions", "Acceptance Criteria", "Non-Functional Requirements", "Dependencies",
           "Open Questions", "History"],
    "ARD": ["Metadata", "Context & Scope", "C4 — Level 1: System Context", "C4 — Level 2: Containers",
            "C4 — Level 3: Components", "Data Model & Migration", "Integration & Contracts",
            "System Design Checklist", "Code Standards", "Decisions (ADR)", "Risks & Open Questions", "History"],
    "ADR": ["Status", "Context", "Options", "Decision", "Consequences", "History"],
    "API": ["Metadata", "Participants", "Sequence Diagram", "Main Sequence", "Error & Timeout Paths",
            "Contract Rules", "History"],
    "EVIDENCE": ["Summary", "Code", "Build & Deploy", "Acceptance Criteria", "Runtime Check", "Screenshots",
                 "Not Checked", "History"],
}
CHECKLIST_ROWS = 15
PLACEHOLDER = re.compile(r"<[^\s<>][^<>\n]{0,78}[^\s<>]>|YYYY-MM-DD|\bNNN\b")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
HISTORY_LINE = re.compile(r"^- v\d+ \(\d{4}-\d{2}-\d{2},")


def doc_type(path):
    name = os.path.basename(path)
    for prefix, kind in (("BR-", "BR"), ("UC-", "UC"), ("ARD-", "ARD"), ("ADR-", "ADR"),
                         ("API-", "API"), ("EVIDENCE", "EVIDENCE")):
        if name.startswith(prefix):
            return kind
    return None


def run(args):
    if not args:
        print("Dùng: sdd-check doc <file.md> [...]")
        return 2
    rep = Report()
    for path in args:
        check(path, rep)
    rep.print()
    return rep.exit_code()


def check(path, rep):
    kind = doc_type(path)
    if not kind:
        rep.add("ERROR", "DOC", path, 1, "không nhận ra loại tài liệu (tên phải bắt đầu BR-/UC-/ARD-/ADR-/API-/EVIDENCE)")
        return
    lines = open(path, encoding="utf-8").read().split("\n")
    sections = _sections(lines)
    for name in SECTIONS[kind]:
        if name not in sections:
            rep.add("ERROR", "DOC", path, 1, f"thiếu mục '## {name}'")
        elif not sections[name][1].strip():
            rep.add("ERROR", "DOC", path, sections[name][0], f"mục '{name}' trống")
    _title_id(path, lines, rep)
    _placeholders(path, lines, rep)
    _history(path, sections, rep)
    _images(path, lines, rep)
    if kind == "UC":
        _acceptance(path, sections, rep)
    if kind == "ARD":
        _checklist(path, sections, rep)


def _sections(lines):
    out, cur, start, buf, fence = {}, None, 0, [], False
    for no, line in enumerate(lines, 1):
        fence = fence != line.strip().startswith("```")
        if line.startswith("## ") and not fence:
            if cur:
                out[cur] = (start, "\n".join(buf))
            cur, start, buf = line[3:].strip(), no, []
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = (start, "\n".join(buf))
    return out


def _title_id(path, lines, rep):
    stem = os.path.basename(path)
    m = re.match(r"((?:BR|UC|ARD|ADR)-\d{3}|API-UC-\d{3})", stem)
    if m and not (lines and lines[0].startswith(f"# {m.group(1)}:")):
        rep.add("ERROR", "DOC", path, 1, f"tiêu đề phải bắt đầu '# {m.group(1)}:' khớp tên file")


def _placeholders(path, lines, rep):
    fence = False
    for no, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            fence = not fence
            continue
        if not fence and PLACEHOLDER.search(re.sub(r"`[^`]*`", "", line)):
            rep.add("ERROR", "DOC", path, no, "còn chỗ trống của template — điền nội dung thật hoặc chuyển vào Open Questions")


def _images(path, lines, rep):
    base = os.path.dirname(os.path.abspath(path))
    for no, line in enumerate(lines, 1):
        for target in IMAGE.findall(line):
            if target.startswith(("http://", "https://")):
                continue
            if not os.path.exists(os.path.join(base, target)):
                rep.add("ERROR", "IMG", path, no, f"ảnh nhúng không tồn tại: {target}")


def _history(path, sections, rep):
    body = sections.get("History", (0, ""))
    if not any(HISTORY_LINE.match(l) for l in body[1].split("\n")):
        rep.add("ERROR", "DOC", path, body[0], "History phải có dòng '- vN (YYYY-MM-DD, tác giả): ...'")


def _acceptance(path, sections, rep):
    start, body = sections.get("Acceptance Criteria", (0, ""))
    blocks = re.split(r"^### ", body, flags=re.M)[1:]
    if not blocks:
        rep.add("ERROR", "AC", path, start, "chưa có AC nào — chưa có AC thì không code")
    for b in blocks:
        title = b.split("\n", 1)[0]
        if not re.match(r"AC-\d+:", title):
            rep.add("ERROR", "AC", path, start, f"AC phải đặt tên 'AC-n: ...' (gặp '{title}')")
        for kw in ("Given:", "When:", "Then:"):
            if kw not in b:
                rep.add("ERROR", "AC", path, start, f"{title.split(':')[0]} thiếu '{kw}'")


def _checklist(path, sections, rep):
    start, body = sections.get("System Design Checklist", (0, ""))
    rows = [r for r in body.split("\n") if r.startswith("|") and not re.match(r"^\|\s*-", r)][1:]
    if len(rows) < CHECKLIST_ROWS:
        rep.add("ERROR", "SD", path, start, f"System Design Checklist chỉ có {len(rows)}/{CHECKLIST_ROWS} dòng")
    for r in rows:
        cells = [c.strip() for c in r.strip("|").split("|")]
        if len(cells) < 2 or not cells[1]:
            rep.add("ERROR", "SD", path, start, f"chưa trả lời: '{cells[0]}' (ghi quyết định hoặc 'N/A — lý do')")
