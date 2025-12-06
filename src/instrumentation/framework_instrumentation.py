from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from .otel_config import configure_tracing


def instrument_fastapi_app(app: FastAPI, service_name: str) -> None:
    """Configure OpenTelemetry and instrument the FastAPI app."""

    configure_tracing(service_name)
    FastAPIInstrumentor.instrument_app(app)
