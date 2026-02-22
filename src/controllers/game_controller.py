from fastapi import WebSocket,WebSocketDisconnect
from fastapi import APIRouter,WebSocket,HTTPException
from fastapi.responses import JSONResponse

from src.services.ws_service import WsService
from src.services.game_service import GameService
import json
router = APIRouter()
game_service = GameService()

@router.get("/test")
def test_endpoint():
    return {"message": "Test endpoint is working!"}

@router.post("/api/game")
def create_game():
    rerult =  game_service.create_game()   
    return JSONResponse(
        status_code=rerult["status_code"],
        content=rerult["content"]
    )

@router.get("/api/game/{game_id}/exist")
async def game_exists(game_id: str):
    rerult =  game_service.game_exists(game_id)
    return JSONResponse(
        status_code=rerult["status_code"],
        content=rerult["content"]
    )

@router.websocket("/ws/wait/{game_id}")
async def wait_room(websocket: WebSocket, game_id: str):
    if  game_id not in game_service.rooms:
        await websocket.accept()
        await websocket.send_json({
            "type": "ERROR",
            "message": "El código de la sala no existe"
        })
        await websocket.close()
        return

    await websocket.accept()
    room = game_service.rooms.get(game_id)

    # Determinar si es host o guest
    if room["host"] is None:
        room["host"] = websocket
        role = "HOST"
    elif room["guest"] is None:
        room["guest"] = websocket
        role = "GUEST"
    else:
        await websocket.send_json({
            "type": "ERROR",
            "message": "La sala está llena"
        })
        await websocket.close()
        return

    await websocket.send_json({
        "type": "CONNECTED",
        "role": role
    })

    # Si ambos están conectados → arrancar juego
    if room["host"] and room["guest"]:
        await room["host"].send_json({"type": "START_GAME"})
        await room["guest"].send_json({"type": "START_GAME"})

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        if room["host"] == websocket:
            room["host"] = None
            print(f"Host desconectado de la sala {room}")
        if room["guest"] == websocket:
            room["guest"] = None
            print(f"Guest desconectado de la sala {room}")
        print(f"Usuario desconectado de la sala {room}")


@router.websocket("/ws/game/{game_id}/{username}")
async def websocket_endpoint(
    websocket: WebSocket,
    game_id: str,
    username: str
):
    success = await game_service.connect(game_id, username, websocket)
    
    if not success:
        return 

    try:
        room = game_service.rooms.get(game_id)
        if room is None:
            print(f"Error: La sala {game_id} no existe.")
            await websocket.send_json({"type": "error", "message": "La sala no existe"})
            await websocket.close()
            return
        while True:
            msg = await websocket.receive_text()
            payload = json.loads(msg)
            print("Mensaje recibido en game_service:", msg)  
            msg_type = payload.get("type")                                           
            
            if msg_type == "MOVE":
                index = payload.get("index")
                    # Validaciones              
                if not isinstance(index, int) or not 0 <= index <= 8:
                    await websocket.send_json({"type": "ERROR", "message": "Invalid index"})
                    return
                if room["board"][index] != "":
                    await websocket.send_json({"type": "ERROR", "message": "Cell already used"})
                    return
                room["board"][index] = "X" if room["turn"] == "HOST" else "O"
                room["turn"] = "GUEST" if room["turn"] == "HOST" else "HOST"
                winner = game_service.check_winner(room["board"])
                if winner == "X":
                    room["status"] = "HOST_WON"
                elif winner == "O":
                    room["status"] = "GUEST_WON"
                elif winner == "DRAW":
                    room["status"] = "DRAW"
                else:
                    room["status"] = "PLAYING"
                data = {
                    "type": "MOVE",  
                    "board": room["board"],
                    "turn": room["turn"],
                    "status": room["status"]
                }     
                print(data)   
            elif msg_type == "RESTART":
                room["board"] = ["", "", "", "", "", "", "", "", ""]
                room["turn"] = "HOST"
                room["status"] = "PLAYING"

                data = {
                    "type": "RESTART",  
                    "board": room["board"],
                    "turn": room["turn"],
                    "status": room["status"]
                }     
                print(data)                        
            await game_service.broadcast_chat(
                game_id,
                username,
                data
            )

    except WebSocketDisconnect:
            payload = await game_service.disconnect(game_id, username, websocket)
            await game_service._notify_room(game_id, payload)         

