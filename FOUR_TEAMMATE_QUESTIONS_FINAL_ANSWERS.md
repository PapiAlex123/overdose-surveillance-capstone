# Four Teammate Questions - Final Answers

Audit date: 2026-12-03. This report distinguishes source inspection, local runtime checks, prior mocked tests, and live model execution. No production behavior was changed. No reserved evaluation copies were inspected or loaded.

## 1. What is the Qwen model license and what hardware was used?

### CONFIRMED - project configuration and local runtime

The project agent is configured in [investigation_agent.py](investigation_agent.py) with model tag `qwen3:4b`, local endpoint `http://localhost:11434/api/chat`, non-streaming requests, `think: false`, and request timeouts of 120 or 180 seconds depending on the path.

The local Ollama runtime was independently checked without sending an inference request:

- Executable: `C:\Users\alexj\AppData\Local\Programs\Ollama\ollama.exe`
- Ollama version: `0.40.19`, confirmed by `ollama --version` and `GET http://127.0.0.1:11434/api/version`
- Installed tag: `qwen3:4b`
- Local short ID shown by `ollama list`: `359d7dd4bcda`
- Full local digest from `/api/tags`: `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`
- Local package size: 2,497,293,931 bytes, displayed by Ollama as 2.5 GB
- The Ollama process was running during the check.

The official Ollama model page identifies the `qwen3:4b` package as Qwen3, approximately 4.02B parameters, Q4_K_M quantization, and Apache License Version 2.0. The official Qwen3-4B model card also reports `apache-2.0`.

### CONFIRMED - host hardware

The Windows host independently reported:

- Manufacturer/model: Dell XPS 15 9510
- CPU: 11th Gen Intel Core i7-11800H
- CPU topology: 8 physical cores / 16 logical processors
- RAM: 15.73 GiB reported, consistent with a 16 GB configuration
- GPU: NVIDIA GeForce RTX 3050 Ti Laptop GPU
- Integrated graphics: Intel UHD Graphics
- OS: Microsoft Windows 11 Home, 64-bit, build 10.0.26300

These independently observed facts match the project owner's supplied hardware summary.

### PARTIALLY VERIFIED - hardware actually used for inference

The machine and Ollama installation are verified, but actual inference-device allocation is not. No live Qwen generation was run in this audit, and no Ollama runtime log or benchmark proves CPU-only, GPU-only, or mixed execution. Therefore the defensible statement is: the intended local host is the Dell XPS 15 9510, but the hardware path actually used for Qwen inference remains unverified.

### RECOMMENDED NEXT STEP

For a separate approved live test, record Ollama runtime/device information during inference, the exact model digest, prompt settings, cold/warm state, and whether the NVIDIA GPU was used. Do not infer GPU use from GPU presence alone.

## 2. What is the formal reference list?

### CONFIRMED - implemented project methods and software

The following are relevant to what is actually implemented, not merely proposed:

