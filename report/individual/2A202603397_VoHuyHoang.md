# Báo cáo cá nhân · Day26 Release gate - VoHuyHoang-2A202603397

> Nhận định trong báo cáo cần dựa trên trace, report và audit của chính mình. Không đưa API key hoặc dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Vo Huy Hoang
- MSSV: 2A202603397
- Email: 26ai.hoangvh4@vinuni.edu.vn
- Link repository: https://github.com/ferr2764/K5-Track2-DAY26-VoHuyHoang-2A202603397-LLMOps-AgentOps-Release-Observability
- Dataset version: `ds-80c913e82a` (20 ticket; báo cáo baseline có judge coverage 100%).
- Hệ điều hành / Python: Windows 11 / Python 3.12.10

## 2. CP1 - Trace agent ADK

Các trace đã được gửi lên Langfuse và ảnh chụp nằm trong [`submission/evidence/CP1/`](../../submission/evidence/CP1/).

| Ví dụ | Trace ID | Bằng chứng |
|---|---|---|
| Example 1 - tool call `say_hello` | `65d60497670bec5c5b67859643852fc6` | [Ảnh trace có span `say_hello`](../../submission/evidence/CP1/cp1-example1-tool-span.png) |
| Example 2 - trace có tags `google-adk`, `cookbook` | `144eeae3433c536a832180819c35f413` | [Ảnh trace có tags](../../submission/evidence/CP1/cp1-example2-named-trace-tags.png) |
| Example 3 - workflow researcher → writer | `af4c194c129fe630a38d14d0f26a4b4e` | [Ảnh hai agent và các lần gọi model](../../submission/evidence/CP1/cp1-example3-research-pipeline.png) |
| Example 4 - score user feedback | `f8de10ff19d9ae2d77a609c09588600e` | [Ảnh trace `adk-request`, score `user-feedback: 1.00`](../../submission/evidence/CP1/cp1-example4-user-feedback-score.png) |

Example 2 dùng `run_async()` để chạy agent trong async context. Nhờ vậy OTel context được giữ khi ADK thực thi và các thuộc tính do `propagate_attributes` đặt có thể gắn vào trace. Ảnh Example 2 cho thấy hai tags `google-adk` và `cookbook`.

**Kết quả chạy:** script chạy hết bốn ví dụ; Example 3 in đầu ra của researcher và writer; Example 4 in trace ID `f8de10ff19d9ae2d77a609c09588600e`. Lần chạy trước từng gặp giới hạn Gemini 429 và khác biệt cú pháp `Workflow.edges`; sau đó CP1 chạy thành công qua endpoint OpenAI-compatible với LiteLLM.

## 3. CP2 - Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a` (registry v1, model `logix-mini`).
- Dataset: `ds-80c913e82a`, 20 ticket, judge coverage 100%.
- Trường trong digest: `model`, `params`, `prompt`, `tools`, vì chúng quyết định hành vi trợ lý. Metadata như `name`, `description`, `commit_message` không nằm trong digest vì không thay đổi hành vi. JSON được chuẩn hóa theo thứ tự key để digest không đổi chỉ vì thứ tự khai báo khác nhau.
- Metric baseline từ [`eval-v1-417e8368.json`](../../submission/reports/eval-v1-417e8368.json): score `71.67%`; category accuracy `90%`; priority accuracy `70%`; escalate accuracy `55%`; JSON hợp lệ `100%`; tool error `0%`; p95 latency `1082.3 ms`; cost/item `$0.000064`.
- Field yếu nhất là `escalate` (55%). Hai ví dụ sai trong report: ticket `T008`, output dự đoán `escalate=true` trong khi nhãn đúng là `false`, trace `4493c542bdb3dff4afce958b677fbe42`; ticket `T010`, output cũng dự đoán `escalate=true` trong khi nhãn đúng là `false`, trace `91abda41a0df7643dd4823e92dd6dd9c`. Ảnh [trace T008 với metadata version v1](../../submission/evidence/CP2/cp2-langfuse-v1-trace-metadata.png) xác nhận version `v1-417e8368`, digest và dataset; ảnh [danh sách trace đã lọc theo user ID](../../submission/evidence/CP2/cp2-langfuse-filter-v1.png) cho thấy các trace baseline/candidate trong lần eval. Có thể mở T008/T010 theo trace ID trên project Langfuse để đối chiếu input và output.
- Nếu sửa `v1.yaml` sau khi đăng ký, CLI sẽ tính digest mới và dừng khi thấy digest không khớp registry; `eval --label production` không chạy trên file đã bị sửa. Đây là điều cần có để version đã phát hành luôn trỏ tới đúng nội dung cấu hình cũ; muốn thay đổi phải tạo bundle/version mới.

## 4. CP3 - Eval gate

