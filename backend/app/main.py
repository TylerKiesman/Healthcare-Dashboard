import os
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from . import crud, schemas, auth
from typing import Optional
import datetime
import logging
import time
import base64

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI()

# Middleware to log requests with latency
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    logger.info(
        f"{request.method} {request.url.path} - Status: {response.status_code} - Latency: {process_time:.2f}ms"
    )
    return response

# Middleware for HTTP Basic authentication
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=401,
            detail="Authorization header required",
            headers={"WWW-Authenticate": "Basic"},
        )
    
    try:
        scheme, credentials = auth_header.split()
        if scheme.lower() != "basic":
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication scheme",
                headers={"WWW-Authenticate": "Basic"},
            )
        
        decoded = base64.b64decode(credentials).decode("utf-8")
        username, password = decoded.split(":", 1)
        
        user = await auth.get_user_by_username(username)
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Basic"},
            )
        
        if not await auth.verify_password(password, user["password_hash"]):
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Basic"},
            )
        
        # Add authenticated user to request state
        request.state.user = user
    except HTTPException:
        raise
    except Exception as e:
        logger.warning(f"Auth middleware error: {e}")
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    
    return await call_next(request)

# Configure CORS
_cors_origins_env = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
if _cors_origins_env.strip() == "*":
    _allow_origins = ["*"]
else:
    _allow_origins = [o.strip() for o in _cors_origins_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/physicians", response_model=list[schemas.Physician])
async def get_physicians(
    state: Optional[str] = None,
    specialty: Optional[str] = None,
):
    return await crud.get_physicians(state=state, specialty=specialty)


@app.get("/messages", response_model=list[schemas.Message])
async def get_messages(
    physician_id: Optional[int] = None,
    start_date: Optional[datetime.datetime] = None,
    end_date: Optional[datetime.datetime] = None,
):
    return await crud.get_messages(physician_id=physician_id, start_date=start_date, end_date=end_date)


@app.post("/classify/{message_id}")
async def classify_message(
    message_id: int,
):
    success, triggered_rules = await crud.classify_message(message_id)
    if not success:
        raise HTTPException(status_code=404, detail="Message not found")
    return {
        "status": "Policies Applied",
        "message_id": message_id,
        "triggered_rules": triggered_rules
    }

