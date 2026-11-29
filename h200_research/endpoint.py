"""Opt-in private observation endpoint. Not an eligibility/control interface."""
import hmac
import os


class ObservationEndpoint:
    name = "h200-observation"
    required_tasks = ("generate",)

    async def init_state(self, engine_client, state, args):
        self.engine_client = engine_client
        self.credential = os.environ.get("MOE_RESEARCH_CONTROL_TOKEN")
        if not self.credential:
            raise ValueError("observation endpoint requires a per-run private credential")

    def attach_router(self, app):
        from fastapi import HTTPException, Request

        async def flush(request: Request):
            supplied = request.headers.get("authorization", "")
            expected = "Bearer " + (getattr(self, "credential", None) or "")
            if not getattr(self, "credential", None) or not hmac.compare_digest(supplied, expected):
                raise HTTPException(status_code=403, detail="forbidden")
            body = await request.body()
            if body not in (b"", b"{}"):
                raise HTTPException(status_code=400, detail="fixed read-only operation; no RPC arguments accepted")
            engine = getattr(self, "engine_client", None)
            if engine is None:
                raise HTTPException(status_code=503, detail="engine unavailable")
            try:
                workers = await engine.collective_rpc("research_flush", timeout=30)
            except Exception:
                raise HTTPException(status_code=503, detail="observation RPC unavailable") from None
            return {"status": "OBSERVATION_SNAPSHOT_ONLY", "workers": workers}

        app.add_api_route("/research/observations/flush", flush, methods=["POST"])
