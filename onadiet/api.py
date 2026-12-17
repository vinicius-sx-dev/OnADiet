from fastapi import FastAPI

app = FastAPI(title="OnADiet")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
