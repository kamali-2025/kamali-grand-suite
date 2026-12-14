import os
import subprocess
import wave
import imageio_ffmpeg
import numpy as np
import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

FPS = 60
TOTAL_FRAMES = 1320  # 22 seconds covering all 5 eras
OUT_MP4 = "cosmos_genesis.mp4"
RAW_MP4 = "_temp_video.mp4"
WAV_PATH = "_temp_audio.wav"

def mix_soundtrack(path, total_frames, fps):
    sr = 44100
    duration = total_frames / fps
    total_samples = int(sr * duration)
    mix = np.zeros((total_samples, 2), dtype=np.float32)

    def add_clip(stereo_int16, start_sec):
        start = int(start_sec * sr)
        if start >= total_samples:
            return
        end = min(total_samples, start + len(stereo_int16))
        mix[start:end] += stereo_int16[: end - start].astype(np.float32)

    t_boom = np.linspace(0, 3.5, int(sr * 3.5), endpoint=False)
    freq_sweep = 95 * np.exp(-t_boom * 1.6) + 28
    sub_boom = np.sin(2 * np.pi * freq_sweep * t_boom) * np.exp(-t_boom * 1.1)
    noise = np.random.uniform(-1, 1, len(t_boom)) * np.exp(-t_boom * 2.4) * 0.35
    boom_wave = np.clip((sub_boom * 0.85 + noise) * 28000, -32767, 32767).astype(np.int16)
    add_clip(np.column_stack((boom_wave, boom_wave)), 0.0)

    t_pad = np.linspace(0, 8.0, int(sr * 8.0), endpoint=False)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.125 * t_pad)
    pad = (
        np.sin(2 * np.pi * 65.41 * t_pad) * 0.35
        + np.sin(2 * np.pi * 98.00 * t_pad) * 0.25
        + np.sin(2 * np.pi * 146.83 * t_pad) * 0.20 * lfo
        + np.sin(2 * np.pi * 196.00 * t_pad + np.sin(2 * np.pi * 0.25 * t_pad)) * 0.15
    )
    pad_wave = np.clip(pad * 9500, -32767, 32767).astype(np.int16)
    pad_stereo = np.column_stack((pad_wave, pad_wave))
    t_cursor = 0.0
    while t_cursor < duration:
        add_clip(pad_stereo, t_cursor)
        t_cursor += 8.0

    t_chime = np.linspace(0, 1.4, int(sr * 1.4), endpoint=False)
    env = np.exp(-t_chime * 3.2) * (1 - np.exp(-t_chime * 60))
    chime = (
        np.sin(2 * np.pi * 523.25 * t_chime) * 0.5
        + np.sin(2 * np.pi * 783.99 * t_chime) * 0.35
        + np.sin(2 * np.pi * 1046.50 * t_chime) * 0.2
    ) * env
    chime_wave = np.clip(chime * 11000, -32767, 32767).astype(np.int16)
    chime_stereo = np.column_stack((chime_wave, chime_wave))
    for era_frame in (240, 520, 740, 960):
        add_clip(chime_stereo, era_frame / fps)

    pcm = np.clip(mix, -32767, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

def main():
    src = open("cosmos_genesis.py", "r", encoding="utf-8").read()
    src = src.replace("while running:", "while running and frame < RECORD_LIMIT:", 1)

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    proc = subprocess.Popen(
        [
            ffmpeg, "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", "1080x780",
            "-pix_fmt", "rgb24",
            "-r", str(FPS),
            "-i", "-",
            "-an",
            "-vcodec", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "18",
            RAW_MP4,
        ],
        stdin=subprocess.PIPE,
    )

    orig_flip = pygame.display.flip

    def capture_flip():
        orig_flip()
        surf = pygame.display.get_surface()
        raw = pygame.image.tobytes(surf, "RGB")
        proc.stdin.write(raw)

    pygame.display.flip = capture_flip
    ns = {"__name__": "__main__", "RECORD_LIMIT": TOTAL_FRAMES}
    print(f"Rendering {TOTAL_FRAMES} frames at {FPS} fps...")
    exec(compile(src, "cosmos_genesis.py", "exec"), ns)

    proc.stdin.close()
    proc.wait()

    print("Mixing cosmic soundtrack...")
    mix_soundtrack(WAV_PATH, TOTAL_FRAMES, FPS)

    print(f"Muxing {OUT_MP4}...")
    subprocess.run(
        [
            ffmpeg, "-y",
            "-i", RAW_MP4,
            "-i", WAV_PATH,
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            OUT_MP4,
        ],
        check=True,
    )
    os.remove(RAW_MP4)
    os.remove(WAV_PATH)
    print(f"Done! Saved {OUT_MP4}")

if __name__ == "__main__":
    main()
