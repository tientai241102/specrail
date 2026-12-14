"""sdd-check code: áp các quy tắc std-code lên file nguồn."""
import os
import re
import subprocess

from . import lexer, rules, structure
from .common import Report, changed_files, git_root, is_test, walk

CODE_EXT = (".java", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py")
CONFIG_EXT = (".yml", ".yaml", ".properties", ".env", ".json", ".xml")
LANG = {".java": "java", ".py": "py"}
MAX_FILE_LINES = 500
BUSINESS_PATH = re.compile(r"/(service|services|usecase|usecases|use-cases|domain|application)/")
STANDARDS = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", ".."))


def lang_of(path):
    return LANG.get(os.path.splitext(path)[1], "ts" if path.endswith((".ts", ".tsx")) else "js")


def run(args):
    if not args:
        print("Dùng: sdd-check code <path> [--changed] [--lint] [--json]")
        return 2
    target = os.path.abspath(args[0])
    rep = Report()
    for path in _targets(target, "--changed" in args):
        if path.endswith(CODE_EXT):
            check_file(path, rep)
        elif path.endswith(CONFIG_EXT) or os.path.basename(path).startswith(".env"):
            check_secrets(path, _read(path).split("\n"), rep, lambda *_: False, config=True)
    if "--lint" in args:
        run_linters(target, rep)
    rep.print("--json" in args)
    return rep.exit_code()


def _targets(target, only_changed):
    if not only_changed:
        yield from walk(target, CODE_EXT + CONFIG_EXT)
        return
    root = git_root(target) or target
    real_target = os.path.realpath(target)
    for p in changed_files(root):
        if p.startswith(real_target) and os.path.isfile(p):
            yield p


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def check_file(path, rep):
    text = _read(path)
    lang = lang_of(path)
    raw = text.split("\n")
    code, keep = lexer.strip(text, lang)
    allowed = _allow_fn(path, raw, rep)
    test = is_test(path)
    if len(raw) > MAX_FILE_LINES and not allowed(1, "C3"):
        rep.add("ERROR", "C3", path, 1, f"file {len(raw)} dòng (tối đa {MAX_FILE_LINES})")
    if lang == "py":
        structure.check_python(path, code, rep, allowed)
    else:
        structure.check_braces(path, code, lang, rep, allowed)
    _line_rules(path, lang, test, {"code": code, "keep": keep, "raw": raw}, rep, allowed)
    _empty_handlers(path, lang, code, rep, allowed)
    _sql_continuation(path, keep, rep, allowed)
    check_secrets(path, keep, rep, allowed)
    if not test:
        _layer_and_trace(path, lang, text, rep)


def _allow_fn(path, raw, rep):
    marks = {}
    for no, line in enumerate(raw, 1):
        m = rules.ALLOW.search(line)
        if m:
            marks.setdefault(no, set()).update(m.group(1).split(","))
            rep.allow(m.group(1), path, no, m.group(2).strip() or "(không ghi lý do)")
    return lambda no, rule: rule in marks.get(no, ())


def _line_rules(path, lang, test, sources, rep, allowed):
    for rid, level, langs, prod_only, src, rx, msg in rules.COMPILED:
        if (langs != rules.ALL and lang not in langs) or (prod_only and test):
            continue
        for no, line in enumerate(sources[src], 1):
            if rx.search(line) and not allowed(no, rid):
                rep.add(level, rid, path, no, msg)


def _empty_handlers(path, lang, code, rep, allowed):
    opener = re.compile(r"^\s*except\b[^:]*:\s*$") if lang == "py" else re.compile(r"\bcatch\b.*\{\s*$")
    empty = (lambda l: l.strip() == "pass") if lang == "py" else (lambda l: l.strip().startswith("}"))
    for no, line in enumerate(code, 1):
        if not opener.search(line):
            continue
        nxt = next((l for l in code[no:] if l.strip()), "")
        if empty(nxt) and not allowed(no, "E1"):
            rep.add("ERROR", "E1", path, no, "khối bắt lỗi rỗng nuốt lỗi")


def _sql_continuation(path, keep, rep, allowed):
    tail = re.compile(r"[\"'][^\"'\n]*\b(WHERE|AND|OR|SET|VALUES|IN)\b[^\"'\n]*[=(<>]\s*'?[\"']\s*$", re.I)
    for no, line in enumerate(keep, 1):
        if not tail.search(line):
            continue
        nxt = next((l for l in keep[no:] if l.strip()), "")
        if nxt.lstrip().startswith("+") and not allowed(no, "D1"):
            rep.add("ERROR", "D1", path, no, "SQL nối chuỗi qua nhiều dòng — phải parameterized")


def check_secrets(path, lines, rep, allowed, config=False):
    patterns = rules.SECRETS + ([rules.SECRET_CONFIG] if config else [])
    for no, line in enumerate(lines, 1):
        if any(rx.search(line) for rx in patterns) and not allowed(no, "X1"):
            rep.add("ERROR", "X1", path, no, "có vẻ là secret trong code/config — chuyển sang Keychain/secret store")


def _layer_and_trace(path, lang, text, rep):
    norm = path.replace(os.sep, "/")
    if lang == "java" and ("@RestController" in text or "@Controller" in text):
        if re.search(r"\b\w+Repository\b|JdbcTemplate|EntityManager", text):
            rep.add("WARN", "S1", path, 1, "Controller dùng Repository/DB trực tiếp — đi qua Service")
    if BUSINESS_PATH.search(norm) and "Implements: UC-" not in text:
        rep.add("WARN", "V1", path, 1, "file nghiệp vụ thiếu dòng 'Implements: UC-NNN / AC-n'")


def run_linters(target, rep):
    root = git_root(target) or target
    if os.path.exists(os.path.join(root, "package.json")):
        eslint = os.path.join(root, "node_modules", ".bin", "eslint")
        has_cfg = any(n.startswith(("eslint.config.", ".eslintrc")) for n in os.listdir(root))
        if os.path.exists(eslint) and has_cfg:
            _lint(rep, "LINT", [eslint, target], root)
        else:
            rep.add("WARN", "LINT", root, 0, "repo chưa có eslint + config — copy standards/configs/eslint.config.mjs "
                                             "và cài @typescript-eslint/parser, @typescript-eslint/eslint-plugin")
    pom = os.path.join(root, "pom.xml")
    if os.path.exists(pom):
        if "maven-checkstyle-plugin" in _read(pom):
            cfg = os.path.join(STANDARDS, "configs", "checkstyle.xml")
            _lint(rep, "LINT", ["mvn", "-q", "checkstyle:check", f"-Dcheckstyle.config.location={cfg}"], root)
        else:
            rep.add("WARN", "LINT", root, 0, "pom.xml chưa khai báo maven-checkstyle-plugin — thêm plugin trỏ tới "
                                             "standards/configs/checkstyle.xml")


def _lint(rep, rid, cmd, cwd):
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        tail = (res.stdout + res.stderr).strip().splitlines()[-15:]
        rep.add("ERROR", rid, cwd, 0, f"{os.path.basename(cmd[0])} thất bại:\n      " + "\n      ".join(tail))
