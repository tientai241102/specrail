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
6. **Ảnh chụp** trong mục `## Screenshots`, lưu ở `changes/<tên>/evidence/*.png`, nhúng bằng `![...](evidence/x.png)`:
   - **Bắt buộc** khi AC có phần nhìn thấy được (màn hình app/web, email, thông báo) hoặc khi trạng thái chỉ thấy trên UI (Argo CD app Healthy, trace/biểu đồ SigNoz).
   - Chụp bằng trình duyệt (Claude in Chrome hoặc browser pane) hoặc `diagram-png` cho biểu đồ trước/sau tự vẽ; ảnh ≥ 1280 px chiều ngang.
   - Mỗi ảnh có chú thích một dòng: **chứng minh AC nào**, chụp lúc nào, ở môi trường nào.
   - **Che trước khi lưu**: token, mật khẩu, email, số điện thoại, tên khách hàng, số thẻ. Không chụp màn hình đăng nhập.
   - Không có ảnh thì ghi `Không có — <lý do>` (ví dụ: AC chỉ là API, đã có request/response).
7. `sdd-check doc <file>` phải pass (kiểm cả việc file ảnh nhúng có tồn tại).
