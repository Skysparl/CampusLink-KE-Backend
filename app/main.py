from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401  (registers the tables)
from app.config import settings
from app.database import Base, engine
from app.routers import auth, communities, connections, opportunities, posts, users

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CampusLink Ke API",
    description="Backend for CampusLink Ke: Kenyan students connect, share ideas and find collaborators.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(connections.router)
app.include_router(communities.router)
app.include_router(opportunities.router)

@app.get("/", tags=["Health"], summary="API status check")
def root():
    return {"status": "ok", "service": "CampusLink Ke API"}