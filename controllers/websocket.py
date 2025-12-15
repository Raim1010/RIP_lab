from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from logic.chat_manager import manager

router = APIRouter(
    tags=["Websocket Chat"]
)


@router.websocket("/chat/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    print(f"Client #{client_id} connected.")

    try:
        await manager.broadcast(f"Пользователь #{client_id} присоединился к чату.", websocket)

        while True:
            data = await websocket.receive_text()

            await websocket.send_text(f"Вы: {data}")

            await manager.broadcast(f"#{client_id}: {data}", websocket)

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"Пользователь #{client_id} покинул чат.", websocket)
        print(f"Client #{client_id} disconnected.")