from fastapi import FastAPI
from backend.app.api.catalog_routes import router as catalog_router
from backend.app.api.order_routers import router as order_rourters
from backend.app.api.agent_routes import router as agent_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
  title = "shopflow API",
  version = "1.0.0"
 )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(catalog_router)
app.include_router(order_rourters)
app.include_router(agent_router)


@app.get("/health")
def health():
    return {
        "status" : "ok",
        "application" : "shopflow"
    }