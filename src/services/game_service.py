from fastapi import status, WebSocket
import uuid
from collections import defaultdict

class GameService:
    def __init__(self):
          self.rooms: dict[str, dict] = {}
          self.WIN_COMBOS = [
                [0, 1, 2],  # fila superior
                [3, 4, 5],  # fila del medio
                [6, 7, 8],  # fila inferior
                [0, 3, 6],  # columna izquierda
                [1, 4, 7],  # columna del medio
                [2, 5, 8],  # columna derecha
                [0, 4, 8],  # diagonal \
                [2, 4, 6],  # diagonal /
            ]
            
    #function rest    
    def create_game(self):
        
        game_id = str(uuid.uuid4())
        self.rooms[game_id] = {
            "host": None,
            "guest": None,
            "board": ["", "", "", "", "", "", "", "", ""],
            "turn": "HOST",
            "status": "PLAYING"
        }        
        data = {"game_id": game_id}
        return {"status_code": status.HTTP_201_CREATED, "content": {"status":"success", "message": "Game created successfully!", "data":data }} 
    
    #function rest        
    def game_exists(self,game_id: str):     
        try:
            if game_id not in self.rooms:
                  return {"status_code": status.HTTP_400_BAD_REQUEST, "content": {"status":"error", "message": "Game does not exist." }}                                
            
            return {"status_code": status.HTTP_200_OK, "content": {"status":"success", "message": "Game exists.", "data": {"exists": True, "game_id": game_id} }}
        except ValueError:
            return {"status_code": status.HTTP_404_NOT_FOUND, "content": {"status":"error", "message": "Game not found." }}          

    
    async def connect(self, game_id: str, username: str, ws: WebSocket) -> bool:
        await ws.accept()
        room = self.rooms.get(game_id)
        if room is None:
            print(f"Error: La sala {game_id} no existe.")
            await ws.send_json({"type": "error", "message": "La sala no existe"})
            await ws.close()
            return False # Indica que falló
        print(f"Room: {room}")    
        if room["host"] is None:
            room["host"] = ws
            role = "HOST"
        elif room["guest"] is None:
            room["guest"] = ws
            role = "GUEST"
        else:
            await ws.send_json({"type": "error", "message": "La sala está llena"})
            await ws.close()
            return False
        
        print(f"{username} se ha unido como {role} a la sala {room}")
        await ws.send_json({"type":"CONNECTED", "role": role})
        
        if room["host"] and room["guest"]:                
            await self._notify_room(game_id, {
                "type": "STATE",
                "board": room["board"],
                "turn": room["turn"],                               
                })
        return True # Conexión exitosa

    #function websocket        
    async def disconnect(self, game_id: str, username: str, ws: WebSocket):
        if ws in self.rooms.get(game_id):
            room = self.rooms.get(game_id)

            if room["host"] == ws:
                room["host"] = None
            elif room["guest"] == ws:
                room["guest"] = None

        return {
            "type": "system",
            "message": f"{username} salió de la sala"
        }

    #function websocket    
    async def broadcast_chat(self, game_id: str, username: str, data: dict):
        await self._notify_room(
            game_id,            
            data
            
        )
    
    #function websocket    
    async def _notify_room(self, game_id: str, payload: dict):
        room = self.rooms.get(game_id)
        if room is None:
            return

        for role in ("host", "guest"):
            ws = room.get(role)
            if ws is None:
                continue
            try:
                await ws.send_json(payload)
            except RuntimeError:
                room[role] = None
    def check_winner(self, board):
        for combo in self.WIN_COMBOS:
            a, b, c = combo
            if board[a] != "" and board[a] == board[b] == board[c]:
                return board[a]  # "X" o "O"
        if "" not in board:
            return "DRAW"  # empate
        return None  # nadie ganó aún