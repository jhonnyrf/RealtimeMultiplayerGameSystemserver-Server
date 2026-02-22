## 🎮 Realtime Multiplayer Game System (WebSocket-Based)- server

Real-time multiplayer Tic-Tac-Toe server built with FastAPI and WebSockets.

---

## 🚀 Overview

This project is a backend-authoritative multiplayer game server built using **FastAPI** and native WebSockets.

It manages real-time communication between players, handles room-based session management, and maintains authoritative game state on the server side.

The system combines REST APIs and WebSocket connections to provide:

- Room creation and validation
- Real-time bidirectional communication
- Server-side game state synchronization
- Turn-based validation logic
- Winner detection
- Room lifecycle management

---

## 🏗 Architecture

The project follows a layered structure separating transport and business logic.

```
tic-tac-toe-server/
│
├── main.py
└── src/
    ├── controllers/
    │   └── game_controller.py
    └── services/
        └── game_service.py
```

### 🔹 Controllers Layer

Handles:

- REST endpoints
- WebSocket endpoints
- Request/response lifecycle

### 🔹 Services Layer

Handles:

- Game state management
- Room logic
- Player connection management
- Winner detection algorithm
- Broadcast logic

This separation improves scalability, readability, and testability.

---

## ⚙️ Tech Stack

- Python 3.10+
- FastAPI
- WebSockets (native FastAPI support)
- Uvicorn (ASGI server)
- CORS Middleware

---

## 🔌 Features

### ✅ REST Endpoints

- `POST /api/game`
  Creates a new game room.

- `GET /api/game/{game_id}/exist`
  Validates if a room exists.

- `GET /test`
  Health check endpoint.

---

### 🔄 WebSocket Endpoints

- `/ws/wait/{game_id}`
  Handles waiting room connections.

- `/ws/game/{game_id}/{username}`
  Main game communication channel.

---

## 🧠 Game Logic

The server is **authoritative**, meaning:

- The board state lives only on the backend.
- Moves are validated server-side.
- Turn switching is enforced on the server.
- Winner detection is computed on the backend.
- Clients cannot manipulate state directly.

### Game Flow

1. Player creates a room via REST.
2. Players connect via WebSocket.
3. Server assigns roles (HOST / GUEST).
4. Game starts once both players connect.
5. Moves are validated and broadcast.
6. Server detects win/draw conditions.
7. Players can restart the game.

---

## 🛠 Installation

```bash
git clone https://github.com/your-username/tic-tac-toe-server.git
cd tic-tac-toe-server
```

Create virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

Install dependencies:

```bash
pip install fastapi uvicorn
```

Run the server:

```bash
uvicorn main:app --reload
```

Server runs at:

```
http://localhost:8000
```

---

## 🌐 CORS Configuration

Currently configured for:

```
http://localhost:5173
```

Modify `main.py` if deploying to production.

---

## 🔍 Design Decisions

- In-memory room storage (dictionary-based)
- Role-based socket assignment (HOST/GUEST)
- Server-authoritative state
- Broadcast-based synchronization
- Layered architecture (controller/service separation)

---

## 🚧 Future Improvements

- Persistent storage (Redis or PostgreSQL)
- Authentication
- Reconnection recovery
- Horizontal scaling support
- Docker containerization
- Matchmaking system

---

## 📌 Status

Production-ready for local multiplayer demonstration.
Designed for portfolio and architectural demonstration purposes.

---
