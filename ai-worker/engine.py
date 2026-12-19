from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import math
import numpy as np


@dataclass
class MatchResult:
    target_id: str
    name: str
    score: float
    kind: str  # "watchlist" | "missing"


@dataclass
class ViolationReport:
    camera_id: str
    plate: str
    violation_type: str
    confidence: float
    snapshot_path: str | None = None


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0.0:
        return 0.0
    return float(np.dot(a, b) / denom)


class CityGuardAIEngine:
    def __init__(self, threshold: float = 0.55) -> None:
        self.threshold = threshold
        self.watchlist_embeddings: list[tuple[str, str, str, np.ndarray]] = []
        self._face_app = None
        self._yolo = None

    def load_models(self, enable_face: bool = True, enable_yolo: bool = True) -> None:
        if enable_face:
            try:
                from insightface.app import FaceAnalysis

                app = FaceAnalysis(name="buffalo_sc", providers=["CPUExecutionProvider"])
                app.prepare(ctx_id=-1, det_size=(320, 320))
                self._face_app = app
            except Exception:
                self._face_app = None

        if enable_yolo:
            try:
                from ultralytics import YOLO

                self._yolo = YOLO("yolov8n.pt")
            except Exception:
                self._yolo = None

    def register_target(self, target_id: str, name: str, kind: str, embedding: list[float] | np.ndarray) -> None:
        vec = np.asarray(embedding, dtype=np.float32)
        self.watchlist_embeddings.append((target_id, name, kind, vec))

    def match_face_embedding(self, query_embedding: list[float] | np.ndarray) -> MatchResult | None:
        q = np.asarray(query_embedding, dtype=np.float32)
        best: MatchResult | None = None
        for target_id, name, kind, emb in self.watchlist_embeddings:
            score = cosine_similarity(q, emb)
            if score >= self.threshold and (best is None or score > best.score):
                best = MatchResult(target_id=target_id, name=name, score=round(score, 3), kind=kind)
        return best

    def detect_vehicles(self, frame_bgr: np.ndarray) -> list[dict[str, Any]]:
        if self._yolo is None:
            return []
        results = self._yolo.predict(frame_bgr, imgsz=480, conf=0.4, verbose=False)
        detections: list[dict[str, Any]] = []
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = r.names.get(cls_id, str(cls_id))
                if label in {"car", "motorcycle", "bus", "truck"}:
                    x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
                    detections.append({
                        "label": label,
                        "confidence": round(float(box.conf[0]), 3),
                        "bbox": [x1, y1, x2, y2],
                    })
        return detections

    def check_violation(
        self,
        camera_id: str,
        frame_bgr: np.ndarray,
        plate_text: str | None = None,
        violation_type: str = "restricted_zone",
        snapshot_path: str | None = None,
    ) -> ViolationReport | None:
        vehicles = self.detect_vehicles(frame_bgr)
        if not vehicles and not plate_text:
            return None
        top_conf = max((v["confidence"] for v in vehicles), default=0.75)
        return ViolationReport(
            camera_id=camera_id,
            plate=(plate_text or "UNKNOWN").upper(),
            violation_type=violation_type,
            confidence=top_conf,
            snapshot_path=snapshot_path,
        )