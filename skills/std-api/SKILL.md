---
name: std-api
description: Chuẩn viết API spec gồm OpenAPI 3.1 và sequence diagram cho từng UC. Dùng ở bước 4 sau khi ARD được duyệt, hoặc khi thêm/đổi endpoint, event, hợp đồng giữa service.
---

# std-api — API Spec (OpenAPI + Sequence)

Trả lời **hợp đồng chính xác giữa các bên** trước khi viết test và code.

## Quy tắc
1. Hợp đồng HTTP: `specs/api/<service>.openapi.yaml` (OpenAPI 3.1). Event: `specs/api/<service>.asyncapi.yaml` hoặc JSON Schema.
2. Mỗi operation có: `operationId`, `summary`, `x-uc: UC-NNN`, request schema, mọi response (2xx, 4xx, 5xx) với schema lỗi chung, ví dụ.
3. Mỗi UC có một trang `specs/api/API-UC-NNN-<slug>.md` theo `template.md`, kèm sequence diagram vẽ bằng `diagram-design` (type Sequence), xuất PNG bằng `diagram-png` và nhúng ảnh vào trang, gồm đường thành công, lỗi chính, timeout.
4. Quy ước: đường dẫn danh từ số nhiều, kebab-case; JSON camelCase; thời gian ISO-8601 UTC; tiền là số nguyên đơn vị nhỏ nhất kèm currency; phân trang `page`,`size` (size tối đa 100); lỗi có `code`, `message`, `traceId`.
5. Ghi rõ: xác thực (ai được gọi), idempotency (header `Idempotency-Key` cho POST có tác dụng phụ), timeout phía gọi, rate limit.
6. Đổi hợp đồng: chạy `oasdiff breaking <old> <new>`; có thay đổi phá vỡ → expand–contract và liệt kê bên gọi (từ ARD).
7. `sdd-check doc <file>` phải pass cho trang sequence; OpenAPI phải parse được.