- Lần INCONCLUSIVE: chạy `eval --bundle release/bundles/v1.yaml --limit 10`, sau đó gate report đó với baseline `eval-v1-417e8368.json`. Kết quả `INCONCLUSIVE` vì candidate chỉ có 10 mẫu, thấp hơn `min_samples: 15`; log: [`gate-inconclusive.txt`](../../submission/evidence/CP3/gate-inconclusive.txt), report: [`gate-inconclusive.json`](../../submission/reports/gate-inconclusive.json).
- Lần thử với bundle `scratch/`: đổi temperature từ `0.2` lên `1.0` trong `scratch/v1-temp.yaml`; candidate có digest `sha256:1d133cb06a51e266`, 20 mẫu và coverage 100%. Kết quả `FAIL`: `score_drop` là `0.0500`, vượt ngưỡng `0.0200`. Bốn check còn lại đạt: JSON hợp lệ `1.0000 >= 0.95`, tool error `0.0000 <= 0.05`, p95 latency ratio `1.0000 <= 1.3`, cost ratio `1.0000 <= 2.0`. Score giảm từ baseline `71.67%` xuống `66.67%`; log: [`gate-temp.txt`](../../submission/evidence/CP3/gate-temp.txt), report: [`gate-temp.json`](../../submission/reports/gate-temp.json).
- `INCONCLUSIVE` nghĩa là chưa đủ bằng chứng để quyết định, còn `FAIL` nghĩa là đã đủ mẫu/coverage nhưng một hay nhiều check vi phạm policy. Không thể coi `INCONCLUSIVE` là PASS vì thiếu dữ liệu không chứng minh candidate an toàn.
- `score_drop` được so với production baseline để phát hiện regression so với chất lượng đang chạy. Trong lần này candidate giảm 5 điểm phần trăm, lớn hơn mức giảm tối đa 2 điểm phần trăm cho phép, dù các metric latency và cost không đổi.

## 5. CP4 - Candidate và phát hành

- Trong `v2.yaml`, bổ sung quy tắc escalation để phân biệt ticket cần xử lý khẩn cấp/đơn hỏng/giao trễ nghiêm trọng/cần nhân viên can thiệp với câu hỏi thông tin chung. Thay đổi nhắm vào field yếu nhất ở CP2 là `escalate`.
- Kết quả CI local so với baseline production (20 ticket, cùng dataset `ds-80c913e82a`):

| Metric | v1 | v2 |
|---|---|---|
| score | 71.7% | 81.7% |
| category / priority / escalate | 90% / 70% / 55% | 90% / 70% / 85% |
| p95 latency | 1082 ms | 1110 ms |
| cost / item | $0.000064 | $0.000074 |

- Đánh đổi cost/latency so với giới hạn trong policy: p95 tăng khoảng 2.51% (ratio `1.0251`, dưới giới hạn `1.3`); cost/item tăng khoảng 15.62% (ratio `1.1562`, dưới giới hạn `2.0`). Score tăng 10 điểm phần trăm; cả năm check gate đều PASS.
- Release `paused`: `rel-496d333e20`, judge coverage 75% ở baseline và candidate, dưới policy 90%; audit giữ production ở v1. Log: [`release-paused.txt`](../../submission/evidence/CP4/release-paused.txt); reports: [`baseline`](../../submission/reports/rel-496d333e20-baseline.json), [`candidate`](../../submission/reports/rel-496d333e20-candidate.json), [`gate`](../../submission/reports/rel-496d333e20-gate.json).
- Release `promoted`: `rel-0b24cd19c3`, đủ 20/20 judge, gate PASS và production chuyển sang v2. Log: [`release-promoted.txt`](../../submission/evidence/CP4/release-promoted.txt); reports: [`baseline`](../../submission/reports/rel-0b24cd19c3-baseline.json), [`candidate`](../../submission/reports/rel-0b24cd19c3-candidate.json), [`gate`](../../submission/reports/rel-0b24cd19c3-gate.json). `status` xác nhận production là v2, digest `sha256:69a178264de9f654`.
- Link PR có check `eval-gate` xanh: https://github.com/ferr2764/K5-Track2-DAY26-VoHuyHoang-2A202603397-LLMOps-AgentOps-Release-Observability/pull/4/checks. PR #4 chỉ đổi `v2.yaml`; ảnh check xanh: [`cp4-pr-v2-eval-gate-green.png`](../../submission/evidence/CP4/cp4-pr-v2-eval-gate-green.png).
- So sánh cùng ticket `T014`: v1 trace `6ade61ba5d238a021097ab848c3e556a` dự đoán `escalate=true` (sai; gold là `false`), còn v2 trace `b71f2fcc5203f6fbe6f405f336e0c26a` dự đoán `escalate=false` (đúng). Ảnh Langfuse đặt hai trace cạnh nhau: [`cp4-trace-v1-vs-v2-T014.png`](../../submission/evidence/CP4/cp4-trace-v1-vs-v2-T014.png).

