import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from config import PORT
from schemas import RoastRequest, RoastResponse, ToggleCloudRequest, LLMStatusResponse
from services.llm_router import get_roast_response_routed
from llm_config import is_cloud_enabled, set_cloud_enabled, get_active_provider

app = FastAPI(
    title="Roast Master API",
    description="A funny AI that replies to every query in a roast style",
    version="1.0.0"
)

# Enable CORS so any frontend (web/mobile app) can call this API
# In production, replace "*" with your actual frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """Simple welcome route, confirms the API is running"""
    return {"message": "Roast Master API is running! Visit /docs to test it."}


@app.get("/health")
def health_check():
    """Health check endpoint, used by hosting platforms"""
    return {"status": "ok"}


@app.post("/roast", response_model=RoastResponse)
def roast(request: RoastRequest):
    """
    Main endpoint — takes the user's message, routes it to Claude (cloud)
    or Ollama (local) based on the current setting, and returns the response.
    """
    try:
        reply, provider = get_roast_response_routed(request.message)
        return RoastResponse(reply=reply, provider=provider)
    except RuntimeError as e:
        # A controlled error raised by our own service layer
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        # Any unexpected error, return a generic 500
        raise HTTPException(status_code=500, detail=f"Something went wrong: {str(e)}")


@app.get("/llm-status", response_model=LLMStatusResponse)
def llm_status():
    """
    Shows which LLM provider is currently active —
    cloud (Claude) ON, or OFF (meaning Ollama is being used)
    """
    return LLMStatusResponse(
        cloud_enabled=is_cloud_enabled(),
        active_provider=get_active_provider()
    )


@app.post("/llm-toggle", response_model=LLMStatusResponse)
def llm_toggle(request: ToggleCloudRequest):
    """
    Turns the cloud LLM (Claude) ON/OFF.
    enabled=true  -> Cloud (Claude) will be used
    enabled=false -> Local (Ollama) will be used
    """
    set_cloud_enabled(request.enabled)
    return LLMStatusResponse(
        cloud_enabled=is_cloud_enabled(),
        active_provider=get_active_provider()
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)