"""Kiểm cấu trúc: độ dài hàm (C1) và độ sâu lồng if (C2).

Heuristic dựa trên ngoặc nhọn (Java/TS/JS) và thụt lề (Python). Đủ chính xác cho
code định dạng chuẩn; trường hợp đặc biệt ghi nhãn sdd-allow kèm mã C1 và lý do trên dòng khai báo hàm.
"""
import re

FUNC_WARN, FUNC_ERROR, MAX_IF_DEPTH = 30, 40, 2
CONTROL = re.compile(r"^\s*(\}?\s*else\b|if|for|while|switch|catch|try|do|return|throw|new|synchronized|finally)\b")
JAVA_METHOD = re.compile(r"^\s*(?:@\w+\s+)*(?:(?:public|private|protected|static|final|abstract|default|synchronized)\s+)*"
                         r"[\w<>\[\],.?\s]+\s+\w+\s*\([^;{}]*\)?\s*(?:throws\s+[\w.,\s]+)?\{?\s*$")
TS_FUNC = re.compile(r"(\bfunction\b[^(]*\(|=>\s*\{\s*$|^\s*(?:async\s+)?(?:static\s+)?(?:get\s+|set\s+)?"
                     r"[A-Za-z_$][\w$]*\s*\([^;]*\)\s*(?::\s*[^={]+)?\{\s*$)")
IF_OPEN = re.compile(r"^\s*(\}\s*)?(else\s+)?if\b|^\s*(\}\s*)?else\b")


def is_func_header(line, lang):
    if CONTROL.match(line):
        return False
    if lang == "java":
        return bool(JAVA_METHOD.match(line)) and "=" not in line.split("(")[0]
    return bool(TS_FUNC.search(line))


def check_braces(path, code_lines, lang, rep, allowed):
    stack = []          # mỗi phần tử: (loại, dòng bắt đầu)
    pending_func = None
    for no, line in enumerate(code_lines, 1):
        if is_func_header(line, lang):
            pending_func = no
        is_if = bool(IF_OPEN.match(line))
        for ch in line:
            if ch == "{":
                kind = "func" if pending_func else ("if" if is_if else "block")
                stack.append((kind, pending_func or no))
                pending_func = None
                _check_depth(path, no, stack, rep, allowed)
            elif ch == "}" and stack:
                kind, start = stack.pop()
                if kind == "func":
                    _check_length(path, start, no, rep, allowed)


def _check_depth(path, no, stack, rep, allowed):
    depth = 0
    for kind, _ in reversed(stack):
        if kind == "func":
            break
        depth += kind == "if"
    if depth > MAX_IF_DEPTH and not allowed(no, "C2"):
        rep.add("ERROR", "C2", path, no, f"lồng if {depth} cấp (tối đa {MAX_IF_DEPTH}), dùng early return")


def _check_length(path, start, end, rep, allowed):
    body = end - start - 1
    if body <= FUNC_WARN or allowed(start, "C1"):
        return
    level = "ERROR" if body > FUNC_ERROR else "WARN"
    rep.add(level, "C1", path, start, f"hàm dài {body} dòng (chuẩn ≤ {FUNC_WARN})")


def check_python(path, code_lines, rep, allowed):
    funcs = []          # (indent, dòng bắt đầu)
    ifs = []            # indent của các if đang mở
    last_code = 0
    for no, line in enumerate(code_lines + ["def __end__():"], 1):
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        while funcs and indent <= funcs[-1][0]:
            f_indent, f_start = funcs.pop()
            _check_length(path, f_start, last_code + 1, rep, allowed)
        ifs = [i for i in ifs if i < indent]
        stripped = line.strip()
        if re.match(r"(async\s+)?def\s", stripped):
            funcs.append((indent, no))
            ifs = []
        elif re.match(r"(if|elif)\b", stripped) and funcs:
            if stripped.startswith("if"):
                ifs.append(indent)
            if len(ifs) > MAX_IF_DEPTH and not allowed(no, "C2"):
                rep.add("ERROR", "C2", path, no, f"lồng if {len(ifs)} cấp (tối đa {MAX_IF_DEPTH})")
        last_code = no
