# Phase 2T Agent Verification

## Mocked verification

The deterministic mocked-agent test passed as part of the 6-test Phase 2T
suite and the 114-test regression suite. It supplied one approved
`get_ensemble_assessment` tool call with the selected dataset, copy,
jurisdiction, and target week, then supplied a mocked final explanation. The
returned tool result retained provenance and `undetermined` category.

The existing tool registry remains read-only and identity-scoped. The agent
cannot request arbitrary filesystem, database, network, or alert tools. As-of
scope validation prevents target-derived specialist tools and forces the
central assessment to use the selected as-of mode.

## Live model status

No live Ollama/Qwen3:4B interaction was executed in Phase 2T. Live tool-call
behavior, live numerical grounding, live follow-up behavior, and live response
latency therefore remain unverified. The passing agent result is deterministic
mock coverage only.

There is no automated verifier that parses every final natural-language model
response and proves every numeric statement is grounded in retrieved evidence.
The boundary tests verify tool scope and structured values; this limitation
remains explicit.
