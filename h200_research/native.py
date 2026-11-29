"""Loaded only inside the pinned vLLM image, never by CPU/static CLI paths."""
from vllm.v1.core.sched.async_scheduler import AsyncScheduler
from vllm.v1.worker.gpu_worker import Worker

from .native_mixins import SchedulerObservationMixin, WorkerObservationMixin


class ObserverAsyncScheduler(SchedulerObservationMixin, AsyncScheduler):
    pass


class ObserverWorker(WorkerObservationMixin, Worker):
    pass
