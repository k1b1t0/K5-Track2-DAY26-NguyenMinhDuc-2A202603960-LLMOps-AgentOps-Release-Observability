# Báo cáo cá nhân · Day26 Release gate — HoVaTen-MSSV

Đổi tên file theo quy tắc `MSSV_HoTen.md`, ví dụ `20241234_NguyenVanAn.md`.

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Nguyễn Minh Đức
- MSSV (trùng `student.yaml`): 2A202603960
- Email: nguyenminhduc2882005@gmail.com
- Link repository: https://github.com/k1b1t0/K5-Track2-DAY26-NguyenMinhDuc-2A202603960-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy `eval`): ds-bc2e586331 (peak: ds-aa83ed463b)
- Hệ điều hành / Python: Linux (Arch/Omarchy) / Python 3.15

## 2. CP1 — Trace agent ADK

- Trace Example 1 (span tool), Example 2 (tên/tag/metadata), Example 3 (span từng agent), Example 4 (score), mỗi trace ghi trace id + ảnh hoặc link:
- Trace id Example 4 (score `user-feedback`=1): `5f72e419d5f420a90355c30b7955320c`. Example 1 (span tool): `c0fb840b10b4e73aada04dffef9ad940`; Example 2 (`hello-agent-request`): `b6ef7ea15799023f529540a8721c6226`; Example 3 (`research-pipeline`): `74ddfbd247827224f6f59af66d071c3d`.
- Vì sao Example 2 phải dùng `run_async()`: `propagate_attributes` đặt thuộc tính qua OTel context; `run()` chạy generator đồng bộ trong thread khác nên context không được truyền sang, attribute không vào span. `run_async()` chạy cùng event loop/context nên giữ được.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a`
- Trường nào nằm trong digest, trường nào không, vì sao: digest gồm model, params, prompt, tools (quyết định hành vi). name, description, commit_message không vào digest vì chỉ là mô tả, đổi chúng không đổi hành vi.
- Metric baseline v1: score 63.3% (category 90.0%, priority 40.0%, escalate 60.0%), json_valid 95.0%, tool_error 0.0%, p95 1082 ms, cost/item $0.000064.
- Field yếu nhất: priority (40.0%). 2 trace minh họa (version `v1-417e8368`): ticket T005, trace `99d3bf45426d1883b6042754be4ba4ba`, output priority=P3 sai; ticket T012, trace `7b33ec4a4eef3970f5742fc2fdb97f06`, output priority=P3 sai. Tổng 12/20 ticket sai priority.
- Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký: tôi thử sửa bundle đã đăng ký (đổi temperature, vì v1 không còn là production nên thử trên v2) rồi chạy `eval --label production`: CLI báo "digest sha256:8dac44b8f988b23a khác sha256:ff53ebdb8c7ab232 trong registry" và từ chối chạy (`submission/evidence/cp2-tamper-v1.txt`), sau đó đã hoàn tác bằng git. Lý do: vì version trong registry phải bất biến để rollback khôi phục đúng thứ đã chạy.

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: `gate` baseline đầy đủ vs `eval --limit 10` → INCONCLUSIVE (exit 2), lý do candidate n=10 < min_samples=15 (`submission/evidence/cp3-gate-inconclusive.txt`).
- Lần thử với bundle `scratch/v1-temp.yaml` (temperature 0.9): FAIL (exit 1); score 63.3% → 48.3%, `score_drop`=0.15 > 0.02 hỏng; 4 check còn lại đạt (`cp3-gate-temp.txt`).
- INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS: FAIL là đủ bằng chứng và có check hỏng; INCONCLUSIVE là chưa đủ bằng chứng (mẫu ít, judge chưa chấm đủ) nên chưa biết tốt hay xấu, không được cho đi tiếp.
- Vì sao `score_drop` so với baseline: ngưỡng tuyệt đối bỏ lọt bản tụt vài điểm nhưng vẫn trên ngưỡng; so với baseline bắt được mọi suy giảm tương đối.

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`: thêm luật priority P1/P2/P3, luật escalate và 1 ví dụ vào prompt; temperature 0.2 → 0.1. Nhắm vào priority (40%) và escalate (60%).
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | 63.3% | 88.3% |
| category / priority / escalate | 90.0 / 40.0 / 60.0 | 95.0 / 90.0 / 80.0 |
| p95 latency | 1082 ms | 1138 ms |
| cost / item | $0.000064 | $0.000083 |

