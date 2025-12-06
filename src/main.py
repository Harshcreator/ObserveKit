import os
import uvicorn
from fastapi import FastAPI

from examples.sample_app import app as sample_app
from instrumentation.framework_instrumentation import instrument_fastapi_app


def create_app() -> FastAPI:
	instrument_fastapi_app(sample_app, service_name="observekit-sample-app")
	return sample_app


def run_sample_service() -> None:
	host = os.getenv("APP_HOST", "0.0.0.0")
	port = int(os.getenv("APP_PORT", "8000"))
	uvicorn.run("src.main:create_app", host=host, port=port, factory=True, reload=False)


if __name__ == "__main__":
	run_sample_service()