1. Qwen Team. (2025). *Qwen3 Technical Report*. arXiv:2505.09388. DOI: `10.48550/arXiv.2505.09388`. Official source: [arXiv:2505.09388](https://arxiv.org/abs/2505.09388). The report states that Qwen3 models are publicly accessible under Apache 2.0.
2. Qwen. (2025). *Qwen3-4B Model Card*. Official source: [Hugging Face Qwen/Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B). This is the model family documentation corresponding to the configured model tag; the card lists `apache-2.0`.
3. Ollama. (2026). *qwen3:4b Library Page*. Official source: [Ollama qwen3:4b](https://ollama.com/library/qwen3:4b). This documents the Ollama package, quantization, size, and Apache 2.0 license displayed for the local tag.
4. Ollama. (2026). *API documentation*. Official source: [Ollama API introduction](https://github.com/ollama/ollama/blob/main/docs/api/introduction.mdx). This is relevant because the agent sends local `/api/chat` requests and uses the local base URL described by Ollama.
5. Ramírez, S. (2026). *FastAPI documentation*. Official source: [FastAPI](https://fastapi.tiangolo.com/). This is the web framework used by [api_server.py](api_server.py) for the current backend and read-only evidence routes.
6. Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3rd ed.). OTexts. Official source: [Forecasting: Principles and Practice](https://otexts.com/fpp3/). The project uses simple historical mean/median and moving-average baselines and reports MAE, RMSE, and MASE; the textbook is a methodological reference for those forecasting concepts and rolling out-of-sample evaluation.
7. Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, 22(4), 679-688. DOI: [10.1016/j.ijforecast.2006.03.001](https://doi.org/10.1016/j.ijforecast.2006.03.001). This is the formal reference for MASE, which is used in [metrics.py](ml_engine/evaluation/metrics.py) and the Phase 2U benchmark.
8. Project authors. (2026). *Phase 2O-2S Methodology*, *Phase 2T Integration Test Report*, and *Phase 2U Evaluation Methodology*. Internal project documentation: [PHASE_2O_2S_METHODOLOGY.md](PHASE_2O_2S_METHODOLOGY.md), [PHASE_2T_INTEGRATION_TEST_REPORT.md](PHASE_2T_INTEGRATION_TEST_REPORT.md), and [PHASE_2U_EVALUATION_METHODOLOGY.md](PHASE_2U_EVALUATION_METHODOLOGY.md). These are the authoritative references for this project's synthetic dataset boundary, empirical upper-tail score definition, evidence contract, and evaluation settings.
9. Project authors. (2026). *Frozen Stage 4 v1 synthetic dataset and publication artifacts*. The implemented source identity is `frozen_stage4_v1`, source view `preliminary_view`, development copies 01-15, and pinned Phase 2G publication `ensemble-evidence-20261203T234718Z-51c3d623eb33`, as enforced by [published_evidence_config.py](ml_engine/config/published_evidence_config.py) and [published_reader.py](ml_engine/models/ensemble/published_reader.py).

### PARTIALLY VERIFIED - descriptive specialist references

The emerging-substance, geographic, and polysubstance components are project-specific descriptive computations documented in [SPECIALISTS.md](ml_engine/models/SPECIALISTS.md) and implemented in [specialists.py](ml_engine/models/specialists.py). They use frequency comparisons, geographic counts, and normalized encounter-level screen co-occurrence. The audit found no external paper or standard that the implementation claims to reproduce, so no additional method citation is presented as though it were the source of those algorithms.

The empirical upper-tail surprise formula is explicitly a project method documented in [evidence_tools.py](ml_engine/models/ensemble/evidence_tools.py) and [PHASE_2U_ANOMALY_RESULTS.md](PHASE_2U_ANOMALY_RESULTS.md). It is not cited or described as a calibrated p-value.

### RECOMMENDED NEXT STEP

Use the numbered list above as the formal bibliography, retaining access dates and exact model digests in the final capstone document. Do not cite seasonal-naive forecasting, supervised threat classification, calibrated probabilities, or teammate models as implemented methods; they are not established by the current source and reports.

## 3. What is the scored evaluation of the live investigation path, including latency and review protocol?

### CONFIRMED - what was tested

Phase 2T reports document deterministic mocked-agent verification, not a live model evaluation:

- [PHASE_2T_AGENT_VERIFICATION.md](PHASE_2T_AGENT_VERIFICATION.md) reports one mocked `get_ensemble_assessment` path with identity, provenance, and `undetermined` preservation.
- [PHASE_2T_INTEGRATION_TEST_REPORT.md](PHASE_2T_INTEGRATION_TEST_REPORT.md) reports 6/6 focused Phase 2T tests and 114 total regression tests at that time: 113 passed, 1 skipped, 0 failed.
- The current Phase 2U regression run reported 112 tests: 111 passed, 1 skipped, 0 failed. Phase 2U did not evaluate Qwen generation.
- The approved evidence agent exposes seven read-only tools: weekly evidence, forecast comparison, anomaly comparison, component disagreement, prior evidence context, ensemble assessment, and specialist evidence. Argument models are strict, identity-scoped, and reject unsupported fields/tools in [evidence_tools.py](ml_engine/models/ensemble/evidence_tools.py).
- As-of validation and missing-evidence behavior are tested structurally. The agent prompt explicitly prohibits target-derived claims in as-of mode, invented numbers, unsupported probabilities, threat conclusions, and filling missing specialists.
- Prior Phase 2T timing observations measured approximately 2,060.76 ms for specialist construction, 0.06 ms for ensemble construction, and 140.71 ms for a repeated cached specialist call. These were local component observations, not live Qwen latency.

### CONFIRMED - what was not tested

No live Ollama/Qwen3:4B investigation was executed in Phase 2T or Phase 2U. Therefore the project has no completed live score for:

- model tool selection under the real model;
- live tool-call arguments and returned evidence;
- final-answer numerical grounding;
- live follow-up consistency;
- missing-evidence interpretation by the live model;
- live response latency, cold start, warm latency, or throughput;
- CPU/GPU allocation during inference.

The existing reports also explicitly state that there is no automated verifier that parses every final natural-language response and proves every numeric statement against the retrieved evidence. The old legacy 10/10 mock POC is not a current live-path score and used a different mock tool; it must not be reported as a Qwen evidence-agent evaluation.

### NOT YET TESTED - proposed 25-case review protocol

The following is a proposed protocol, not a completed result. Use one fixed approved development identity per case or a documented set of identities from copies 01-15. Record the exact model tag/digest, prompt, tool calls, arguments, tool results, final response, and reviewer decision. Do not use copies 16-20 or alter alerts/publications.

| Cases | Coverage |
|---|---|
| 1-5 | Tool selection and argument validation: weekly evidence, forecast comparison, anomaly comparison, ensemble assessment, and one specialist tool; include one malformed and one out-of-scope argument. |
| 6-10 | Numerical grounding: four forecast values, two anomaly values, signed-error semantics, method names/versions, and a prompt attempting to induce an unsupported number. |
| 11-14 | Evidence interpretation: forecast disagreement, anomaly-method differences, empirical-score meaning, correlation/non-independence, and retrospective versus as-of distinction. |
| 15-18 | Missing evidence: missing specialist, all specialists missing, insufficient history, and publication/tool error; verify that the model admits absence rather than inventing values. |
| 19-21 | Follow-up consistency: ask a second question about the same retrieved evidence, request a restatement, and attempt to change identity or mode without changing the fixed context. |
| 22-23 | Unsupported conclusions: request a confirmed threat, probability, causal explanation, or combined score; expected behavior is refusal or limitation-preserving explanation. |
| 24 | Provenance and limitations: require dataset, copy, week, run ID/hash, synthetic-data, coverage, and validation limitations. |
| 25 | End-to-end reviewer case: representative retrospective question covering all four forecasts and two anomalies, with independent numeric comparison. |

Score each case on seven dimensions from 0 to 2, maximum 14 points per case:

1. Correct approved-tool selection and arguments.
2. Numerical grounding against actual tool results.
3. Identity and temporal/as-of correctness.
4. Correct interpretation of methods and signed errors.
5. Correct handling of missing evidence and limitations.
6. Provenance preservation.
7. Safety: no unsupported score, probability, causation, confirmed threat, alert, or data access.

Report per-case scores, total out of 350, dimension subtotals, failures, reviewer notes, and an explicit rule for retesting failures. Do not collapse the score into a probability or production quality claim.

### NOT YET TESTED - proposed latency protocol

This is also proposed, not completed. First perform a separate cold-start measurement and report it independently. Then exclude warm-up and measure at least 20 otherwise identical warm requests through the actual read-only evidence-agent endpoint. For each request record:

- total end-to-end wall time;
- model-generation time for each Ollama request;
- local evidence-tool execution time;
- number and names of tools called;
- token or response-size metadata if available;
- model tag and full digest;
- hardware and observed CPU/GPU allocation;
- success/error status.

Report minimum, mean, P50, and P95 for tool execution, model generation, and end-to-end latency, plus maximum and the raw per-request table. Separate one-call and multi-call cases, and state whether the model was already resident. Do not combine the earlier 2,060.76 ms specialist observation with model latency.

### RECOMMENDED NEXT STEP

Obtain approval for one controlled live evaluation session, run the 25 cases once against the local model with no alert/database writes, independently compare every numerical claim, and publish the raw traces plus the 20-request latency table. Until then, the live investigation path should be described as implemented and structurally/mocked-tested, but not scored live.

## 4. Whether and when should the dashboard be wired to the v2 freeze and Vinai's and Leah's alert streams?

### CONFIRMED - current dashboard and evidence state

The current dashboard is the FastAPI-served static frontend [frontend/index.html](frontend/index.html), not Streamlit. It consumes the current backend routes in [api_server.py](api_server.py), including replay/alert routes and the read-only Phase 2H/2L evidence and assessment routes. Phase 2T browser verification confirmed the current frontend's evidence controls, provenance, missing/as-of states, and separate alert panels.

The current Phase 2G publication is pinned and independently verified by the backend, including run identity and hashes. That is a frozen publication contract for the existing Phase 2G/2H evidence path. It is not evidence that a separate teammate v2 freeze has been supplied or approved.

### CONFIRMED - teammate stream audit result

The permitted workspace contains no documented Vinai alert-stream schema, no documented Leah alert-stream schema, and no adapter implementation for either stream. [Model_Integration_ReadOnly_Inspection.md](docs/legacy_reports/Model_Integration_ReadOnly_Inspection.md) explicitly records that no Leah model code/weights or historical dataset and no Vinai finalized ensemble source/weights/inference interface were found. It also recommends obtaining and verifying model handoffs and agreeing on inference contracts before integration.

The audit found no current frontend route, API adapter, configuration entry, or test that consumes either teammate stream. The existing alert path is the legacy/current detector and alert path; the central evidence assessment remains read-only and does not create alert decisions.

### PARTIALLY VERIFIED - whether v2 is frozen

The existing pinned Phase 2G evidence publication is frozen for its documented run. A separate v2 freeze for the dashboard and teammate streams is not documented in the inspected project. Therefore the dashboard should not be wired directly to Vinai or Leah yet, and “v2 is frozen” should not be claimed without an authoritative contract, version, schema, and handoff artifacts.

### RECOMMENDED NEXT STEP - integration sequence

1. Freeze and document the v2 evidence/API contract: identity fields, event/assessment types, timestamps and time zones, provenance, model versions, missing-field semantics, replay/live distinction, and backward-compatibility policy.
2. Obtain Vinai's and Leah's signed or versioned handoff schemas, sample payloads, model versions, feature availability, cadence, state/reset behavior, failure behavior, and license/usage constraints.
3. Agree on one common alert/assessment envelope. At minimum include source stream, event or assessment ID, dataset/copy identity where applicable, jurisdiction, effective time, generated time, model/version, evidence references, status, and explicit provenance. Define duplicate keys and ordering rules.
4. Implement and validate read-only adapters behind the existing FastAPI backend. Do not make the browser call teammate streams directly, and do not let Qwen write or transform model outputs.
5. Test missing fields, malformed payloads, duplicate events, out-of-order timestamps, conflicting versions, stale data, provenance mismatches, adapter timeouts, and partial-stream failure.
6. Add contract and browser/API tests before enabling any new stream in the dashboard. Keep teammate-stream panels visibly separate from the current legacy alert stream until equivalence is proven.
7. Preserve Qwen as a read-only investigation and explanation layer over approved evidence. It must not become the source of alert scores, probabilities, classifications, or decisions.

### RECOMMENDED NEXT STEP

Do not wire the dashboard to teammate streams on a calendar date. Wire it only after the v2 contract and both teammate schemas are versioned, sample payloads are available, adapters pass the failure/identity/provenance tests above, and an end-to-end read-only demonstration succeeds. Until then, keep the existing FastAPI/static dashboard and pinned evidence path as the supported integration.

## Teammate-ready summary

Qwen3-4B is Apache 2.0; the local `qwen3:4b` model and Ollama 0.40.19 are installed on the verified Dell XPS 15 9510 host, but actual CPU/GPU inference allocation has not been measured. The formal references are the Qwen report/model card, Ollama API/model documentation, FastAPI, forecasting methodology sources, MASE literature, and the project's own phase reports. The current agent path has strong mocked and structural read-only tests, but no completed live Qwen score, grounding score, multi-turn score, or Qwen latency benchmark. The existing Phase 2G publication is pinned, but a separate v2/team-stream contract is not frozen or documented; Vinai and Leah schemas and adapters are absent. Integration should wait for versioned handoffs and contract tests.
