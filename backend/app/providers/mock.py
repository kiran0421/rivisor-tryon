"""Mock provider: overlays the garment image on the torso area of each frame."""
import asyncio
import io
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .base import FrameResult, GarmentRef, ProviderSession, TryOnProvider

# Rough torso placement (fractions of frame) by category group.
LOWER = {"trousers", "jeans", "skirts"}
FULL = {"dresses", "sarees", "lehengas", "salwar_suits", "sherwanis", "kurtas", "kurtis"}
_FACE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
DETECT_EVERY = 3  # run face detection on every Nth frame, reuse the smoothed box in between


def _detect_face(frame: Image.Image):
    """Largest face as (x, y, w, h) in frame pixels, or None."""
    scale = 320 / frame.width
    small = frame.resize((320, int(frame.height * scale)))
    gray = cv2.cvtColor(np.asarray(small), cv2.COLOR_RGB2GRAY)
    faces = _FACE.detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5, minSize=(30, 30))
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return tuple(float(v) / scale for v in (x, y, w, h))


class MockProvider(TryOnProvider):
    name = "mock"

    def __init__(self, switch_delay: float = 0.4):
        self.switch_delay = switch_delay

    async def start(self, session_id, tenant_id):
        return ProviderSession(session_id=session_id, tenant_id=tenant_id)

    async def set_garment(self, ps: ProviderSession, garment: GarmentRef):
        await asyncio.sleep(self.switch_delay)  # simulate model warm-up for a new garment
        img = None
        if garment.image_path:
            try:
                img = Image.open(garment.image_path).convert("RGBA")
            except OSError:
                img = None
        ps.garment = garment
        ps.state["overlay"] = img

    async def process_frame(self, ps, frame_jpeg):
        t0 = time.perf_counter()
        out = await asyncio.to_thread(self._composite, ps, frame_jpeg)
        return FrameResult(image=out, latency_ms=(time.perf_counter() - t0) * 1000)

    def _composite(self, ps: ProviderSession, frame_jpeg: bytes) -> bytes:
        frame = Image.open(io.BytesIO(frame_jpeg)).convert("RGB")
        W, H = frame.size
        overlay = ps.state.get("overlay")
        if overlay is not None and ps.garment:
            self._place(ps, frame, overlay)
        d = ImageDraw.Draw(frame)
        label = f"MOCK · {ps.garment.name if ps.garment else 'no garment'}"
        d.rectangle((0, 0, W, 22), fill=(0, 0, 0))
        d.text((8, 5), label, fill=(255, 255, 255))
        buf = io.BytesIO()
        frame.save(buf, "JPEG", quality=75)
        return buf.getvalue()

    def _place(self, ps: ProviderSession, frame: Image.Image, overlay: Image.Image):
        """Anchor the garment under the detected face (neck/shoulders), sized from face width."""
        W, H = frame.size
        n = ps.state.get("n", 0)
        ps.state["n"] = n + 1
        if n % DETECT_EVERY == 0:
            found = _detect_face(frame)
            prev = ps.state.get("face")
            if found and prev:  # smooth jitter
                found = tuple(0.5 * a + 0.5 * b for a, b in zip(found, prev))
            if found:
                ps.state["face"], ps.state["miss"] = found, 0
            else:
                ps.state["miss"] = ps.state.get("miss", 0) + 1
                if ps.state["miss"] > 5:
                    ps.state["face"] = None
        face = ps.state.get("face")
        cat = ps.garment.category
        if face:
            fx, fy, fw, fh = face
            gw = int(fw * (2.4 if cat in LOWER else 3.4))
            cx = fx + fw / 2
            top = fy + fh * (3.4 if cat in LOWER else 0.95)  # waist for bottoms, neck otherwise
        else:  # no face found: fixed torso area
            gw = int(W * (0.40 if cat in LOWER else 0.50))
            cx = W / 2
            top = H * (0.55 if cat in LOWER else 0.38)
        gh = max(1, int(gw * overlay.height / overlay.width))
        g = overlay.resize((max(1, gw), gh))
        g.putalpha(g.getchannel("A").point(lambda a: int(a * 0.92)))
        frame.paste(g, (int(cx - gw / 2), int(top)), g)  # PIL clips anything off-frame

    async def stop(self, ps):
        ps.state.clear()
