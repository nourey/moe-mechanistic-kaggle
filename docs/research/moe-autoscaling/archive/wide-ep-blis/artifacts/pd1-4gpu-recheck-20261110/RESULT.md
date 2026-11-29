# Four-GPU P+D1 execution-readiness recheck

**2026-11-10** · macOS ARM64 · Offline evidence. Physical smoke remains pending.

This supplement preserves the earlier candidate and E-M1-016 evidence packages. It checks the existing four-GPU driver and overlay after tightening model provenance.

- The operator checksum file must match the M0-002 pinned Qwen config and weight-index hashes. The overlay makes the checksum ConfigMap immutable. The driver compares the mounted checksum manifest to the reviewed release and saves the effective BF16 DP2 startup configuration from each Pod.
- Python 3.14 ran 12 passing unit tests. The new negative cases reject relabelled model metadata, a changed mounted manifest, wrong startup dtype/DP and absent startup evidence. The release fixture uses synthetic pins and cannot supply physical results.
- Kustomize emitted eight resources with two gated deployments and four GPU requests. The local F InferencePool v1 CRD JSON Schema check passed. No ungated deployment or release receipt was emitted. Target cluster admission and CNI are untested.
- The actual Python 3.14 RenderPlans run completed 38 templates and zero errors. Its audit hook refused DNS, socket connections and subprocesses other than Git revision inspection and Kustomize. The effective benchmark config uses the external-deployment path.
- Python compilation, operator Bash parsing and actionlint on the unchanged two-GPU caller passed. The earlier router test remains blocked before compilation by local Go 1.26.5 versus required 1.27.2. The original router log is retained.
- No GPU, cluster or CI execution occurred. The image and platform digest, live UCX version, hardware placement, GPU collective and rank-pair receipts, G0 and execution approvals remain open.

Reproduce using the existing Python 3.14 renderer environment and the commands in the original candidate's COMMANDS.md, substituting the current source. Verify this package and inputs with SHA-256.

[Original validation commands](../pd1-4gpu-candidate-20261110/COMMANDS.md) · [M0-002 model source receipt](../m0-002-20261030/memory-worksheet.json)
