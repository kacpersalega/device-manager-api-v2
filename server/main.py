from fastapi import FastAPI

app = FastAPI();

# is server alive?
@app.get("/health")
def health():
    return {"status": "ok"}

