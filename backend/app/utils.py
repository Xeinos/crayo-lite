import os
import uuid
import subprocess
from typing import List, Dict, Tuple
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy.editor import ImageSequenceClip, AudioFileClip

def ensure_dirs(data_dir: str):
    os.makedirs(data_dir, exist_ok=True)

def _hex_to_rgb(h: str) -> Tuple[int,int,int]:
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def tts_espeak(text: str, voice: str, wpm: int, pitch: int, data_dir: str) -> str:
    out = os.path.join(data_dir, f"{uuid.uuid4()}.wav")
    # espeak-ng voices list example: en-us, en, en-uk; keep generic
    cmd = [
        "espeak-ng",
        "-v", voice,
        "-s", str(wpm),
        "-p", str(pitch),
        "-w", out,
        text
    ]
    subprocess.run(cmd, check=True)
    return out

def _wrap_text(draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> str:
    # simple wrap: add line breaks so text fits within max_width
    words = text.split()
    lines = []
    cur = ''
    for w in words:
        test = (cur + ' ' + w).strip()
        wsize = draw.textbbox((0,0), test, font=font)
        if (wsize[2]-wsize[0]) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return '\n'.join(lines)

def render_fake_text_video(messages: List[Dict], width: int, height: int, fps: int,
                           bg_color: str, bubble_me: str, bubble_them: str, text_color: str,
                           data_dir: str) -> str:
    # Simple chat bubble animation: each message fades in and slides up
    duration_per_msg = 1.2
    total_duration = max(4, int(len(messages) * duration_per_msg) + 2)
    frames = []
    bg_rgb = _hex_to_rgb(bg_color)
    me_rgb = _hex_to_rgb(bubble_me)
    them_rgb = _hex_to_rgb(bubble_them)
    text_rgb = _hex_to_rgb(text_color)

    # Load a safe fallback font
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 42)
    except:
        font = ImageFont.load_default()

    # Precompute laid-out messages
    bubble_padding = 24
    bubble_max_w = int(width * 0.78)
    spacing = 28

    laid_out = []
    for msg in messages:
        canvas = Image.new("RGB", (width, height), bg_rgb)
        draw = ImageDraw.Draw(canvas)
        # measure text wrapped
        wtext = _wrap_text(draw, msg['text'], font, bubble_max_w - bubble_padding*2)
        bbox = draw.multiline_textbbox((0,0), wtext, font=font, spacing=6)
        bw = min(bubble_max_w, (bbox[2]-bbox[0]) + bubble_padding*2)
        bh = (bbox[3]-bbox[1]) + bubble_padding*2
        laid_out.append((msg['sender'], wtext, bw, bh))

    # Render frames
    # We'll stack bubbles from bottom up as they appear
    total_frames = total_duration * fps
    timeline = []
    t = 0.8
    for i in range(len(laid_out)):
        timeline.append(t)
        t += duration_per_msg

    for f in range(total_frames):
        t_sec = f / fps
        img = Image.new("RGB", (width, height), bg_rgb)
        draw = ImageDraw.Draw(img)

        y = height - 80
        # draw from last to first (bottom to top)
        for i in range(len(laid_out)-1, -1, -1):
            appear_t = timeline[i] if i < len(timeline) else 0
            if t_sec < appear_t:
                continue
            sender, wtext, bw, bh = laid_out[i]
            # pick side
            is_me = sender.lower() in ("me","user","you","speaker")
            x = width - bw - 32 if is_me else 32
            color = me_rgb if is_me else them_rgb
            # entry animation (fade/slide)
            dt = max(0.0, min(1.0, (t_sec - appear_t) / 0.4))
            y_draw = int(y + (1.0 - dt) * 30)
            alpha = int(255 * dt)

            bubble = Image.new("RGBA", (bw, bh), (0,0,0,0))
            bdraw = ImageDraw.Draw(bubble)
            # rounded rectangle
            bdraw.rounded_rectangle([0,0,bw,bh], radius=24, fill=(*color, 255))
            # text
            bdraw.multiline_text((bubble_padding, bubble_padding), wtext, font=font, fill=(255,255,255,255), spacing=6)
            # apply alpha
            bubble.putalpha(alpha)

            img.paste(bubble, (x, y_draw - bh), bubble)
            y = y_draw - bh - spacing

        frames.append(np.array(img))

    clip = ImageSequenceClip(frames, fps=fps)
    out = os.path.join(data_dir, f"{uuid.uuid4()}.mp4")
    clip.write_videofile(out, codec="libx264", audio=False, fps=fps, verbose=False, logger=None)
    return out

def hardburn_captions(video_path: str, srt_path: str, data_dir: str) -> str:
    out = os.path.join(data_dir, f"{uuid.uuid4()}.mp4")
    # Style captions: white with outline, bottom-center
    vf = f"subtitles={srt_path}:force_style='Fontsize=36,Outline=3,BorderStyle=3,Alignment=2'"
    cmd = ["ffmpeg", "-y", "-i", video_path, "-vf", vf, "-c:a", "copy", out]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out

def split_screen_ffmpeg(path1: str, path2: str, layout: str, data_dir: str) -> str:
    out = os.path.join(data_dir, f"{uuid.uuid4()}.mp4")
    if layout == "vstack":
        # Stack vertically 1080x1920 (each 1080x960)
        filtergraph = (
            "[0:v]scale=1080:960:force_original_aspect_ratio=decrease,pad=1080:960:(ow-iw)/2:(oh-ih)/2[top]; " 
            "[1:v]scale=1080:960:force_original_aspect_ratio=decrease,pad=1080:960:(ow-iw)/2:(oh-ih)/2[bot]; " 
            "[top][bot]vstack=inputs=2[v]"
        )
    else:
        # Horizontal stack 1080x1920 (each 540x1920)
        filtergraph = (
            "[0:v]scale=540:1920:force_original_aspect_ratio=decrease,pad=540:1920:(ow-iw)/2:(oh-ih)/2[l]; " 
            "[1:v]scale=540:1920:force_original_aspect_ratio=decrease,pad=540:1920:(ow-iw)/2:(oh-ih)/2[r]; " 
            "[l][r]hstack=inputs=2[v]"
        )
    cmd = [
        "ffmpeg", "-y",
        "-i", path1,
        "-i", path2,
        "-filter_complex", filtergraph,
        "-map", "[v]", "-map", "0:a?", "-r", "30",
        "-c:v", "libx264", "-crf", "20", "-preset", "medium",
        out
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out
