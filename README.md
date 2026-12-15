# specrail

Chuẩn **Spec-Driven Development** cho Claude Code: cài **một lần mỗi máy**, `init` **một lần mỗi repo**. Đổi chuẩn ở đây, mọi repo nhận chuẩn mới.

Hình: [cài đặt](docs/install.html) · [quy trình 7 bước](docs/pipeline.html) · [5 tầng ép chuẩn](docs/enforce-layers.html)

## Có gì
| Phần | Vai trò |
|---|---|
| `skills/std-*` | 7 skill: `std-brd`, `std-srs`, `std-ard`, `std-api`, `std-test`, `std-code`, `std-evidence` — template + checklist từng bước |
| `agents/` | Subagent `test-writer` (viết test từ AC) và `sdd-reviewer` (review độc lập mỗi vòng) |
| `hooks/sdd_guard.py` | Hook PreToolUse: chặn sửa code khi chưa có spec được duyệt, chỉ `test-writer` được sửa test, chặn lệnh phá hoại |
| `bin/sdd-check` | Kiểm tự động: `doc`, `code`, `trace`, `commit` |
| `bin/diagram-png` | Xuất hình diagram-design (.html) ra PNG 2x để nhúng vào .md (cần Chrome) |
| `claude/CLAUDE.block.md` | Khối quy tắc chèn vào `~/.claude/CLAUDE.md` (có đánh dấu, gỡ được) |
| `templates/` | Khung repo (`specs/`, `changes/`, `config/environments.yaml`) và git hook |
| `configs/` | ESLint và Checkstyle theo chuẩn `std-code` |

## Cài trên một máy
```bash
git clone https://github.com/tientai241102/specrail.git ~/specrail
~/specrail/bin/specrail install
specrail doctor
```
- Điền `~/.config/specrail/profile.yaml` (Jira, Confluence, kênh duyệt, Azure DevOps). File này **không commit**.
- Secret (token, API key) để trong macOS Keychain; profile và config chỉ ghi tên khoá.
- Cần: Python ≥ 3.9, git, Claude Code, `~/.local/bin` trong `PATH`. Tuỳ chọn: `az`, `argocd`.

## Dùng trong một repo
```bash
cd <repo> && specrail init
```
- Tạo `specs/`, `changes/`, `config/environments.yaml` và git hook `commit-msg`, `pre-commit`.
- Không ghi đè file hay git hook đã có.

## Quy trình 7 bước
1. **BRD** (`std-brd`) → 2. **SRS** (`std-srs`, có AC Given/When/Then) → 3. **ARD** (`std-ard`, C4 + System Design Checklist) → 4. **API spec** (`std-api`, OpenAPI + sequence) → 5. **Test** (`test-writer`, đỏ trước code) → 6. **Code** (`std-code`, `sdd-check` sạch) → 7. **Review + bằng chứng** (`sdd-reviewer`, `std-evidence`).
- Mỗi tài liệu được duyệt (hoặc góp ý → sửa → duyệt lại) mới sang bước sau.
- Change được duyệt: `changes/<tên>/proposal.md` có `**Status:** approved` → hook mở quyền sửa code.

## Ngoại lệ
- Cả repo (spike, script một lần, repo công cụ): file `.sdd-skip` ở gốc repo, ghi lý do.
- Một dòng code: `sdd-allow: <RULE> <lý do>` — reviewer thấy danh sách này.

## Cập nhật / gỡ
```bash
specrail update      # git pull rồi cài lại
specrail uninstall   # gỡ khỏi máy, giữ profile
```
