from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import router

app = FastAPI(
    title="PhoenixAI — Legacy DNA Extractor & Shadow Migration",
    version="1.0.0",
    description="Agentic platform that modernises legacy payroll systems with zero-risk shadow validation.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/")
def root():
    return {
        "app": "PhoenixAI",
        "tagline": "From legacy DNA to cloud-native confidence.",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
