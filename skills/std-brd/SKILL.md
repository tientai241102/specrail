---
name: std-brd
description: Chuẩn viết BRD (Business Requirement) theo SDD. Dùng khi bắt đầu một việc mới, khi user nói "viết BRD", "business requirement", hoặc bước 1 của quy trình BRD → SRS → ARD → API → test → code.
---

# std-brd — Business Requirement

Trả lời **vì sao làm**. Ngắn (1–2 trang), đo được, chưa nói giải pháp.

## Quy tắc
1. Copy `template.md` vào `specs/business-requirements/BR-<NNN>-<slug>.md`. ID không bao giờ dùng lại.
2. Điền đủ mọi mục. Không để chữ trong `<...>`. Mục chưa biết → ghi vào `## Open Questions`, không bỏ trống.
3. Trước khi viết: phản biện yêu cầu (vấn đề thật là gì, người dùng thật là ai, bản nhỏ nhất có giá trị là gì). Ghi kết luận vào `## Background`.
   Viết `## Background` (và mọi mục mô tả) bằng **gạch đầu dòng ngắn có nhãn in đậm**, không viết đoạn văn dài: Hiện tại / Đã thử / Vấn đề thật / Người dùng / Bản nhỏ nhất có giá trị.
4. Success Metrics phải có con số, nguồn đo, mốc so sánh. Cấm "tối ưu", "cải thiện" không kèm số.
5. Out of Scope ghi rõ những gì **cố ý không làm**.
6. Tự tìm trước khi hỏi (code, Confluence, Jira, log). Chỉ hỏi người: quyết định nghiệp vụ hoặc điều đã tìm hết không có.
7. Chạy `sdd-check doc <file>` phải pass trước khi gửi duyệt.

## Sau khi duyệt
- Status → `approved`, thêm dòng History.
- Tạo epic Jira gán cho `owner` trong `~/.config/specrail/profile.yaml`, đăng trang Confluence vào space trong profile, link hai chiều.