## 6. CP5 - Báo cáo sự cố hotfix

- Timeline (GMT+7, 2026-12-12): 15:34 release `rel-12a021bbb2` bị gate FAIL/action `blocked`; 15:36 release `rel-fc9aef3260` override-promote v3; sau đó eval production v3 ghi report [`eval-after-override-v3.json`](../../submission/reports/eval-after-override-v3.json), xác nhận score `70.00%`; 15:40 release `rel-072070c111` rollback, production trở lại v2. Bằng chứng gồm log [`release-blocked.txt`](../../submission/evidence/CP5/release-blocked.txt), [`rollback.txt`](../../submission/evidence/CP5/rollback.txt), audit [`audit_log.jsonl`](../../release/audit_log.jsonl) và báo cáo eval sau override. `release-override.txt` hiện lưu lần thử lặp bị từ chối vì candidate đã là production, nên không dùng làm bằng chứng cho lần override thành công; bản ghi audit `rel-fc9aef3260` là bằng chứng của lần đó.
- Thay đổi trong hotfix (`diff` với v2): chỉ pinned field `params` đổi; `temperature` tăng từ `0.2` lên `1.0` (digest v2 `sha256:69a178264de9f654`, v3 `sha256:68f278877779482f`).
- Nguyên nhân gốc và bằng chứng: với cùng 20 ticket, score giảm từ `81.67%` xuống `70.00%` (giảm `11.67` điểm phần trăm, gate cho phép tối đa `2`). Category giảm `90% → 85%`, priority `70% → 65%`, escalate `85% → 60%`. Ví dụ T008: dự đoán `escalate=true` dù gold là `false`, trace `f861024a311ec1eafa78a1f6349c8e61` ([ảnh Langfuse](../../submission/evidence/CP5/cp5-trace-T008.png)); T010 cũng dự đoán `true` thay vì `false`, trace `d6b6660ec07991c759bb49090a760d52` ([ảnh Langfuse](../../submission/evidence/CP5/cp5-trace-T010.png)). Candidate report: [`rel-12a021bbb2-candidate.json`](../../submission/reports/rel-12a021bbb2-candidate.json); gate report: [`rel-12a021bbb2-gate.json`](../../submission/reports/rel-12a021bbb2-gate.json).
- Nếu policy chỉ có các ngưỡng tuyệt đối hiện tại, lỗi regression chất lượng này có thể lọt qua: JSON hợp lệ `100%` vẫn trên mức tối thiểu `95%`, tool error `0%` dưới mức tối đa `5%`; p95 và cost không đổi. Check tương đối `score_drop=0.1167 > 0.02` mới chặn được hotfix.
- Override: release `rel-fc9aef3260` dùng `emergency-promotion-v1`, reason `Emergency override for incident INC-20261212-01 during the release drill; regression accepted temporarily for observation`, ticket `INC-20261212-01`; audit ghi action `override-promoted` và production chuyển sang v3. Override nên giới hạn theo allowlist, yêu cầu lý do/ticket, ghi actor/audit, thông báo người chịu trách nhiệm và đặt thời hạn rollback.
- Rollback: `python src/run.py rollback --to-version 2 --reason "Rollback faulty v3 hotfix after observing regression" --ticket INC-20261212-01`; release `rel-072070c111` ghi lúc `15:40:24 GMT+7`. Registry xác nhận production -> v2, digest `sha256:69a178264de9f654`. Đây là thao tác dời nhãn tới version đã đăng ký, không cần sửa hoặc triển khai lại code, nên nhanh và khôi phục đúng bundle đã biết.
- Phòng ngừa: gate so candidate với production baseline; bundle/version bất biến; không merge PR đỏ; override giới hạn allowlist, bắt buộc reason/ticket, actor và audit, kèm kế hoạch rollback.
- Link PR có check `eval-gate` đỏ: PR #5 `Add generated v3 hotfix for review`; ảnh [`cp5-pr-red.png`](../../submission/evidence/CP5/cp5-pr-red.png) cho thấy `eval-gate / gate (pull_request)` thất bại. PR không được merge.

**Trạng thái nộp CP5:** các ảnh/log CP5 và registry/audit/reports đã có trong `main`. Theo danh sách bundle được commit trên `main`, `release/bundles/v3-hotfix.yaml` chưa có; bundle đó vẫn thuộc PR #5 đang đỏ và không được merge. Nếu yêu cầu nộp bắt buộc bundle do `make-fault` sinh nằm trên `main`, cần đưa đúng file bundle sang một PR nộp riêng có check xanh mà không làm hợp thức hóa/merge PR hotfix đỏ.

## 7. Bonus

### B1 - Canary sticky theo session

