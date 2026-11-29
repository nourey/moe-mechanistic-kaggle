# Candidate upstream image; derived digest/SBOM/import checks remain required.
FROM vllm/vllm-openai@sha256:a4a4c0437bf7240089da5f08aa370c4aee17ae5290f7a3b468825ee26c4c3a6b
USER 0
COPY deploy/openshift/h200/image/pyproject.toml /opt/moe-research/pyproject.toml
COPY h200_research /opt/moe-research/h200_research
RUN python -m pip install --no-deps --no-build-isolation /opt/moe-research \
    && chmod -R a+rX /opt/moe-research
# Namespace SCC may assign a different UID. No fixed UID is set in Pod manifests.
USER 1001
ENV HOME=/scratch/home HF_HOME=/scratch/hf
ENTRYPOINT ["vllm"]
