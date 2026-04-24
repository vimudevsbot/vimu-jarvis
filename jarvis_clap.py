#!/usr/bin/env python3
"""
JARVIS-style Morning Assistant
Detects 2 claps → TTS greeting + plays music

Requirements on the target machine:
  sudo apt-get install portaudio19-dev sox libsox-dev
  uv pip install sounddevice scipy numpy edge-tts pygame

Run:
  python3 jarvis_clap.py
"""

import numpy as np
import sounddevice as sd
import scipy.io.wavfile as wav
import subprocess
import os
import sys
import threading
import queue
import tempfile

# ── CONFIGURATION ──────────────────────────────────────────────────────────────
CLAP_THRESHOLD    = 0.40    # RMS amplitude threshold (0–1). Adjust if too sensitive.
CLAP_MIN_INTERVAL = 0.30   # seconds between claps
CLAP_COUNT_TARGET  = 2       # claps needed to trigger
COOLDOWN_SECONDS   = 10.0    # seconds before listening again

MUSIC_FILE   = "morning_ambient.mp3"   # put your music file next to this script
GREETING_TXT = "Buenos días, Villegas. ¿Qué vamos a realizar el día de hoy?"

# Voice (edge-tts: pick any Microsoft voice)
VOICE = "es-ES-AlvaroNeural"  # нейтральный испанский (Кастилия)
# Alternatives:
#   es-ES-AlvaroNeural   Spanish (Spain)
#   es-MX-DaliaNeural     Spanish (Mexico)
#   es-CL-CatalinaNeural  Spanish (Chile)
#   en-US-ChristopherNeural  English (US)
#   en-US-JennyNeural     English (US female)

TEMP_DIR = tempfile.gettempdir()
WAV_PATH = os.path.join(TEMP_DIR, "jarvis_greeting.wav")
MP3_PATH = os.path.join(TEMP_DIR, "jarvis_greeting.mp3")
# ───────────────────────────────────────────────────────────────────────────────

# Queue for audio chunks from the microphone
_audio_q: queue.Queue[float] = queue.Queue()
_running  = True


def audio_callback(indata, frames, time, status):
    """Called by sounddevice for each audio block. Push RMS to queue."""
    if status:
        print(f"[audio callback] {status}", file=sys.stderr)
    # Compute RMS amplitude of this block
    rms = float(np.sqrt(np.mean(indata.astype(np.float32) ** 2)))
    _audio_q.put(rms)


def detect_claps(q: queue.Queue) -> list[float]:
    """
    Listen for `CLAP_COUNT_TARGET` claps separated by CLAP_MIN_INTERVAL.
    Returns list of timestamps (seconds from start) when each clap was detected.
    """
    claps: list[float] = []
    last_clap_time = -999.0
    silence_streak = 0      # consecutive low-energy frames
    ENERGY_HISTORY = 10     # frames to consider for baseline

    print("🎙️  Escuchando... (2 aplausos para activar JARVIS)")
    print(f"   Threshold: {CLAP_THRESHOLD} | Intervalo mínimo: {CLAP_MIN_INTERVAL}s")

    while claps < [None] * (CLAP_COUNT_TARGET - 1) or len(claps) < CLAP_COUNT_TARGET:
        try:
            rms = q.get(timeout=2.0)
        except queue.Empty:
            if not _running:
                return []
            continue

        is_clap = (
            rms > CLAP_THRESHOLD
            and (len(claps) == 0
                 or (rms - claps[-1]) > 0.05)  # ensure distinct peaks
        )

        if is_clap:
            t = len(claps) + 1
            print(f"   👏 Aplauso #{t} detectado  (RMS={rms:.3f})")
            claps.append(rms)
            silence_streak = 0
        else:
            silence_streak += 1

    return claps


async def generate_greeting_voice():
    """Generate TTS audio file using edge-tts."""
    import edge_tts
    print(f"🗣️  Generando voz: «{GREETING_TXT}»")
    communicate = edge_tts.Communicate(GREETING_TXT, VOICE)
    await communicate.save(MP3_PATH)
    print(f"   Guardado: {MP3_PATH}")


