# ARD-NNN: <Tên thiết kế>

## Metadata
- **ID:** ARD-NNN
- **BR / UC:** BR-NNN; UC-NNN, UC-NNN
- **Status:** draft | in-review | approved
- **Owner:** <tech lead>

## Context & Scope
<Hệ thống làm gì trong phạm vi thay đổi, ranh giới, cái gì không thay đổi.>

## C4 — Level 1: System Context
<Hình: specs/diagrams/ARD-NNN-context.html. Người dùng, hệ thống ngoài, quan hệ.>

## C4 — Level 2: Containers
<Hình: specs/diagrams/ARD-NNN-container.html. Service, DB, hàng đợi, cache; giao thức giữa chúng.>

## C4 — Level 3: Components
<Hình: specs/diagrams/ARD-NNN-component.html. Thành phần bên trong service bị chạm; port/adapter.>

## Data Model & Migration
<Bảng/cột mới hoặc đổi, chỉ mục, migration từng bước (expand–contract), cách rollback app.>

## Integration & Contracts
| Bên gọi | Bên nhận | Giao thức | Hợp đồng | Thay đổi | Phá vỡ? |
|---|---|---|---|---|---|

## System Design Checklist
| Hạng mục | Quyết định (hoặc N/A — lý do) |
|---|---|
| Scalability & load (req/s, dữ liệu, tăng trưởng) | |
| Timeouts (mọi lời gọi ra ngoài) | |
| Retry & backoff | |
| Idempotency (khoá, chống ghi trùng) | |
| Circuit breaker / bulkhead / fallback | |
| Consistency & transactions (outbox, saga) | |
| Concurrency (khoá, race condition, optimistic lock) | |
| Caching (TTL, invalidation, không làm nguồn sự thật) | |
| Pagination & query limits, indexes | |
| Backward compatibility & versioning | |
| Security (authn/authz, input validation, secrets, PII) | |
| Observability (log có traceId, metrics, alerts, dashboard) | |
| Failure modes (phụ thuộc chết thì sao) | |
| Deployment & rollback (feature flag, canary) | |
| Configuration (lấy từ config tập trung, không hard-code) | |

## Code Standards
- **Ngôn ngữ / phiên bản:** <Java 25 + Spring Boot / TypeScript + React>
- **Áp dụng:** skill `std-code` (ngưỡng: hàm ≤ 30 dòng, lồng if ≤ 2, không `any`, SQL parameterized…)
- **Lint / check:** <lệnh chạy, ví dụ `sdd-check code .`, `mvn checkstyle:check`, `pnpm lint`>

## Decisions (ADR)
- ADR-NNN: <tên> — <quyết định một dòng>

## Risks & Open Questions
- [ ] <rủi ro hoặc câu hỏi>

## History
- v1 (YYYY-MM-DD, <author>): initial
