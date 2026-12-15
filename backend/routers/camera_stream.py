
from pathlib import Path

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse


router = APIRouter(tags=["Camera Streaming"])

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"

admins = set()
cameras = {}
next_camera_number = 1


@router.get("/admin")
async def admin_page():
    return FileResponse(FRONTEND_DIR / "admin.html")


@router.get("/camera")
async def camera_page():
    return FileResponse(FRONTEND_DIR / "camera.html")


async def send_to_admins(message):
    disconnected = []

    for admin in list(admins):
        try:
            await admin.send_json(message)
        except Exception:
            disconnected.append(admin)

    for admin in disconnected:
        admins.discard(admin)


async def send_to_camera(camera_id, message):
    camera = cameras.get(camera_id)

    if camera is None:
        return False

    try:
        await camera.send_json(message)
        return True
    except Exception:
        return False


@router.websocket("/ws/admin")
async def admin_websocket(websocket: WebSocket):
    await websocket.accept()
    admins.add(websocket)

    await websocket.send_json({
        "type": "camera-list",
        "cameras": list(cameras.keys())
    })

    try:
        while True:
            message = await websocket.receive_json()

            if not isinstance(message, dict):
                continue

            msg_type = message.get("type")
            camera_id = message.get("camera_id")

            if not isinstance(camera_id, str):
                continue

            if msg_type not in ("offer", "ice-candidate"):
                continue

            await send_to_camera(camera_id, message)

    except WebSocketDisconnect:
        pass

    finally:
        admins.discard(websocket)


@router.websocket("/ws/camera")
async def camera_websocket(websocket: WebSocket):
    global next_camera_number

    await websocket.accept()

    camera_id = f"CAM-{next_camera_number:03d}"
    next_camera_number += 1

    cameras[camera_id] = websocket

    await websocket.send_json({
        "type": "registered",
        "camera_id": camera_id
    })

    await send_to_admins({
        "type": "camera-connected",
        "camera_id": camera_id
    })

    try:
        while True:
            message = await websocket.receive_json()

            if not isinstance(message, dict):
                continue

            msg_type = message.get("type")

            if msg_type not in ("answer", "ice-candidate"):
                continue

            message["camera_id"] = camera_id
            await send_to_admins(message)

    except WebSocketDisconnect:
        pass

    finally:
        if cameras.get(camera_id) is websocket:
            cameras.pop(camera_id, None)

            await send_to_admins({
                "type": "camera-disconnected",
                "camera_id": camera_id
            })
