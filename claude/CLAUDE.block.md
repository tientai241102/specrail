# Spec-Driven Development (specrail) — áp dụng MỌI repo
Chuẩn nằm ở repo specrail (skill `std-*` trong `~/.claude/skills`, subagent trong `~/.claude/agents`). Kiểm bằng `sdd-check`. Thông tin riêng của máy: `~/.config/specrail/profile.yaml`.

**Quy trình 7 bước — mỗi tài liệu được duyệt (hoặc góp ý → sửa → duyệt lại) mới sang bước sau:**
1. **BRD** — skill `std-brd`: vì sao làm, chỉ số đo được, ngoài phạm vi.
2. **SRS** — skill `std-srs`: UC + Entity + AC Given/When/Then. **Chưa có AC thì không code.**
3. **ARD** — skill `std-ard`: C4 (3 mức) + System Design Checklist bắt buộc + ADR + chuẩn code.
4. **API spec** — skill `std-api`: OpenAPI 3.1 + sequence diagram từng UC.
5. **Test** — subagent `test-writer` (skill `std-test`): viết test từ AC, test phải đỏ trước khi có code. Agent chính không sửa test.
6. **Code** — agent chính, skill `std-code`: `sdd-check code <path> --changed` không còn ERROR mới được commit.
7. **Review + PR + bằng chứng** — subagent `sdd-reviewer` mới mỗi vòng (tối đa 10 vòng), rồi skill `std-evidence`: báo cáo kèm bằng chứng build, deploy, AC trên dev, log/trace.

**Cấu trúc repo** (tạo bằng `specrail init`): `specs/` = hệ thống đang chạy; `changes/<tên>/` = thay đổi đề xuất (`proposal.md` có `**Status:** approved` khi user đã duyệt); `config/environments.yaml` = domain, app, service theo môi trường (không chứa secret).

**Hook đang chặn:** sửa code khi repo chưa có change được duyệt (`sdd-spec-gate`); agent chính sửa test (`sdd-tests-lock`); lệnh phá hoại (`sdd-destructive-guard`). Ngoại lệ có lý do (spike, script một lần, repo công cụ): file `.sdd-skip` ở gốc repo ghi lý do.

**Truy vết:** commit `<type>(UC-NNN): ...` (`sdd-check commit`); test tên `UC-NNN / AC-n` (`sdd-check trace`); hàm nghiệp vụ có `Implements: UC-NNN / AC-n`; mỗi tài liệu có `## History`.

**Nguyên tắc:** rule về tiền, quyền, pháp lý, kiến trúc → hỏi người, không tự đoán. Tự tìm (code, wiki, ticket, log) trước khi hỏi. Viết vừa đủ, gạch đầu dòng ngắn có nhãn in đậm, không đoạn văn dài; brownfield chỉ làm cho module đang sửa. Tài liệu có hình vẽ (skill `diagram-design`) khi hình rõ hơn chữ; **hình phải xuất PNG bằng `diagram-png <hinh.html>` và nhúng vào file .md** (`![tiêu đề](../diagrams/x.png)`), không chỉ để link HTML.
