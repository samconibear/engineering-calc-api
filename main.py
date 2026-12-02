import fastapi

from routes import get_run, list_calculations, list_runs, rename_run, start_run

app = fastapi.FastAPI()

@app.get("/health")
def healthcheck():
    return {"status": "ok"}

app.include_router(list_calculations.router)
app.include_router(list_runs.router)
app.include_router(start_run.router)
app.include_router(get_run.router)
app.include_router(rename_run.router)
