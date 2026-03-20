import time
from fastapi import FastAPI, Form
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from starlette.responses import Response

app = FastAPI(title="FastIA API", version="1.0.0")
START_TIME = time.time()

REQUEST_COUNT = Counter(
    "fastia_http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint"],
)
REQUEST_LATENCY = Histogram(
    "fastia_http_request_duration_seconds",
    "Request duration in seconds",
    ["endpoint"],
)
LAST_SELECTED_COLOR = Gauge(
    "fastia_last_selected_color",
    "Last selected color encoded as a number",
)
APP_UPTIME_SECONDS = Gauge(
    "fastia_app_uptime_seconds",
    "API uptime in seconds",
)

COLOR_MAP = {
    "Red": 1,
    "Blue": 2,
    "Green": 3,
    "Yellow": 4,
}

@app.middleware("http")
async def collect_metrics(request, call_next):
    endpoint = request.url.path
    method = request.method
    REQUEST_COUNT.labels(method=method, endpoint=endpoint).inc()
    start = time.perf_counter()
    response = await call_next(request)
    REQUEST_LATENCY.labels(endpoint=endpoint).observe(time.perf_counter() - start)
    APP_UPTIME_SECONDS.set(time.time() - START_TIME)
    return response

@app.get("/")
def root():
    return {"message": "Hello from FastIA API"}

@app.get("/health")
def health():
    return {"status": "ok", "service": "api"}

@app.post("/data")
def receive_data(data: str = Form(...)):
    LAST_SELECTED_COLOR.set(COLOR_MAP.get(data, 0))
    return {"message": f"Data '{data}' received successfully"}

@app.get("/metrics")
def metrics():
    APP_UPTIME_SECONDS.set(time.time() - START_TIME)
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
