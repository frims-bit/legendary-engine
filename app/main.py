from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from rq.job import Job

from .config import settings
from .jobs import process_image, process_primes
from .queues import get_queue
from .redis_connection import get_redis_connection
from .schemas import PrimeRequest, TaskResponse

app = FastAPI(title="Workers distribués", version="1.0.0")
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")


def task_payload(job: Job) -> dict:
    status = job.get_status(refresh=True)
    payload = {"task_id": job.id, "status": status}
    if status == "finished":
        payload["result"] = job.result
    elif status == "failed":
        payload["error"] = "La tâche a échoué. Consultez les logs du worker."
    return payload


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(Path(__file__).parent / "templates" / "index.html")


@app.post("/api/images", response_model=TaskResponse, status_code=202)
async def submit_image(file: UploadFile = File(...)):
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(415, "Format accepté : JPEG, PNG ou WebP.")
    content = await file.read(settings.max_upload_size + 1)
    if len(content) > settings.max_upload_size:
        raise HTTPException(413, "L'image dépasse la taille maximale autorisée.")
    suffix = Path(file.filename or "image.png").suffix.lower() or ".png"
    destination = settings.upload_dir / f"upload-{__import__('uuid').uuid4().hex}{suffix}"
    destination.write_bytes(content)
    try:
        job = get_queue().enqueue(process_image, str(destination))
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(503, "Redis est indisponible.") from exc
    return {"task_id": job.id, "status": job.get_status()}


@app.post("/api/primes", response_model=TaskResponse, status_code=202)
def submit_primes(request: PrimeRequest):
    try:
        job = get_queue().enqueue(process_primes, request.numbers)
    except Exception as exc:
        raise HTTPException(503, "Redis est indisponible.") from exc
    return {"task_id": job.id, "status": job.get_status()}


@app.get("/api/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: str):
    try:
        job = Job.fetch(task_id, connection=get_redis_connection())
    except Exception as exc:
        raise HTTPException(404, "Tâche introuvable.") from exc
    return task_payload(job)


@app.get("/api/tasks")
def list_tasks():
    try:
        jobs = get_queue().get_jobs(offset=0, length=settings.task_history_limit)
        return {"tasks": [task_payload(job) for job in jobs]}
    except Exception as exc:
        raise HTTPException(503, "Redis est indisponible.") from exc


@app.get("/api/stats")
def stats():
    try:
        jobs = get_queue().get_jobs(offset=0, length=settings.task_history_limit)
        statuses = [job.get_status(refresh=True) for job in jobs]
        return {"total": len(statuses), "pending": statuses.count("queued"), "started": statuses.count("started"), "finished": statuses.count("finished"), "failed": statuses.count("failed")}
    except Exception as exc:
        raise HTTPException(503, "Redis est indisponible.") from exc


@app.get("/api/images/{filename}")
def get_image(filename: str):
    safe_name = Path(filename).name
    path = settings.processed_dir / safe_name
    if not path.is_file() or safe_name != filename:
        raise HTTPException(404, "Image introuvable.")
    return FileResponse(path)


@app.get("/api/health")
def health():
    try:
        get_redis_connection().ping()
        return {"status": "ok", "redis": "connected"}
    except Exception:
        return {"status": "degraded", "redis": "unavailable"}
