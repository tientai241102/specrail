---
name: std-srs
description: Chuẩn viết SRS theo SDD (Use Case + Entity Model + Acceptance Criteria Given/When/Then), rút gọn từ ISO/IEC/IEEE 29148. Dùng ở bước 2, sau khi BRD được duyệt, hoặc khi user nói "viết SRS", "use case", "acceptance criteria", "spec".
---

# std-srs — Software Requirements (UC + Entity + AC)

Trả lời **ai làm gì** và **thế nào là xong đúng**. Mọi UC phải truy về một BR.

## Cấu trúc
```
specs/
  use-cases/<bounded-context>/UC-NNN-<slug>.md   ← template-uc.md
  entities/<bounded-context>.md                  ← template-entity.md
changes/<change-name>/                           ← thay đổi đang đề xuất
  proposal.md  (template-proposal.md: vì sao, phạm vi, UC bị chạm, Status)
  specs/       (delta: ADDED / MODIFIED / REMOVED)
  tasks.md     (checklist, mỗi task gắn UC/AC)
```
Hệ thống đang chạy nằm ở `specs/`. Thay đổi mới nằm ở `changes/<tên>/`, duyệt xong + làm xong thì gộp vào `specs/` và chuyển change vào `changes/archive/`.

## Quy tắc
0. `proposal.md` để `**Status:** draft`. **Chỉ đổi thành `approved` sau khi user duyệt** (ghi `Approved by`). Hook `sdd-spec-gate` mở quyền sửa code cho cả repo khi có ít nhất một change `approved`; làm xong thì chuyển change vào `changes/archive/` để gate đóng lại.
1. Mỗi UC có: ID, BR liên quan, bounded context, actor, trigger, preconditions, main flow, alternative flows, exceptions, postconditions, AC, NFR, dependencies, History.
2. **Chưa có AC thì không code.** Mỗi AC dạng Given / When / Then, cụ thể (số, trạng thái, message), kiểm thử được.
3. Exception = lỗi đã có quyết định xử lý. Không trộn với bug.
4. Entity dùng ngôn ngữ nghiệp vụ, ghi trạng thái và quan hệ. Một từ có hai nghĩa → tách bounded context.
5. NFR của UC phải có số: thời gian phản hồi p95, tải, giới hạn dữ liệu, idempotency, quyền truy cập.
6. Rule về tiền, quyền, pháp lý, dữ liệu cá nhân: không tự đoán, ghi vào Open Questions và hỏi.
7. Brownfield: reverse-engineer UC/entity từ code, DB, log, đánh dấu `legacy-unverified` cho đến khi nghiệp vụ xác nhận.
8. Vừa đủ: vòng đầu Main Flow + AC chính; bổ sung khi review/test/feedback.
9. `sdd-check doc <file>` phải pass.
10. Có `specs/use-cases/README.md` làm mục lục SRS: hình tổng quan use case (PNG qua `diagram-png`, nhúng bằng `![...]`) + bảng UC.
