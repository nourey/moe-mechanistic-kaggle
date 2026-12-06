# Offline native image assembly

This produces a minimal, offline Docker context. It does not download, clone, pull,
rebuild native binaries, push, or qualify an H200 runtime.

The root-owned patch and manifest are the source of truth. The manifest must bind the
`db952` revision in `runtime.lock.json`, the patch SHA-256, and original/patched
SHA-256 values for each selected pure-Python `vllm/...` file. The image locates vLLM
without assuming `.git`, verifies original installed bytes, applies only exact unified
diff hunks, then verifies the patched bytes. It fails before the plugin is installed
when any receipt differs.

On an authorized Linux builder, first make the locked base available locally.
Set `IMAGE_TAG` to the approved staging registry and tag. The Dockerfile needs
no network for its build steps:

```bash
python3 deploy/openshift/h200/image/build_context.py \
  --runtime-lock deploy/openshift/h200/runtime.lock.json \
  --native-patch deploy/openshift/h200/image/patches/native-observation.patch \
  --native-manifest deploy/openshift/h200/image/patches/manifest.json \
  --output /approved/h200-image-context
docker build --network=none --platform linux/amd64 -t "$IMAGE_TAG" /approved/h200-image-context
```

Publish with `docker push "$IMAGE_TAG"` only after registry publication is
authorized. Resolve the published Linux/amd64 image digest for the site config.
After an approved SBOM tool has produced a file and the registry reports that
digest, write the receipt:

```bash
python3 deploy/openshift/h200/image/emit_build_receipt.py \
  --runtime-lock deploy/openshift/h200/runtime.lock.json \
  --manifest deploy/openshift/h200/image/patches/manifest.json \
  --patch deploy/openshift/h200/image/patches/native-observation.patch \
  --image-digest sha256:ACTUAL_DERIVED_IMAGE_DIGEST \
  --context-manifest /approved/h200-image-context/BUILD_CONTEXT_MANIFEST.json \
  --sbom /approved/h200-image.spdx.json --output /approved/h200-image-receipt.json
```

The staged context contains the Dockerfile, lock, patch/manifest, patch verifier,
the `h200_research` plugin package and the three shared `next_persistence` modules
used by the temporal experiment. It excludes the repository's unrelated Qwen WIP.
No wheel/source pin is invented: existing CUDA, torch, DeepEP, DeepGEMM, NIXL and UCX
packages in the digest-pinned base still require an operator build/SBOM receipt. The
lock lacks UCX build, derived image digest, and SBOM values, so this procedure cannot
claim those facts or native runtime compatibility.

The receipt binds the exact staged plugin source hashes as well as the native
patch to the reported image/SBOM. It is a builder receipt, not independent proof
that the image was built from those inputs. Retain builder logs and registry
provenance; physically verify installed bytes and runtime imports before serving.
