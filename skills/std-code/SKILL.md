---
name: std-code
description: Chuẩn code bắt buộc cho mọi repo (Java/Spring Boot, TypeScript/React/Node, Python) kèm bộ kiểm tự động sdd-check code. Dùng mỗi khi viết, sửa, review code, khi user nói "chuẩn code", "code standard", "review", hoặc ở bước 6 của quy trình.
---

# std-code — Chuẩn code (kiểm kỹ, không ngoại lệ ngầm)

Chạy `sdd-check code <đường-dẫn>` trước khi commit và trước khi mở PR. **Có lỗi mức ERROR thì không được commit.** Cảnh báo WARN phải sửa hoặc ghi lý do trong PR. Cột "Kiểm" cho biết: `auto` = script bắt được; `review` = subagent reviewer phải soi.

## 1. Cấu trúc & thiết kế
| # | Quy tắc | Kiểm |
|---|---|---|
| S1 | Java: Controller → Service (interface) → Repository (interface) → DB. Controller chỉ route + validate; không query DB trong Controller | auto (WARN) + review |
| S2 | React: Page → Feature Component → UI Component; Hook chứa logic, Component chỉ render, Service chứa API call | review |
| S3 | SOLID; một class/component một trách nhiệm; depend vào interface | review |
| S4 | Logic nghiệp vụ không phụ thuộc framework/DB/HTTP; tích hợp ngoài qua port + adapter | review |
| S5 | Dùng lại cái có sẵn trước khi viết mới (code trong repo → thư viện chuẩn → dependency đã có). Không thêm dependency cho vài dòng | review |
| S6 | Không abstraction, option, config "để sau" khi chưa có yêu cầu | review |

## 2. Độ phức tạp
| # | Quy tắc | Kiểm |
|---|---|---|
| C1 | Hàm ≤ 30 dòng | auto (ERROR > 40, WARN > 30) |
| C2 | Lồng `if` ≤ 2 cấp, dùng early return | auto (ERROR) |
| C3 | File ≤ 500 dòng | auto (ERROR) |
| C4 | Không dead code, không code comment-out | auto (WARN) + review |
| C5 | Hằng số có tên, không số "ma" trong logic nghiệp vụ | review |

## 3. Kiểu & ngôn ngữ
| # | Quy tắc | Kiểm |
|---|---|---|
| T1 | TypeScript: cấm `any` (`: any`, `as any`, `<any>`) | auto (ERROR) |
| T2 | TypeScript `strict: true`; không `@ts-ignore` | auto (ERROR) |
| T3 | Java: không trả `null` cho collection; dùng `Optional` cho giá trị có thể vắng | review |
| T4 | Đặt tên theo ngôn ngữ nghiệp vụ trong Entity Model (PlaceOrder, không OrderManager) | review |

## 4. Dữ liệu & DB
| # | Quy tắc | Kiểm |
|---|---|---|
| D1 | SQL luôn parameterized; cấm nối chuỗi/format/template literal vào câu SQL | auto (ERROR) |
| D2 | Không `SELECT *` trong code | auto (WARN) |
| D3 | Query danh sách phải phân trang/giới hạn; không `findAll()` không Pageable trên bảng lớn | auto (WARN) + review |
| D4 | Ghi nhiều bảng trong một transaction; ghi DB + gửi event dùng outbox | review |
| D5 | Migration theo expand–contract, có cách rollback app; không xoá/đổi cột trong một bước | review |
| D6 | Điều kiện lọc mới phải có index (ghi trong migration) | review |

## 5. Gọi ra ngoài & độ bền
| # | Quy tắc | Kiểm |
|---|---|---|
| R1 | Mọi HTTP/DB/queue client có timeout tường minh | auto (WARN) + review |
| R2 | Retry có backoff + giới hạn; chỉ retry thao tác idempotent hoặc có Idempotency-Key | review |
| R3 | Không `Thread.sleep`/`sleep` cố định trong code chạy thật | auto (ERROR) |
| R4 | Domain, URL, tên app, ngưỡng lấy từ config tập trung; cấm hard-code URL `http(s)://` trong code | auto (ERROR) |
| R5 | Xử lý race condition: optimistic lock/unique constraint cho ghi đồng thời | review |

## 6. Lỗi & log
| # | Quy tắc | Kiểm |
|---|---|---|
| E1 | Cấm catch rỗng / nuốt lỗi (`catch {}`, `except: pass`) | auto (ERROR) |
| E2 | Không bắt `Exception`/`Throwable` chung rồi bỏ qua; bắt cụ thể hoặc ném lại có ngữ cảnh | auto (WARN) + review |
| E3 | Không `console.log`, `System.out.println`, `printStackTrace` trong code chạy thật; dùng logger | auto (ERROR) |
| E4 | Log có cấu trúc, có traceId; mức log đúng (ERROR chỉ cho lỗi cần người xử lý) | review |
| E5 | Cấm log dữ liệu cá nhân, token, mật khẩu | auto (WARN) + review |

## 7. Bảo mật
| # | Quy tắc | Kiểm |
|---|---|---|
| X1 | Cấm secret trong code/config commit (password, api key, token, private key) | auto (ERROR) |
| X2 | Validate input ở biên hệ thống (controller, consumer, webhook) | review |
| X3 | Kiểm quyền ở server, không tin client | review |
| X4 | Không đưa dữ liệu người dùng vào lệnh shell, đường dẫn file, HTML mà không escape | review |

## 8. Truy vết & test
| # | Quy tắc | Kiểm |
|---|---|---|
| V1 | Hàm nghiệp vụ có 2 dòng: `// Flow: a → b → c` và `// Implements: UC-NNN / AC-n — <mô tả>` | auto (WARN) cho file service/usecase |
| V2 | Commit: `<type>(<ID>): <mô tả>`; type ∈ feat, fix, refactor, test, docs, chore, perf, build, ci; ID ∈ UC/BR/ARD/ADR-NNN | auto: `sdd-check commit` |
| V3 | Mỗi AC có test; test do `test-writer` viết, agent chính không sửa test | auto: `sdd-check trace` + hook |
| V4 | `TODO`/`FIXME` phải kèm mã Jira; lối tắt có chủ đích ghi `shortcut: <giới hạn>, <khi nào nâng cấp>` | auto (WARN) |

## 9. Lint của từng stack (chạy thêm, không thay thế sdd-check)
- TypeScript/JS: `configs/eslint.config.mjs` (max-lines-per-function 30, max-depth 2, no-explicit-any, no-console, complexity 10).
- Java: `configs/checkstyle.xml` (MethodLength 30, NestedIfDepth max=1 tức tối đa 2 cấp if, FileLength 500, IllegalCatch, no System.out). Repo cần khai báo `maven-checkstyle-plugin`.
- TS/JS: copy `configs/eslint.config.mjs` vào repo và cài `@typescript-eslint/parser`, `@typescript-eslint/eslint-plugin`; `--lint` dùng config của repo.
- `sdd-check code <path> --lint` sẽ gọi eslint/checkstyle nếu repo đã có sẵn công cụ.

## Ngoại lệ
Chỉ khi có lý do thật, ghi ngay tại dòng: `// sdd-allow: <rule-id> <lý do>` (ví dụ `// sdd-allow: R4 URL công khai của tài liệu`). Script bỏ qua dòng có nhãn này và liệt kê lại trong báo cáo để reviewer duyệt.
