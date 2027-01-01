"""Local live-dubbing helper: tab audio in, English speech and captions out.

Speaks the same WebSocket message shape as the Gemini Live API, so the extension's
on-page mode can use either one. Audio stays on this computer and nothing is saved.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import json
import logging
import os
import re
import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

log = logging.getLogger("stream2heart.local_dub")

HOST, PORT, PATH = "127.0.0.1", 8765, "/v1/live"
INPUT_RATE, OUTPUT_RATE = 16000, 24000
FRAME = INPUT_RATE // 10  # 100 ms
SILENCE_RMS = 0.008
MIN_SECONDS, MAX_SECONDS, PAUSE_SECONDS = 5.0, 10.0, 0.5
SPEECH_SPEED = 1.15
MAX_QUEUE = 5  # segments waiting; beyond this the oldest is dropped

KOKORO_BASE = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
)
KOKORO_FILES = {
    "kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}

# Stock phrases Whisper invents over music or near-silence.
INVENTED = {
    "thanks for watching",
    "thank you for watching",
    "subscribe to my channel",
    "gracias por ver el video",
    "subtítulos realizados por la comunidad de amara.org",
}

# Spanish is heard and translated in two steps: it is far more accurate than one step and
# never leaves Spanish words in the English.
TRANSLATOR = "gaudi/opus-mt-es-en-ctranslate2"
TRANSLATOR_REVISION = "ef459fb7b0511ea2d1ec9279f8d6cf80661bf9f7"
# Names the speech model should expect in these programs.
SPANISH_HINT = (
    "Adoración matutina. Jehová, Jesucristo, Salmo, Proverbios, Isaías, "
    "Traducción del Nuevo Mundo, Betel, Atalaya, congregación, precursor."
)
GLOSSARY = (
    (r"\b(?:translation of the New World|New World translation)\b", "New World Translation"),
    (r"\bJehová\b", "Jehovah"),
)
BOOKS = (
    "Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|Samuel|Kings|Chronicles|"
    "Ezra|Nehemiah|Esther|Job|Psalms?|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|"
    "Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|"
    "Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|Corinthians|Galatians|"
    "Ephesians|Philippians|Colossians|Thessalonians|Timothy|Titus|Philemon|Hebrews|James|Peter|"
    "Jude|Revelation"
)
# A spoken verse number such as "seis treinta y tres" can come out as "6, 30 and 3".
SPLIT_VERSE = re.compile(rf"\b({BOOKS}) (\d{{1,3}}),? ([2-9]0) and ([1-9])\b")
CITATION = re.compile(rf"\b({BOOKS}) (\d{{1,3}}):\s?(\d{{1,3}})")

Translate = Callable[[np.ndarray], str]
Speak = Callable[[str], np.ndarray]


class Segmenter:
    """Cuts a PCM16 16 kHz stream at pauses and drops silent stretches."""

    def __init__(self) -> None:
        self._pending = np.zeros(0, dtype=np.int16)
        self._frames: list[np.ndarray] = []
        self._voiced = False
        self._quiet = 0

    def push(self, pcm: bytes) -> list[np.ndarray]:
        samples = np.frombuffer(pcm[: len(pcm) // 2 * 2], dtype="<i2")
        self._pending = np.concatenate((self._pending, samples))
        done: list[np.ndarray] = []
        while len(self._pending) >= FRAME:
            frame, self._pending = self._pending[:FRAME], self._pending[FRAME:]
            loud = float(np.sqrt(np.mean((frame / 32768.0) ** 2))) >= SILENCE_RMS
            self._frames.append(frame)
            self._voiced = self._voiced or loud
            self._quiet = 0 if loud else self._quiet + 1
            seconds = len(self._frames) * FRAME / INPUT_RATE
            paused = self._quiet * FRAME / INPUT_RATE >= PAUSE_SECONDS
            if not self._voiced:
                # Keep a short lead-in so the first syllable is not clipped.
                del self._frames[:-3]
            elif seconds >= MAX_SECONDS or (seconds >= MIN_SECONDS and paused):
                done.append(self._cut())
        return done

    def flush(self) -> np.ndarray | None:
        return self._cut() if self._voiced else None

    def _cut(self) -> np.ndarray:
        segment = np.concatenate(self._frames).astype(np.float32) / 32768.0
        self._frames, self._voiced, self._quiet = [], False, 0
        return segment


def allowed_origin(origin: str | None) -> bool:
    """Only browser extensions may connect; web pages on this computer may not."""
    return bool(origin) and str(origin).startswith("chrome-extension://")


def heard(text: str, no_speech: float, confidence: float) -> bool:
    """False for stretches Whisper most likely made up."""
    invented = text.strip().strip(".!").lower() in INVENTED
    return not invented and not (no_speech > 0.6 and confidence < -0.5)


def polish(text: str) -> str:
    """Use the usual English wording for names the translator gets slightly wrong."""
    for pattern, wording in GLOSSARY:
        text = re.sub(pattern, wording, text, flags=re.IGNORECASE)
    return SPLIT_VERSE.sub(lambda m: f"{m[1]} {m[2]}:{int(m[3]) + int(m[4])}", text)


def read_aloud(text: str) -> str:
    """Spell out scripture citations so the voice does not read them like a clock time."""
    return CITATION.sub(r"\1 \2, verse \3", text)


def sentences(text: str) -> list[str]:
    return [part for part in re.split(r"(?<=[.?!])\s+", text.strip()) if part]


def spanish_translator() -> Callable[[str], str]:
    import ctranslate2
    import sentencepiece
    from huggingface_hub import snapshot_download

    folder = snapshot_download(TRANSLATOR, revision=TRANSLATOR_REVISION)
    model = ctranslate2.Translator(folder, device="cpu", compute_type="int8")
    source = sentencepiece.SentencePieceProcessor(model_file=f"{folder}/source.spm")
    target = sentencepiece.SentencePieceProcessor(model_file=f"{folder}/target.spm")

    def english(text: str) -> str:
        parts = sentences(text)
        if not parts:
            return ""
        batch = [source.encode(part, out_type=str) + ["</s>"] for part in parts]
        results = model.translate_batch(batch, beam_size=4)
        return polish(" ".join(target.decode(result.hypotheses[0]) for result in results))

    return english


def turn_message(text: str, speech: np.ndarray) -> dict[str, Any]:
    pcm = (np.clip(speech, -1.0, 1.0) * 32767).astype("<i2").tobytes()
    return {
        "serverContent": {
            "outputTranscription": {"text": text, "finished": True},
            "modelTurn": {
                "parts": [
                    {
                        "inlineData": {
                            "data": base64.b64encode(pcm).decode("ascii"),
                            "mimeType": f"audio/pcm;rate={OUTPUT_RATE}",
                        }
                    }
                ]
            },
            "turnComplete": True,
        }
    }


def create_app(translate: Translate, speak: Speak) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    # One thread, so a dropped session's unfinished job cannot overlap the next one.
    engine = ThreadPoolExecutor(max_workers=1)

    @app.websocket(PATH)
    async def live(socket: WebSocket) -> None:
        if not allowed_origin(socket.headers.get("origin")):
            await socket.close(code=1008)
            return
        await socket.accept()
        segmenter = Segmenter()
        queue: asyncio.Queue[np.ndarray] = asyncio.Queue()

        async def work() -> None:
            loop = asyncio.get_running_loop()
            while True:
                segment = await queue.get()
                try:
                    text = (await loop.run_in_executor(engine, translate, segment)).strip()
                    if not text:
                        continue
                    speech = await loop.run_in_executor(engine, speak, text)
                except Exception as error:  # surface engine failures to the popup
                    log.exception("segment failed")
                    await socket.send_json({"error": {"message": f"local_engine_failed: {error}"}})
                    await socket.close(code=1011)
                    return
                try:
                    await socket.send_json(turn_message(text, speech))
                except (WebSocketDisconnect, RuntimeError):
                    return

        def enqueue(segment: np.ndarray) -> None:
            if queue.qsize() >= MAX_QUEUE:
                queue.get_nowait()
                log.warning("computer is behind; skipped a stretch of audio")
            queue.put_nowait(segment)

        worker = asyncio.create_task(work())
        try:
            while True:
                message = json.loads(await socket.receive_text())
                if "setup" in message:
                    await socket.send_json({"setupComplete": {}})
                    continue
                realtime = message.get("realtimeInput", {})
                if data := realtime.get("audio", {}).get("data"):
                    for segment in segmenter.push(base64.b64decode(data)):
                        enqueue(segment)
                if realtime.get("audioStreamEnd") and (last := segmenter.flush()) is not None:
                    enqueue(last)
        except WebSocketDisconnect:
            pass
        finally:
            worker.cancel()

    return app


def model_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / ".cache")
    return Path(base) / "Stream2Heart" / "models"


def fetch_voice_files(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, expected in KOKORO_FILES.items():
        target = folder / name
        if target.exists():
            continue
        print(f"Downloading {name} (first run only)...")
        partial = target.with_suffix(".part")
        digest = hashlib.sha256()
        with httpx.stream("GET", KOKORO_BASE + name, follow_redirects=True, timeout=60) as reply:
            reply.raise_for_status()
            with partial.open("wb") as handle:
                for chunk in reply.iter_bytes():
                    handle.write(chunk)
                    digest.update(chunk)
        if digest.hexdigest() != expected:
            partial.unlink()
            raise RuntimeError(f"{name}: downloaded file does not match the expected checksum")
        partial.replace(target)


def stay_at_full_speed() -> None:
    """Ask Windows not to slow this process down while its window is in the background."""
    if sys.platform != "win32":
        return
    import ctypes
    from ctypes import wintypes

    class Throttling(ctypes.Structure):
        _fields_ = [
            ("Version", wintypes.ULONG),
            ("ControlMask", wintypes.ULONG),
            ("StateMask", wintypes.ULONG),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.SetProcessInformation.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]
    # Control execution speed (1) and leave it switched off (0).
    state = Throttling(1, 1, 0)
    if not kernel32.SetProcessInformation(
        kernel32.GetCurrentProcess(), 4, ctypes.byref(state), ctypes.sizeof(state)
    ):
        log.warning("could not turn off power throttling (%s)", ctypes.get_last_error())


def load_engines(
    whisper_model: str, voice: str, language: str | None, text_log: Path | None = None
) -> tuple[Translate, Speak]:
    from faster_whisper import WhisperModel
    from kokoro_onnx import Kokoro
    from misaki import en, espeak

    folder = model_dir()
    fetch_voice_files(folder)
    two_steps = language == "es"
    print(f"Loading the {whisper_model} speech model (downloads on first run)...")
    whisper = WhisperModel(
        whisper_model, device="cpu", compute_type="int8", cpu_threads=min(16, os.cpu_count() or 4)
    )
    kokoro = Kokoro(str(folder / "kokoro-v1.0.onnx"), str(folder / "voices-v1.0.bin"))

    # Kokoro was trained on misaki's phonemes; espeak alone sounds unnatural.
    pronounce = en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))

    english = spanish_translator() if two_steps else None

    def translate(audio: np.ndarray) -> str:
        segments, _ = whisper.transcribe(
            audio,
            task="transcribe" if two_steps else "translate",
            language=language,
            initial_prompt=SPANISH_HINT if two_steps else None,
            vad_filter=True,
            condition_on_previous_text=False,
        )
        text = " ".join(
            s.text.strip() for s in segments if heard(s.text, s.no_speech_prob, s.avg_logprob)
        )
        result = english(text) if english else text
        if text_log and text:
            with text_log.open("a", encoding="utf-8") as handle:
                handle.write(f"{len(audio) / INPUT_RATE:.1f}s\nHEARD: {text}\nSAID:  {result}\n\n")
        return result

    def speak(text: str) -> np.ndarray:
        phonemes, _ = pronounce(read_aloud(text))
        samples, rate = kokoro.create(phonemes, voice=voice, speed=SPEECH_SPEED, is_phonemes=True)
        if rate != OUTPUT_RATE:
            raise RuntimeError(f"unexpected voice sample rate {rate}")
        return np.asarray(samples, dtype=np.float32)

    return translate, speak


def main() -> None:
    import uvicorn

    parser = argparse.ArgumentParser(description="Stream2Heart local dubbing helper")
    parser.add_argument(
        "--model", default="small", help="speech model: small, medium, turbo, large-v3"
    )
    parser.add_argument(
        "--language", default="es", help="spoken language code, or 'auto' to detect it (slower)"
    )
    parser.add_argument("--voice", default="am_liam", help="Kokoro English voice")
    parser.add_argument(
        "--log-text",
        type=Path,
        help="for fixing mistakes: append what was heard and said to this file (off by default)",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    stay_at_full_speed()
    language = None if args.language == "auto" else args.language
    # "turbo" did no better than "small" on Spanish test speech and left a laptop no spare time.
    translate, speak = load_engines(args.model, args.voice, language, args.log_text)
    print("Ready. Leave this window open while you use Stream2Heart.")
    uvicorn.run(create_app(translate, speak), host=HOST, port=PORT, log_level="warning")


if __name__ == "__main__":
    main()
