# EVIDENCE: <change-name>

## Summary
- **Jira:** <key> → <trạng thái mới>
- **UC:** UC-NNN
- **Kết quả:** <đạt / chưa đạt, một câu>

## Code
- **PR:** <link>
- **Commit:** <sha>
- **Review:** <số vòng, lỗi chặn còn lại: 0>

## Build & Deploy
- **Pipeline:** <link run> — <succeeded/failed>
- **Argo CD:** app <tên>, revision <sha>, sync <Synced>, health <Healthy>

## Acceptance Criteria
| AC | Test | Kết quả tự động | Kiểm trên dev | Bằng chứng |
|---|---|---|---|---|
| AC-1 | <file test> | pass | pass | <traceId / request id> |

## Runtime Check
- **SigNoz:** <link query>, error rate trước <x%> → sau <y%>, p95 trước <a ms> → sau <b ms>
- **Logs:** <truy vấn và kết quả chính>

## Screenshots
| Ảnh | Chứng minh | Lúc chụp / môi trường |
|---|---|---|
| ![<mô tả>](evidence/<ten-anh>.png) | AC-1 | YYYY-MM-DD HH:MM, dev |

## Not Checked
- <mục chưa kiểm và lý do, hoặc "Không có">

## History
- v1 (YYYY-MM-DD, <author>): initial
