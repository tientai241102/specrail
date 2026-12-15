---
name: std-ard
description: Chuẩn viết ARD (Architecture Requirement/Design) gồm C4, system design checklist bắt buộc, ADR và chuẩn code. Dùng ở bước 3 sau khi SRS được duyệt, khi user nói "kiến trúc", "ARD", "C4", "system design", hoặc trước mọi thay đổi chạm nhiều service, DB, hàng đợi, API công khai.
---

# std-ard — Architecture (C4 + System Design + ADR)

Trả lời **xây thế nào để không vỡ**. Mỗi quyết định phải truy về UC/NFR.

## Quy tắc
1. Copy `template.md` vào `specs/architecture/ARD-<NNN>-<slug>.md`.
2. **C4 bắt buộc 3 mức** (Context, Container, Component cho phần thay đổi). Vẽ bằng skill `c4-architecture` hoặc `diagram-design`, lưu file trong `specs/diagrams/`, xuất PNG bằng `diagram-png` và nhúng ảnh vào ARD. Cấp Code không bắt buộc.
3. **System Design Checklist** trong template: mọi dòng phải có câu trả lời cụ thể hoặc `N/A — <lý do>`. Không được bỏ trống. Đây là phần reviewer soi kỹ nhất.
4. Mọi lựa chọn có đánh đổi (DB, sync/async, cache, thư viện mới, pattern) → một ADR trong `specs/adr/ADR-NNN-<slug>.md` theo `template-adr.md` (MADR rút gọn), ghi phương án đã loại và lý do.
5. Kiến trúc trong service: Controller → Service (interface) → Repository (interface) → DB; logic nghiệp vụ không phụ thuộc framework/DB (ports & adapters khi có tích hợp ngoài).
6. Thay đổi phá vỡ hợp đồng (API, event, bảng) → bắt buộc kế hoạch expand–contract và danh sách bên gọi bị ảnh hưởng.
7. Chuẩn code áp dụng: skill `std-code`. ARD ghi rõ ngôn ngữ, phiên bản, linter, ngưỡng.
8. `sdd-check doc <file>` phải pass (kiểm đủ mục và checklist không bỏ trống).

## Lỗi thiết kế hay gặp — phải tự kiểm trước khi gửi duyệt
- Gọi đồng bộ dây chuyền nhiều service, không timeout → một service chậm kéo sập cả chuỗi.
- Retry không có idempotency key → ghi trùng, trừ tiền/điểm hai lần.
- Ghi DB rồi gửi event không cùng giao dịch → mất hoặc lệch event (dùng outbox).
- Đọc DB của service khác trực tiếp → phụ thuộc ngầm.
- Query không giới hạn, không phân trang, thiếu index cho điều kiện lọc.
- Cache không có TTL/invalidation; dùng cache làm nguồn sự thật.
- Không có kế hoạch migration/rollback; xoá/đổi cột trong một bước.
- Thiếu log có traceId, thiếu metric/alert cho luồng mới.
- Secret trong code/config; dữ liệu cá nhân trong log.
