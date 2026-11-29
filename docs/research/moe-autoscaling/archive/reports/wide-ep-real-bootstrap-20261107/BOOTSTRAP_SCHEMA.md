# Real E0 bootstrap record v1

Supply one strict JSON object with `--research-bootstrap-file`, together with the existing loopback port and private token flags. The operator prepares it from the declared Kubernetes InferencePool and the three exact Kubernetes Pod objects after the serving groups exist. The record is pinned by its byte-level SHA-256. The CPU example is a controlled fixture with documentation-only IP addresses and fixture UUIDs.

| Field | Required contents |
| --- | --- |
| apiVersion | `wide-ep.llm-d.ai/v1` |
| runId | Operator-assigned research run identity. The runner also generates a fresh authority incarnation on startup and exposes it in the authorized status. |
| source | `kubernetes-pod-api` |
| observedAt | Nonzero RFC 3339 operator observation time. Provenance only. The current datastore generation supplies qualification. |
| pool | namespace, name, selector, groupLabel and exactly two distinct ordered targetPorts |
| pods | Exactly one P, one D1 and one D2 entry |
| each Pod | group, namespace, name, canonical nonzero Kubernetes UID, Pod IP, host/node IP, the full Pod labels map, and exactly two ranks |
| each rank | explicit endpoint name `<pod>-rank-<index>`, index 0 or 1, and the corresponding target port |

The namespace must agree with the InferencePool. The group label must identify p, d1 or d2, and the existing role label must distinguish prefill and decode. The pool selector must match the Pod labels. Pod names, UIDs and Pod IPs must be distinct across groups. Both rank addresses combine their declared Pod IP and separate rank ports. The InferencePool selector is compared in its canonical selector form and the target ports in order. The CLI pool and ordered target ports must match the record.

Full labels and the node IP are explicit because the accepted authority compares complete EndpointMetadata, including both of those fields. The expected metrics host is derived from the declared Pod IP and rank port. A post-qualification metadata change invalidates the run even if the experiment would otherwise tolerate it. The record asserts Kubernetes provenance. The live-mode gate checks it against the runner's Kubernetes-discovery datastore and does not generate missing UIDs. The authority's existing metadata-only scope remains intact.

The parser rejects unknown or duplicate JSON fields, oversized records, synthetic provenance scopes, malformed or duplicate UIDs, missing or duplicate groups/ranks, and incompatible endpoint identities. This is an operator identity record, so it carries no authentication token or inference-readiness claim. Use the existing secure token-file mechanism separately.
