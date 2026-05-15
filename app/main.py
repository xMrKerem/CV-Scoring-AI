import multiprocessing as mp
import os
import sys
import threading
from queue import Empty

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

app = FastAPI(title="InternGuard AI Service")

ANALYZE_TIMEOUT_SECONDS = int(os.getenv("ANALYZE_TIMEOUT_SECONDS", "25"))
MAX_FILE_SIZE_BYTES = int(os.getenv("MAX_FILE_SIZE_BYTES", str(5 * 1024 * 1024)))

_worker_lock = threading.Lock()
_worker_process = None
_worker_request_queue = None
_worker_response_queue = None
_worker_task_counter = 0


def _analysis_worker(request_queue, response_queue):
    from app.services.cv_service import analyze_pdf as worker_analyze_cv_pdf
    from app.services.report_service import analyze_pdf as worker_analyze_report_pdf
    from app.utils.pdf_parser import warmup_pdf_parser

    warmup_pdf_parser()

    analyzers = {
        "cv": worker_analyze_cv_pdf,
        "report": worker_analyze_report_pdf,
    }

    while True:
        task = request_queue.get()
        if task is None:
            break

        task_id = task["task_id"]
        analyzer_type = task["analyzer_type"]
        file_bytes = task["file_bytes"]
        filename = task["filename"]
        analyzer = analyzers[analyzer_type]

        try:
            response_queue.put({"task_id": task_id, "ok": True, "data": analyzer(file_bytes, filename)})
        except ValueError as exc:
            response_queue.put({"task_id": task_id, "ok": False, "status_code": 400, "message": str(exc)})
        except Exception as exc:
            response_queue.put(
                {
                    "task_id": task_id,
                    "ok": False,
                    "status_code": 500,
                    "message": f"Analiz sırasında hata oluştu: {str(exc)}",
                }
            )


def _ensure_worker():
    global _worker_process, _worker_request_queue, _worker_response_queue

    if _worker_process is not None and _worker_process.is_alive():
        return

    ctx = mp.get_context("spawn")
    _worker_request_queue = ctx.Queue()
    _worker_response_queue = ctx.Queue()
    _worker_process = ctx.Process(
        target=_analysis_worker,
        args=(_worker_request_queue, _worker_response_queue),
        daemon=True,
    )
    _worker_process.start()


def _restart_worker():
    global _worker_process, _worker_request_queue, _worker_response_queue

    if _worker_process is not None and _worker_process.is_alive():
        _worker_process.terminate()
        _worker_process.join(timeout=2)

    _worker_process = None
    _worker_request_queue = None
    _worker_response_queue = None


def _execute_with_timeout(file_bytes: bytes, filename: str, analyzer_type: str):
    global _worker_task_counter

    with _worker_lock:
        _ensure_worker()
        _worker_task_counter += 1
        task_id = _worker_task_counter

        _worker_request_queue.put(
            {
                "task_id": task_id,
                "analyzer_type": analyzer_type,
                "file_bytes": file_bytes,
                "filename": filename,
            }
        )

        try:
            while True:
                worker_result = _worker_response_queue.get(timeout=ANALYZE_TIMEOUT_SECONDS)
                if worker_result.get("task_id") == task_id:
                    break
        except Empty:
            _restart_worker()
            return JSONResponse(
                status_code=504,
                content={
                    "status": "error",
                    "message": (
                        f"PDF analizi {ANALYZE_TIMEOUT_SECONDS} saniye içinde tamamlanamadı. "
                        "İşlem iptal edildi ve analiz worker'ı yeniden başlatıldı."
                    ),
                },
            )

    if worker_result["ok"]:
        return worker_result["data"]

    return JSONResponse(
        status_code=worker_result["status_code"],
        content={"status": "error", "message": worker_result["message"]},
    )


def _validate_pdf_upload(file: UploadFile, content: bytes):
    if file.content_type != "application/pdf":
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Sadece PDF dosyaları kabul edilir."},
        )

    if not content:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Boş dosya gönderildi."},
        )

    if len(content) > MAX_FILE_SIZE_BYTES:
        return JSONResponse(
            status_code=413,
            content={
                "status": "error",
                "message": (
                    f"Dosya boyutu sınırı aşıldı. En fazla "
                    f"{MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB kabul edilir."
                ),
            },
        )

    return None


@app.on_event("startup")
def startup_event():
    _ensure_worker()


@app.get("/health")
def health():
    return {"status": "ok", "service": "internguard-ai"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    return await analyze_cv(file)


@app.post("/analyze/cv")
async def analyze_cv(file: UploadFile = File(...)):
    try:
        content = await file.read()
        validation_error = _validate_pdf_upload(file, content)
        if validation_error:
            return validation_error
        return _execute_with_timeout(content, file.filename, "cv")
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": f"CV analizi sırasında hata oluştu: {str(exc)}",
            },
        )


@app.post("/analyze/report")
async def analyze_report(file: UploadFile = File(...)):
    try:
        content = await file.read()
        validation_error = _validate_pdf_upload(file, content)
        if validation_error:
            return validation_error
        return _execute_with_timeout(content, file.filename, "report")
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": f"Rapor analizi sırasında hata oluştu: {str(exc)}",
            },
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
