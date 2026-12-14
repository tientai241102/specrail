# API-UC-NNN: <Tên use case>

## Metadata
- **UC:** UC-NNN
- **ARD:** ARD-NNN
- **OpenAPI:** specs/api/<service>.openapi.yaml#<operationId>
- **Status:** draft | in-review | approved

## Participants
| Tên | Vai trò | Giao thức |
|---|---|---|

## Sequence Diagram
<Hình: specs/diagrams/API-UC-NNN-sequence.html (diagram-design, type Sequence).>

## Main Sequence
1. <A> → <B>: `<METHOD /path>` <payload chính>
2. <B> → <C>: <...>

## Error & Timeout Paths
- <điều kiện> → <mã lỗi, code, message, ai retry, timeout bao nhiêu>

## Contract Rules
- **Auth:** <cơ chế, scope>
- **Idempotency:** <header/khoá>
- **Timeouts:** <client timeout từng bước>
- **Rate limit:** <ngưỡng>

## History
- v1 (YYYY-MM-DD, <author>): initial
