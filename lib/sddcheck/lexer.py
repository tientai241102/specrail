"""Tách comment và chuỗi khỏi mã nguồn, giữ nguyên số dòng.

strip(text, lang) trả về (code_only, no_comments):
- code_only: bỏ cả comment lẫn nội dung chuỗi (thay bằng khoảng trắng) — dùng đếm ngoặc, if, any.
- no_comments: bỏ comment, giữ chuỗi — dùng tìm SQL nối chuỗi, URL, secret.
"""


def _blank(seg):
    return "".join("\n" if ch == "\n" else " " for ch in seg)


def strip(text, lang):
    if lang == "py":
        return _scan(text, line_comment="#", block=None, quotes=("'''", '"""', "'", '"'))
    quotes = ("`", "'", '"') if lang in ("ts", "js") else ("'", '"')
    return _scan(text, line_comment="//", block=("/*", "*/"), quotes=quotes)


def _scan(text, line_comment, block, quotes):
    code, keep, i, n = [], [], 0, len(text)
    while i < n:
        j, kind = _next_token(text, i, line_comment, block, quotes)
        seg = text[i:j]
        if kind == "comment":
            code.append(_blank(seg))
            keep.append(_blank(seg))
        elif kind:
            code.append(_mask_string(seg, kind))
            keep.append(seg)
        else:
            code.append(seg)
            keep.append(seg)
        i = j
    return "".join(code).split("\n"), "".join(keep).split("\n")


def _next_token(text, i, line_comment, block, quotes):
    if text.startswith(line_comment, i):
        end = text.find("\n", i)
        return (len(text) if end == -1 else end), "comment"
    if block and text.startswith(block[0], i):
        end = text.find(block[1], i + len(block[0]))
        return (len(text) if end == -1 else end + len(block[1])), "comment"
    for q in quotes:
        if text.startswith(q, i):
            return _string_end(text, i, q), q
    return i + 1, None


def _string_end(text, i, q):
    multiline = q == "`" or len(q) == 3
    j = i + len(q)
    while j < len(text) and not text.startswith(q, j):
        if text[j] == "\\":
            j += 1
        elif text[j] == "\n" and not multiline:
            return j
        j += 1
    return min(j + len(q), len(text))


def _mask_string(seg, q):
    closed = len(seg) >= 2 * len(q) and seg.endswith(q)
    inner = seg[len(q):-len(q)] if closed else seg[len(q):]
    return q + _blank(inner) + (q if closed else "")
