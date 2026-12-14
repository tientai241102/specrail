"""Quy tắc theo dòng (regex) cho std-code. Mỗi rule: (id, mức, ngôn ngữ, chỉ code thật?, nguồn dòng, regex, thông báo).

nguồn dòng: "code" = đã bỏ comment và chuỗi; "keep" = đã bỏ comment, giữ chuỗi; "raw" = nguyên văn.
"""
import re

ALL, CLIKE, TSJS, JAVA, PY = "all", ("java", "ts", "js"), ("ts", "js"), ("java",), ("py",)

SQL_KW = r"(?:SELECT\b[^\"'`\n]*\bFROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|MERGE\s+INTO)\b"
URL_OK = r"(?:localhost\.example|www\.w3\.org|json-schema\.org|schemas\.xmlsoap\.org|maven\.apache\.org|" \
         r"www\.springframework\.org/schema|spec\.openapis\.org|example\.com|example\.org)"

LINE_RULES = [
    ("T1", "ERROR", TSJS, False, "code", r"(:\s*any\b|\bas\s+any\b|<any>|any\[\])", "cấm kiểu any"),
    ("T2", "ERROR", TSJS, False, "raw", r"@ts-(ignore|nocheck)", "cấm @ts-ignore/@ts-nocheck"),
    ("D1", "ERROR", ALL, False, "keep",
     r'("[^"\n]*\b' + SQL_KW + r'[^"\n]*"\s*\+)'
     r"|('[^'\n]*\b" + SQL_KW + r"[^'\n]*'\s*\+)"
     r"|(\+\s*[\"'`][^\"'`\n]*\b(?:WHERE|AND|OR|VALUES|SET|FROM)\b)"
     r"|(`[^`]*\b" + SQL_KW + r"[^`]*\$\{)"
     r'|(String\.format\(\s*"[^"]*\b' + SQL_KW + r")"
     r"|(\bf[\"'][^\"'\n]*\b" + SQL_KW + r"[^\"'\n]*\{)"
     r"|([\"'][^\"'\n]*\b" + SQL_KW + r"[^\"'\n]*%s[^\"'\n]*[\"']\s*%)"
     r"|([\"'][^\"'\n]*\b" + SQL_KW + r"[^\"'\n]*\{\w*\}[^\"'\n]*[\"']\.format\()",
     "SQL nối chuỗi/format — phải parameterized"),
    ("D2", "WARN", ALL, False, "keep", r"[\"'`]\s*SELECT\s+\*", "tránh SELECT *"),
    ("D3", "WARN", JAVA, True, "code", r"\.findAll\(\s*\)", "findAll() không phân trang"),
    ("R1", "WARN", JAVA, True, "code", r"new\s+RestTemplate\(\s*\)", "RestTemplate không cấu hình timeout"),
    ("R1", "WARN", TSJS, True, "code", r"\bfetch\((?!.*signal)", "fetch không có AbortSignal/timeout"),
    ("R1", "WARN", PY, True, "code", r"\brequests\.(get|post|put|patch|delete)\((?!.*timeout)", "requests không timeout"),
    ("R3", "ERROR", JAVA, True, "code", r"\bThread\.sleep\(", "cấm sleep cố định trong code chạy thật"),
    ("R3", "ERROR", PY, True, "code", r"\btime\.sleep\(", "cấm sleep cố định trong code chạy thật"),
    ("R3", "ERROR", TSJS, True, "code", r"new\s+Promise\(.*setTimeout", "cấm sleep cố định trong code chạy thật"),
    ("R4", "ERROR", ALL, True, "keep", r"[\"'`]https?://(?!" + URL_OK + r")[^\"'`\s]+", "URL hard-code — lấy từ config"),
    ("E1", "ERROR", CLIKE, False, "code", r"\bcatch\s*(\([^)]*\))?\s*\{\s*\}", "catch rỗng nuốt lỗi"),
    ("E1", "ERROR", PY, False, "code", r"^\s*except\b[^:]*:\s*pass\s*$", "except: pass nuốt lỗi"),
    ("E2", "WARN", JAVA, False, "code", r"catch\s*\(\s*(final\s+)?(Exception|Throwable|RuntimeException)\s+\w+\s*\)",
     "bắt Exception chung — bắt cụ thể hoặc ném lại có ngữ cảnh"),
    ("E2", "WARN", PY, False, "code", r"^\s*except\s*(Exception)?\s*:", "bắt lỗi chung"),
    ("E3", "ERROR", TSJS, True, "code", r"\bconsole\.(log|debug|info|trace)\(", "dùng logger, không console.log"),
    ("E3", "ERROR", JAVA, True, "code", r"System\.(out|err)\.print|\.printStackTrace\(\)", "dùng logger"),
    ("E5", "WARN", ALL, False, "keep",
     r"(log(ger)?|console)\.\w+\(.*\b(password|passwd|token|secret|otp|cccd|cmnd|cardNumber|email|phone)\b",
     "có thể log dữ liệu nhạy cảm"),
    ("V4", "WARN", ALL, False, "raw", r"\b(TODO|FIXME)\b(?!.*\b[A-Z][A-Z0-9]+-\d+\b)", "TODO/FIXME thiếu mã Jira"),  # sdd-allow: V4 chính là regex của rule V4
    ("C4", "WARN", CLIKE, False, "raw", r"^\s*//\s*(?:return\b.*;|if\s*\(.*\)\s*\{?|for\s*\(.*\)\s*\{?|(?:const|let|var) \w+\s*=.*;|(?:public|private|protected) .*[;{]|[\w.]+\(.*\);)\s*$",
     "code bị comment-out — xoá hẳn"),
]

SECRET_KEY = r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|access[_-]?token|client[_-]?secret|private[_-]?key)\b"
SECRET_SKIP = r"(?!\$\{|<|\{\{|changeme|\*+|xxx)"
SECRET_RULES = [
    SECRET_KEY + r"\s*[:=]\s*[\"']" + SECRET_SKIP + r"[^\s\"'${}]{6,}[\"']",
    r"AKIA[0-9A-Z]{16}",
    r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
    r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
]

COMPILED = [(r[0], r[1], r[2], r[3], r[4], re.compile(r[5]), r[6]) for r in LINE_RULES]
SECRETS = [re.compile(s) for s in SECRET_RULES]
SECRET_CONFIG = re.compile(SECRET_KEY + r"\s*[:=]\s*[\"']?" + SECRET_SKIP + r"[^\s\"'${}]{6,}")
ALLOW = re.compile(r"sdd-allow:\s*([A-Z]\d+(?:,[A-Z]\d+)*)\s*(.*)")
