---
name: std-evidence
description: Chuẩn báo cáo kết quả kèm bằng chứng sau khi làm xong một thay đổi (PR, build, deploy dev, kiểm AC, log/trace). Dùng ở cuối quy trình, khi đóng task Jira, hoặc khi user hỏi "kết quả", "bằng chứng", "evidence".
---

# std-evidence — Báo cáo kèm bằng chứng

Không có bằng chứng thì chưa xong. Mọi khẳng định phải có link hoặc output thật.

## Quy tắc
1. Copy `template.md` vào `changes/<tên>/EVIDENCE.md`. Cùng nội dung gửi: kênh duyệt trong profile (ví dụ Telegram/Teams), comment Jira, trang Confluence.
2. Bằng chứng bắt buộc: PR + commit SHA; lần chạy pipeline + trạng thái; Argo CD revision + sync/health; bảng AC → test → kết quả; kiểm trên dev theo từng AC (request/response đã che dữ liệu cá nhân); traceId/log query trên SigNoz; tỉ lệ lỗi và latency trước/sau.
3. Mục nào không làm được → ghi rõ `Chưa kiểm: <lý do>`. Không được ghi "đã kiểm" khi chưa chạy.
4. Không dán token, mật khẩu, dữ liệu cá nhân. Dữ liệu mẫu phải ẩn danh.
5. Lấy domain, app Argo CD, service SigNoz từ `config/environments.yaml`; secret từ kho secret của máy (macOS Keychain), không bao giờ từ file.
6. `sdd-check doc <file>` phải pass.
