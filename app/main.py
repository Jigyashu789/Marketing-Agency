from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.models import QueryRequest, AgentResponse, SettingsRequest
from app.agent import run_agent, update_api_key
import os

app = FastAPI(title="Marketing Research Agent", version="1.0")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return FileResponse('app/static/index.html')

@app.post("/settings")
def update_settings(settings: SettingsRequest):
    try:
        os.environ["HF_API_KEY"] = settings.hf_api_key
        update_api_key(settings.hf_api_key)
        return {"message": "Settings updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/run-agent", response_model=AgentResponse)
def run_agent_endpoint(request: QueryRequest):
    try:
        result = run_agent(request.query)
        return AgentResponse(
            answer=result["answer"],
            related_concepts=result["expanded_terms"],
            source_docs=result["documents"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