- Đánh đổi: p95 ×1.05 (giới hạn 1.3), cost ×1.30 (giới hạn 2.0); cả hai trong ngưỡng.
- Release `paused`: rel-7b94508d8f (judge_coverage 75% < 90%); `promoted`: rel-f6e9d3e108. Evidence: `submission/reports/rel-*-gate.json`.
- Link PR có check `eval-gate` xanh: PR #1: https://github.com/k1b1t0/K5-Track2-DAY26-NguyenMinhDuc-2A202603960-LLMOps-AgentOps-Release-Observability/pull/1 (xem trạng thái check trong ảnh `github-pr1.jpg`)
- So sánh trace v1 và v2 trên cùng ticket T005: v1 `99d3bf45426d1883b6042754be4ba4ba` (priority sai) vs v2 `adc1a8c8e961b19c8b641a4cb783ec28` (priority đúng). Ticket T012: v1 `7b33ec4a4eef3970f5742fc2fdb97f06` vs v2 `8c4b44b5155557ffab95ba2daab66552`.

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (UTC 2026-12-12): 14:01:27 gate chặn v3 (rel-67ea550b34) → 14:01:40 override INC-2603 (rel-ff9ef7e44d) → 14:01:4x eval production thấy tool_err 100%, score 78.3% → 14:01:51 rollback về v2 (rel-def1b358a3, ticket INC-2604).
- **Thay đổi trong hotfix**: chỉ trường `tools`: tham số `order_id` → `orderId` (commit "Đồng bộ naming camelCase theo Order API v2").
- **Nguyên nhân gốc**: backend lookup_order cần `order_id`, tool schema mới sai → 400 Bad Request. Gate: tool_error_rate 1.0 (≤0.05), score_drop 0.10 (≤0.02), p95 ratio 1.896 (≤1.3). Trace (version `v3-58c3a16e`, tool lỗi, latency >2100 ms): T005 `65c278caa5a38e04c9407bc553dd13a7`, T016 `c366cc4ff3d7c5b2c64416ef2cb2beac`; tổng 9/20 ticket có tool error.
- **Nếu policy chỉ có ngưỡng tuyệt đối**: tool_error_rate=1.0 vẫn vượt 0.05 nên bị bắt; nhưng score 78.3% có thể lọt nếu ngưỡng tuyệt đối thấp, và p95 tăng ×1.9 không bắt được nếu không có check tương đối.
- **Override:** reason "Sales yêu cầu lên gấp...", ticket INC-2603. Kiểm soát: chỉ override có tên trong allowed_overrides, bắt buộc reason+ticket, cần người thứ hai duyệt, ghi audit, tự hết hạn và có kế hoạch rollback.
- **Rollback:** `rollback --to-version 2 --reason ... --ticket INC-2604`, mất vài giây; chỉ dời nhãn production, không build/deploy lại.
- **Phòng ngừa:** thêm check tool-schema contract test với backend trước khi merge; giữ các ngưỡng tương đối (score_drop, p95) vì bắt được lỗi mà ngưỡng tuyệt đối bỏ lọt; override cần người duyệt thứ hai và tự hết hạn; canary 5% trước khi promote toàn bộ; cảnh báo production khi tool_error_rate > 5%.
- Link PR (PR #1 của repo, nhánh nguyenminhduc → main): https://github.com/k1b1t0/K5-Track2-DAY26-NguyenMinhDuc-2A202603960-LLMOps-AgentOps-Release-Observability/pull/1 (ảnh: `submission/evidence/github-pr1.jpg`). Lưu ý: tôi mở một PR gộp toàn bộ công việc thay vì tách PR riêng cho v2 và hotfix.

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: `tests/test_my_canary.py` kiểm tra (1) session đã gán giữ nguyên cohort khi tăng tỉ lệ 5%→50%, (2) sau `abort` session mới vào stable và trả về đúng danh sách session canary đã sắp xếp để drain. Hash ổn định theo session_id vẫn chưa đủ vì tỉ lệ đổi làm ngưỡng bucket đổi: session có bucket 5–24 sẽ chuyển từ stable sang canary giữa chừng nếu mỗi lượt đánh giá lại; cần lưu assignment một lần.
- B2 — Drift: PSI = 0.7422 → mức `drift` (giao_tre tăng 25%→57.5%, hang_hong giảm 30%→5%). Bundle không đổi (v2) nhưng score trên dữ liệu peak là 90.0% (cat 90.0, pri 90.0, esc 90.0) so với 88.3% trên dữ liệu thường, nên metric vẫn đổi do phân phối đầu vào. Đề xuất: cảnh báo khi PSI > 0.2 kéo dài nhiều ngày liên tiếp hoặc kèm sụt metric, để tránh báo động giả vì dao động theo mùa.

## 8. Khó khăn và cách xử lý

- Lỗi đã gặp: (1) `.env` ban đầu điền sai Langfuse key (dùng chuỗi mẫu), sửa bằng cách tạo lại API key trong Project Settings; (2) endpoint cũ `/api/public/traces` của Langfuse trả 410, dùng `/api/public/v2/observations` để lấy trace id; (3) lọc Langfuse theo `Version = v1` ra 0 kết quả vì version thực tế là `v1-417e8368`, phải lọc đúng chuỗi hoặc dùng "contains".

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus): hoàn thành CP1–CP5 và cả hai bonus; còn thiếu check xanh/đỏ riêng cho từng PR nên tự chấm trừ phần CP4/CP5 liên quan PR.
- Điều bạn học được nhiều nhất: gate tương đối so với baseline và nhãn di động có audit giúp phát hành và rollback an toàn; rollback chỉ là dời nhãn.

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: slide Day26, README/CHECKPOINTS của lab, tài liệu Langfuse và Google ADK.
- Công cụ AI đã dùng, dùng cho phần nào: trợ lý AI Antigravity hỗ trợ viết code TODO (bundle/gate/release/canary/drift/CP1), chạy lệnh CLI và soạn nháp báo cáo; tôi đã đọc và kiểm tra lại kết quả.

## Phụ lục — Ảnh bằng chứng (`submission/evidence/`)

- `langfuse-dashboard.png`: tổng quan trace trên Langfuse.
- `langfuse-v1.png`, `langfuse-v2.png`, `langfuse-v3.png`: lọc trace theo version (`v1-417e8368`: 90 trace; `v2-ff53ebdb`: 100 trace; `v3-58c3a16e`: 20 trace).
- `pr-eval-gate-green.png`: workflow `eval-gate` xanh (11 test pass, gate không lỗi).
- `pr-eval-gate-red.jpg`: workflow `eval-gate` đỏ ở bước "Eval gate cho các bundle trong PR" (exit code 1) — đây là lần chạy gate trên `release/bundles/v1.yaml` (trùng production nên gate từ chối), không phải run riêng cho `v3-hotfix.yaml`; việc chặn hotfix được chứng minh bằng `cp5-blocked.txt` và audit log.
- `github-pr1.jpg`: PR #1.