def generate_greeting():
    """Run the async TTS generation."""
    try:
        import asyncio
        asyncio.run(generate_greeting_voice())
    except Exception as e:
        print(f"[TTS ERROR] {e}", file=sys.stderr)
        # Fallback: use system TTS if available
        try:
            subprocess.run([" espeak", GREETING_TXT], shell=True, capture_output=True)
        except Exception:
            pass


def play_music_and_speak():
    """Play the background music while JARVIS speaks."""
    import pygame

    # ── Generate TTS in background thread ──
    tts_thread = threading.Thread(target=generate_greeting, daemon=True)
    tts_thread.start()

    # ── Start ambient music ──
    music_path = os.path.join(os.path.dirname(__file__), MUSIC_FILE)
    if not os.path.exists(music_path):
        print(f"[MUSIC] No se encontró '{music_path}' — solo TTS", file=sys.stderr)
        music_path = None

    pygame.mixer.init()
    if music_path:
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play()

    # ── Play TTS: convert MP3 → WAV for pygame playback ──
    tts_thread.join()  # wait for TTS file
    if os.path.exists(MP3_PATH):
        try:
            # sox converts MP3 to WAV in memory
            subprocess.run(
                ["sox", MP3_PATH, WAV_PATH],
                capture_output=True,
            )
        except Exception as e:
            print(f"[sox convert error] {e}", file=sys.stderr)
            # fallback: try playing MP3 directly
            WAV_PATH = MP3_PATH

        if os.path.exists(WAV_PATH):
            sound = pygame.mixer.Sound(WAV_PATH)
            sound.set_volume(1.0)
            sound.play()

    # Wait for music to finish
    if music_path:
        while pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(
                max(0.0, 0.4 - (pygame.mixer.music.get_pos() / 60000) * 0.4)
            )
            pygame.time.Clock().tick(10)

    pygame.mixer.quit()
    print("✅ Reproducción terminée.")


def wait_cooldown():
    """Wait and show countdown."""
    import time
    print(f"\n⏳ Cooldown de {COOLDOWN_SECONDS}s... ", end="", flush=True)
    for i in range(int(COOLDOWN_SECONDS), 0, -1):
        time.sleep(1)
        print(f"\b\b\b\b\b{i}s... ", end="", flush=True)
    print("\b\b\b\b\bListo.   \n")


def main():
    global _running

    print("=" * 50)
    print("  🤖  VIMU JARVIS — Asistente de Buenos Días")
    print("=" * 50)
    print(f"  Música:    {MUSIC_FILE}")
    print(f"  Voz:       {VOICE}")
    print(f"  Saludo:    «{GREETING_TXT}»")
    print(f"  Aplausos:  {CLAP_COUNT_TARGET}")
    print(f"  Threshold: {CLAP_THRESHOLD}")
    print("=" * 50)

    try:
        devices = sd.query_devices()
        if not devices or all(d.get('device', 0) < 0 for d in devices if isinstance(d, dict)):
            print("❌ No se detectó micrófono. Conecta uno e intenta de nuevo.")
            return
    except Exception as e:
        print(f"❌ Error consultando dispositivos: {e}")
        return

    # Use default input device
    try:
        default_in = sd.query_devices(kind='input')
        print(f"🎤  Usando micrófono: {default_in['name']}")
    except Exception:
        default_in = None

    stream = sd.InputStream(
        samplerate=44100,
        blocksize=2048,
        device=default_in['index'] if default_in else None,
        channels=1,
        dtype='float32',
        callback=audio_callback,
    )

    with stream:
        while True:
            try:
                claps = detect_claps(_audio_q)
                if len(claps) >= CLAP_COUNT_TARGET:
                    print("\n🎉 ¡2 aplausos detectados! Activando JARVIS...\n")
                    try:
                        play_music_and_speak()
                    except ImportError as e:
                        print(f"❌ Error importing pygame: {e}")
                        print("   Instálalo con: uv pip install pygame")
                    wait_cooldown()
            except KeyboardInterrupt:
                print("\n\n👋 ¡Hasta luego!")
                _running = False
                break


if __name__ == "__main__":
    main()
