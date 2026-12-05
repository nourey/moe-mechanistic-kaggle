# Candidate upstream image; derived digest/SBOM/import checks remain required.
# This Dockerfile accepts only the sealed context emitted by build_context.py.
# It deliberately has no networked install, source clone, or native recompilation step.
FROM vllm/vllm-openai@sha256:a4a4c0437bf7240089da5f08aa370c4aee17ae5290f7a3b468825ee26c4c3a6b
USER 0
COPY image/apply_native_patch.py /opt/moe-research/apply_native_patch.py
COPY runtime.lock.json /opt/moe-research/runtime.lock.json
COPY patches/native-observation.patch /opt/moe-research/native-observation.patch
COPY patches/manifest.json /opt/moe-research/native-observation.manifest.json
RUN python /opt/moe-research/apply_native_patch.py \
    --runtime-lock /opt/moe-research/runtime.lock.json \
    --manifest /opt/moe-research/native-observation.manifest.json \
    --patch /opt/moe-research/native-observation.patch

COPY deploy/openshift/h200/image/pyproject.toml /opt/moe-research/pyproject.toml
COPY h200_research /opt/moe-research/h200_research
COPY next_persistence /opt/moe-research/next_persistence
RUN python -m pip install --no-index --disable-pip-version-check --no-deps --no-build-isolation /opt/moe-research \
    && chmod -R a+rX /opt/moe-research
# Namespace SCC may assign a different UID. No fixed UID is set in Pod manifests.
USER 1001
ENV HOME=/scratch/home HF_HOME=/scratch/hf
ENTRYPOINT ["vllm"]
