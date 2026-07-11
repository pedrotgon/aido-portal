import asyncio
import os
import re
import threading
from dataclasses import dataclass
from typing import Optional

import av
import numpy as np


current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../../../../"))
data_dir = os.path.join(project_root, "data")
TRANSCRIPTION_CACHE_DIR = os.path.join(data_dir, "saida", "txt")
os.makedirs(TRANSCRIPTION_CACHE_DIR, exist_ok=True)

GRANITE_MODEL = os.getenv("AIDO_GRANITE_MODEL", "ibm-granite/granite-speech-4.1-2b")
GRANITE_PLUS_MODEL = os.getenv("AIDO_GRANITE_PLUS_MODEL", "ibm-granite/granite-speech-4.1-2b-plus")
DEFAULT_TRANSCRIPTION_MODEL = os.getenv("AIDO_TRANSCRIPTION_MODEL", "faster-whisper")
MAX_NEW_TOKENS = int(os.getenv("AIDO_GRANITE_MAX_NEW_TOKENS", "4000"))

SUPPORTED_TRANSCRIPTION_MODELS = {
    "granite": "IBM Granite Speech 4.1 2B",
    "granite-plus-speakers": "IBM Granite Speech 4.1 2B Plus (falantes)",
    "granite-plus-timestamps": "IBM Granite Speech 4.1 2B Plus (timestamps)",
    "faster-whisper": "Faster Whisper",
}


@dataclass
class _GraniteRuntime:
    model_id: str
    processor: object
    tokenizer: object
    model: object
    device: str


_runtime: Optional[_GraniteRuntime] = None
_runtime_lock = threading.Lock()


def _decode_audio(path: str):
    """Decode any PyAV-supported media to mono 16 kHz float32."""
    container = av.open(path)
    stream = next((item for item in container.streams if item.type == "audio"), None)
    if stream is None:
        container.close()
        raise ValueError("O arquivo não contém uma faixa de áudio.")
    resampler = av.audio.resampler.AudioResampler(format="flt", layout="mono", rate=16000)
    chunks = []
    for frame in container.decode(stream):
        converted = resampler.resample(frame)
        for output_frame in converted if isinstance(converted, list) else [converted]:
            if output_frame is not None:
                chunks.append(output_frame.to_ndarray().reshape(-1))
    container.close()
    if not chunks:
        raise ValueError("Não foi possível decodificar áudio do arquivo.")
    return np.concatenate(chunks).astype(np.float32)


def _select_device(torch):
    requested = os.getenv("AIDO_GRANITE_DEVICE", "auto").lower()
    if requested != "auto":
        return requested
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def _load_granite(model_id: str) -> _GraniteRuntime:
    global _runtime
    with _runtime_lock:
        if _runtime is not None and _runtime.model_id == model_id:
            return _runtime

        import gc
        import torch
        from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

        _runtime = None
        gc.collect()
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()

        device = _select_device(torch)
        dtype = torch.float16 if device == "mps" else (torch.bfloat16 if device == "cuda" else torch.float32)
        processor = AutoProcessor.from_pretrained(model_id, local_files_only=True)
        model = AutoModelForSpeechSeq2Seq.from_pretrained(
            model_id,
            dtype=dtype,
            local_files_only=True,
        )
        model.to(device)
        model.eval()
        _runtime = _GraniteRuntime(model_id, processor, processor.tokenizer, model, device)
        return _runtime


def _granite_prompt(mode: str) -> str:
    if mode == "granite-plus-speakers":
        return "<|audio|> Speaker attribution: Transcribe and denote who is speaking by adding [Speaker 1]: and [Speaker 2]: tags before speaker turns."
    if mode == "granite-plus-timestamps":
        return "<|audio|> Timestamps: Transcribe the speech. After each word, add a timestamp tag showing the end time in centiseconds, e.g. hello [T:45] world [T:82]"
    return "<|audio|> transcribe the speech with proper punctuation and capitalization."


def _format_plus_output(text: str, mode: str) -> str:
    text = text.strip()
    if mode == "granite-plus-speakers":
        text = re.sub(r"\s*(\[Speaker \d+\]:)\s*", r"\n\1 ", text).strip()
        return re.sub(r"\[Speaker (\d+)\]:", r"Falante \1:", text)
    if mode == "granite-plus-timestamps":
        parts = re.split(r"\[T:(\d+)\]", text)
        offset = 0.0
        previous = 0.0
        words = []
        for word, raw_time in zip(parts[::2], parts[1::2]):
            time_value = float(raw_time) / 100
            while time_value + offset < previous:
                offset += 10
            previous = time_value + offset
            cleaned = word.replace("_", " ").strip()
            if cleaned:
                words.append(f"{cleaned} [{previous:0.2f}s]")
        return " ".join(words)
    return text


def _run_granite(path: str, mode: str) -> str:
    import torch

    model_id = GRANITE_MODEL if mode == "granite" else GRANITE_PLUS_MODEL
    runtime = _load_granite(model_id)
    audio = _decode_audio(path)
    chat = [{"role": "user", "content": _granite_prompt(mode)}]
    prompt = runtime.tokenizer.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)
    inputs = runtime.processor(prompt, audio, device=runtime.device, return_tensors="pt").to(runtime.device)
    with torch.inference_mode():
        outputs = runtime.model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
            num_beams=1,
        )
    new_tokens = outputs[0, inputs["input_ids"].shape[-1]:]
    text = runtime.tokenizer.decode(new_tokens, add_special_tokens=False, skip_special_tokens=True)
    return _format_plus_output(text, mode)


def _run_whisper(path: str) -> str:
    from faster_whisper import WhisperModel

    model_name = os.getenv("AIDO_WHISPER_MODEL", "small")
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(path, beam_size=5, language="pt")
    return "".join(segment.text for segment in segments).strip()


def _run_transcription(path: str, mode: str) -> str:
    if mode == "faster-whisper":
        return _run_whisper(path)
    if mode not in SUPPORTED_TRANSCRIPTION_MODELS:
        raise ValueError(f"Modelo de transcrição não suportado: {mode}")
    return _run_granite(path, mode)


async def transcribe_video(video_path: str, transcription_model: Optional[str] = None) -> str:
    mode = transcription_model or DEFAULT_TRANSCRIPTION_MODEL
    allowed_directory = os.path.abspath(os.path.join(data_dir, "entrada"))
    video_abs_path = os.path.abspath(video_path)
    if os.path.commonpath([video_abs_path, allowed_directory]) != allowed_directory:
        return f"Error: Security Error: Path '{video_path}' is outside the allowed directory."
    if not os.path.exists(video_abs_path):
        return f"Error: Video file not found at {video_path}"

    stem = os.path.splitext(os.path.basename(video_abs_path))[0]
    cache_path = os.path.join(TRANSCRIPTION_CACHE_DIR, f"{stem}_{mode}_transcricao.txt")
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as file:
            return file.read()

    try:
        text = await asyncio.to_thread(_run_transcription, video_abs_path, mode)
        if not text.strip():
            raise RuntimeError("O modelo retornou uma transcrição vazia.")
        with open(cache_path, "w", encoding="utf-8") as file:
            file.write(text)
        return text
    except Exception as exc:
        return f"Error: Falha na transcrição com {mode}: {exc}"
