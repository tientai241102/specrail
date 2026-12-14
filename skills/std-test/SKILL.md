---
name: std-test
description: Chuẩn viết test từ Acceptance Criteria (rút gọn ISO/IEC/IEEE 29119-3). Dùng ở bước 5, do subagent test-writer thực hiện trước khi có code, hoặc khi user nói "viết test", "test plan", "AC coverage".
---

# std-test — Test từ AC (do subagent `test-writer` viết)

Test là hàng rào để AI viết lại code mà không lệch hành vi. Test viết **từ spec**, không từ code.

## Ai viết
- Subagent `test-writer` (định nghĩa ở `~/.claude/agents/test-writer.md`). Chỉ đọc `specs/`, `changes/`, OpenAPI. Không đọc phần cài đặt.
- Agent chính **không được sửa test** (hook `tests-lock` chặn). Test sai → báo lại để sửa spec/AC rồi test-writer sửa test.

## Quy tắc
1. Mỗi AC có ít nhất một test. Tên: `UC-NNN / AC-n: <mô tả>` (TS/JS `describe/it`; Java `@DisplayName` + `@Tag("UC-NNN")`; Python tên hàm `test_uc_nnn_ac_n_...`).
2. Thư mục soi chiếu spec: `tests/use-cases/<context>/<uc-slug>/AC-n.*` (Java: `src/test/java/.../usecases/...`).
3. Test kiểm **hành vi** qua cổng vào (API, use case service), không mock lớp domain. Chỉ mock hệ thống ngoài (qua port/adapter).
4. Mỗi exception trong UC có test. Mỗi NFR đo được (idempotency, phân trang, quyền) có test.
5. Brownfield: trước khi refactor, viết characterization test từ input/output thật đã ẩn dữ liệu cá nhân.
6. Test mới phải **đỏ** khi chưa có code (chứng minh test có kiểm cái gì đó). Ghi kết quả chạy đỏ vào `changes/<tên>/tasks.md`.
7. Bảng truy vết `tests/TRACE.md`: UC | AC | file test | trạng thái. `sdd-check trace .` kiểm mọi AC đều có test.
8. Không test đặt `sleep` cố định, không phụ thuộc thứ tự, không gọi môi trường thật trong unit test.
