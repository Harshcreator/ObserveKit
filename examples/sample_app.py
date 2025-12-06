from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
import random
import time


app = FastAPI(title="ObserveKit Sample Service")

REQUEST_COUNTER = Counter(
	"observekit_requests_total",
	"Total HTTP requests",
	["endpoint", "method", "status_code"],
)

REQUEST_LATENCY = Histogram(
	"observekit_request_latency_seconds",
	"Request latency in seconds",
	["endpoint", "method"],
)


def track_request(endpoint: str, method: str, status_code: int, latency: float) -> None:
	REQUEST_COUNTER.labels(endpoint=endpoint, method=method, status_code=str(status_code)).inc()
	REQUEST_LATENCY.labels(endpoint=endpoint, method=method).observe(latency)


@app.get("/health")
def health() -> dict:
	start = time.time()
	status_code = 200
	try:
		return {"status": "ok"}
	finally:
		latency = time.time() - start
		track_request("/health", "GET", status_code, latency)


@app.get("/items/{item_id}")
def get_item(item_id: int) -> dict:
	start = time.time()
	status_code = 200
	try:
		if item_id < 0:
			status_code = 404
			raise HTTPException(status_code=status_code, detail="Item not found")
		return {"item_id": item_id, "value": f"Item-{item_id}"}
	finally:
		latency = time.time() - start
		track_request("/items/{item_id}", "GET", status_code, latency)


@app.get("/compute")
def compute() -> dict:
	start = time.time()
	status_code = 200
	try:
		total = 0
		for i in range(100_000):
			total += i * i
		return {"result": total}
	finally:
		latency = time.time() - start
		track_request("/compute", "GET", status_code, latency)


@app.get("/unstable")
def unstable() -> dict:
	start = time.time()
	status_code = 200
	try:
		if random.random() < 0.3:
			status_code = 500
			raise HTTPException(status_code=status_code, detail="Random failure")
		return {"status": "sometimes fails"}
	finally:
		latency = time.time() - start
		track_request("/unstable", "GET", status_code, latency)


@app.get("/metrics")
def metrics() -> Response:
	return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