`StickyRouter` chỉ băm `session_id` theo tỷ lệ canary hiện tại khi session xuất hiện lần đầu, rồi lưu cohort trong `assignments`. Các lượt tiếp theo luôn lấy cohort đã lưu, kể cả khi tăng tỷ lệ canary. Vì vậy hash ổn định một mình chưa đủ: cùng một bucket có thể nằm ngoài ngưỡng 5% nhưng nằm trong ngưỡng 25%; nếu so lại bucket ở mỗi lượt, session đang mở sẽ đổi bundle giữa chừng. `abort()` đặt tỷ lệ về 0, chặn session mới vào canary và trả về danh sách session canary hiện tại theo thứ tự để drain; session đang mở vẫn giữ cohort cho tới khi kết thúc.

Đã thêm ba test riêng trong [`tests/test_my_canary.py`](../../tests/test_my_canary.py): giữ cohort khi tăng tỷ lệ, abort/drain và đưa session mới về stable, giải phóng assignment khi session kết thúc. Chạy test bonus: `9 passed` (gồm test canary và PSI).

### B2 - Drift đầu vào

Chạy `python src/run.py drift`: PSI giữa phân phối category main của tôi và peak là **0.1438 (`watch`)**. Category `giao_tre` tăng từ 45.0% lên 57.5%, `hang_hong` giảm từ 15.0% xuống 5.0%; các category còn lại thay đổi ít hoặc không đổi. Log: [`drift.txt`](../../submission/evidence/B2/drift.txt).

Chạy `python src/run.py eval --label production --dataset peak`: report [`eval-v2-peak-B2.json`](../../submission/reports/eval-v2-peak-B2.json) có 20/20 ticket được chấm. So với baseline main v2 trong CP4, score giảm **81.7% → 78.3%**; category accuracy **90% → 80%**, priority **70% → 75%**, escalate **85% → 80%**, JSON hợp lệ **100% → 90%**. p95 latency là **1103 ms** so với 1110 ms và cost/item giữ ở **$0.000074**. Bundle production vẫn là v2; những thay đổi metric này xuất hiện khi phân phối dữ liệu đổi.

Ngưỡng cảnh báo theo bài: PSI dưới 0.1 là stable, 0.1–0.2 là watch, trên 0.2 là drift đáng kể. Để hạn chế báo động giả, nên yêu cầu PSI vượt ngưỡng trong nhiều cửa sổ liên tiếp và kiểm tra metric trên dữ liệu mới trước khi hành động. Lần eval peak này không gửi được trace vì môi trường chặn kết nối Langfuse; report offline vẫn được lưu để đối chiếu metric.

## 8. Khó khăn và cách xử lý

- CP1 ban đầu gặp giới hạn Gemini 429 và khác biệt API `Workflow/Edge` giữa ví dụ và phiên bản ADK cài trong môi trường. Đã kiểm tra schema thực tế của `Edge`, điều chỉnh workflow theo API đang cài, rồi dùng LiteLLM qua endpoint OpenAI-compatible để chạy đủ bốn ví dụ và gửi trace lên Langfuse.
- CP3: candidate chỉ có 10 mẫu được đánh dấu INCONCLUSIVE; một candidate thử nghiệm đủ 20 mẫu bị FAIL vì score giảm 5 điểm phần trăm, vượt ngưỡng 2 điểm. Điều này giúp phân biệt thiếu dữ liệu với regression đã được xác nhận.
- CP5: lần release đầu bị PAUSED do judge coverage 75%, nên chạy lại với timeout mặc định để đủ coverage. Hotfix sau đó bị chặn bởi score-drop; override chỉ dùng trong drill với ticket `INC-20261212-01`, được ghi audit và rollback về v2.

## 9. Tự đánh giá

- Điểm tự chấm tạm tính theo `RUBRIC.md`: 96/100

- Điều học được nhiều nhất: release cần so candidate với baseline và yêu cầu đủ coverage; một bản có JSON hợp lệ, không lỗi tool và latency/cost ổn vẫn có thể nguy hiểm nếu chất lượng giảm. Digest và version bất biến cho biết chính xác cấu hình nào được đánh giá; audit cho phép theo dõi promote, override và rollback. Trong drill này gate chặn v3 khi score giảm 11.67 điểm, còn rollback chỉ cần chuyển nhãn production về version 2.

## 10. Tài liệu tham khảo

- Tài liệu lab trong repository: [`README.md`](../../README.md), [`CHECKPOINTS.md`](../../CHECKPOINTS.md), [`RUBRIC.md`](../../RUBRIC.md), [`SUBMISSION.md`](../../SUBMISSION.md).
- Google ADK và Langfuse theo cấu hình CP1 trong [`src/part1_adk_tracing.py`](../../src/part1_adk_tracing.py); kết quả thực nghiệm được dẫn bằng trace ID và ảnh evidence ở các phần trên.


