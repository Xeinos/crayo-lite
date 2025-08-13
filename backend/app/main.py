import os
import uuid
import subprocess
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from app.utils import ensure_dirs, tts_espeak, render_fake_text_video, hardburn_captions, split_screen_ffmpeg

DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
ensure_dirs(DATA_DIR)

app = FastAPI(title="crayo-lite API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = "en-us"
    speed_wpm: Optional[int] = 170
    pitch: Optional[int] = 40

@app.post("/tts")
def api_tts(req: TTSRequest):
    outpath = tts_espeak(text=req.text, voice=req.voice, wpm=req.speed_wpm, pitch=req.pitch, data_dir=DATA_DIR)
    return {"file": outpath, "download_url": f"/file/{os.path.basename(outpath)}"}

class ChatMessage(BaseModel):
    sender: str
    text: str

class FakeTextRequest(BaseModel):
    messages: List[ChatMessage]
    width: Optional[int] = 1080
    height: Optional[int] = 1920
    fps: Optional[int] = 30
    bg_color: Optional[str] = "#111111"
    bubble_me: Optional[str] = "#1f6feb"
    bubble_them: Optional[str] = "#2b2d31"
    text_color: Optional[str] = "#ffffff"

@app.post("/fake-text/render")
def api_fake_text(req: FakeTextRequest):
    outpath = render_fake_text_video(
        messages=[m.dict() for m in req.messages],
        width=req.width, height=req.height, fps=req.fps,
        bg_color=req.bg_color, bubble_me=req.bubble_me,
        bubble_them=req.bubble_them, text_color=req.text_color,
        data_dir=DATA_DIR
    )
    return {"file": outpath, "download_url": f"/file/{os.path.basename(outpath)}"}

@app.post("/captions/hardburn")
def api_hardburn(video: UploadFile = File(...), srt_text: str = Form(...)):
    # Write inputs
    vid_id = str(uuid.uuid4())
    vid_path = os.path.join(DATA_DIR, f"{vid_id}_{video.filename}")
    with open(vid_path, "wb") as f:
        f.write(video.file.read())
    srt_path = os.path.join(DATA_DIR, f"{vid_id}.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt_text)
    outpath = hardburn_captions(vid_path, srt_path, data_dir=DATA_DIR)
    return {"file": outpath, "download_url": f"/file/{os.path.basename(outpath)}"}

@app.post("/video/split-screen")
def api_split(top: UploadFile = File(None), bottom: UploadFile = File(None),
              left: UploadFile = File(None), right: UploadFile = File(None),
              layout: str = Form("vstack")):
    # Accept either top+bottom for vertical stack, or left+right for horizontal
    in1, in2 = None, None
    name_bits = []
    if layout == "vstack":
        in1 = top
        in2 = bottom
        name_bits = ["top", "bottom"]
    else:
        in1 = left
        in2 = right
        name_bits = ["left", "right"]
    if not in1 or not in2:
        return JSONResponse({"error": "Please upload two videos for the chosen layout."}, status_code=400)
    id0 = str(uuid.uuid4())
    p1 = os.path.join(DATA_DIR, f"{id0}_{name_bits[0]}_{in1.filename}")
    p2 = os.path.join(DATA_DIR, f"{id0}_{name_bits[1]}_{in2.filename}")
    with open(p1, "wb") as f:
        f.write(in1.file.read())
    with open(p2, "wb") as f:
        f.write(in2.file.read())
    outpath = split_screen_ffmpeg(p1, p2, layout=layout, data_dir=DATA_DIR)
    return {"file": outpath, "download_url": f"/file/{os.path.basename(outpath)}"}

@app.get("/file/{name}")
def file_serve(name: str):
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        return JSONResponse({"error": "Not found"}, status_code=404)
    return FileResponse(path, filename=name)
