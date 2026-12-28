from __future__ import annotations

import os
from typing import Any, BinaryIO
import httpx


class AtlasGuardAPIClient:
    """HTTP client for AtlasGuard AI FastAPI backend."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 15.0,
        token: str | None = None,
    ) -> None:
        self.base_url = (base_url or os.getenv("AtlasGuard_API_URL", "http://127.0.0.1:8000")).rstrip("/")
        self.timeout = timeout
        self.token = token

    def _headers(self) -> dict[str, str]:
        headers: dict[str, str] = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout, headers=self._headers()) as client:
                response = client.request(
                    method,
                    url,
                    params=params,
                    json=json,
                    files=files,
                    data=data,
                )
                response.raise_for_status()
                if not response.content:
                    return {"status": "ok"}
                content_type = response.headers.get("content-type", "")
                if "application/json" in content_type:
                    return response.json()
                return response.text
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:300] if exc.response is not None else str(exc)
            raise RuntimeError(f"API error {exc.response.status_code} on {method} {path}: {detail}") from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"Network error contacting backend ({url}): {exc}") from exc

    # --- Cameras ---
    def list_cameras(self) -> list[dict[str, Any]]:
        data = self._request("GET", "/cameras")
        return data if isinstance(data, list) else data.get("items", [])

    def get_camera(self, camera_id: str | int) -> dict[str, Any]:
        return self._request("GET", f"/cameras/{camera_id}")

    def create_camera(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/cameras", json=payload)

    def stream_url(self, camera_id: str | int) -> str:
        return f"{self.base_url}/camera-stream/{camera_id}"

    # --- Watchlist / Missing Persons ---
    def list_watchlist(self) -> list[dict[str, Any]]:
        data = self._request("GET", "/watchlist")
        return data if isinstance(data, list) else data.get("items", [])

    def add_watchlist_person(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/watchlist", json=payload)

    def search_missing_person(
        self,
        image_file: BinaryIO,
        filename: str = "query.jpg",
        content_type: str = "image/jpeg",
        extra_fields: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        files = {"file": (filename, image_file, content_type)}
        return self._request("POST", "/watchlist/search", files=files, data=extra_fields)

    # --- Events & Alerts ---
    def list_events(self, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        data = self._request("GET", "/events", params=params)
        return data if isinstance(data, list) else data.get("items", [])

    def list_notifications(self, unread_only: bool = False) -> list[dict[str, Any]]:
        params = {"unread_only": True} if unread_only else None
        data = self._request("GET", "/notifications", params=params)
        return data if isinstance(data, list) else data.get("items", [])

    # --- Vehicles & Traffic Violations ---
    def list_vehicles(self, plate: str | None = None) -> list[dict[str, Any]]:
        params = {"plate": plate} if plate else None
        data = self._request("GET", "/vehicles", params=params)
        return data if isinstance(data, list) else data.get("items", [])

    def create_report(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/reports", json=payload)

    def list_reports(self, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        data = self._request("GET", "/reports", params=params)
        return data if isinstance(data, list) else data.get("items", [])