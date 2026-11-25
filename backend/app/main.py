from fastapi import FastAPI

app = FastAPI(title="Automotive Spare Parts Inventory API")


@app.get("/health")
def health_check():
    return {"status": "ok"}