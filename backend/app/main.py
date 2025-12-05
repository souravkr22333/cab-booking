import socketio
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi import  WebSocket, WebSocketDisconnect , Depends

from app.database import engine, get_db
from sqlmodel import Session
from app.models import User, Driver, Ride, Payment, Review
from app.routes import auth, rides, users

# Create database tables
from sqlmodel import SQLModel
SQLModel.metadata.create_all(bind=engine)

app = FastAPI(
    title="Cab Booking Platform",
    description="A simplified Uber-like cab booking platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # React app origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router( auth.router)
app.include_router(rides.router)
app.include_router(users.router)

# Socket.IO server setup
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins="*",
                           allow_upgrades=True, ping_interval=25, ping_timeout=60,)

@sio.event
async def connect(sid, environ, auth=None):
    print(f"client {sid} attempting to connect")
    """Handle Socket.IO connection with authentication"""
    try:
        # Get userId and role from query parameters
        query_params = environ.get('QUERY_STRING', '')
        print(f"Query string: {query_params}")
        if query_params :
         params = dict(param.split('=') for param in query_params.split('&') if '=' in param)

         user_id = params.get('userId')
         role = params.get('role')
         print(f"Extracted userId: {user_id}, role: {role}")
         await sio.save_session(sid, {'user_id': user_id, 'role': role})

        else:
            return False  # Reject connection

        # For development: skip user verification if user not found
        with Session(engine) as session:
            user = session.get(User, int(user_id))
            if not user:
                print(f"Warning: User {user_id} not found in database, allowing connection for development")
            elif user.role != role:
                print(f"Warning: User {user_id} role mismatch: expected {role}, got {user.role}, allowing for development")

        print(f"User {user_id} ({role}) connected with sid {sid}")
        return True

    except Exception as e:
        print(f"Connection error: {e}")
        return False

@sio.event
async def join(sid, data):
    """Handle join event"""
    user_id = data.get('userId')
    role = data.get('role')

    # Join user-specific room
    await sio.enter_room(sid, f"{role}_{user_id}")
    print(f"User {user_id} joined {role} room")

@sio.event
async def disconnect(sid):
    """Handle disconnect"""
    print(f"Client {sid} disconnected")

# Mount Socket.IO to FastAPI
socket_app = socketio.ASGIApp(sio, app)

@app.get("/")
def read_root():
    return {"message": "Cab Booking Platform API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
