import asyncio
import os

from faster_whisper import WhisperModel


current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../../../../"))
data_dir = os.path.join(project_root, "data")
TRANSCRIPTION_CACHE_DIR = os.path.join(data_dir, "saida", "txt")
os.makedirs(TRANSCRIPTION_CACHE_DIR, exist_ok=True)


def _run_transcription(path: str) -> str:
    model_name = os.getenv("AIDO_WHISPER_MODEL", "small")
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(path, beam_size=5, language="pt")
    return "".join(segment.text for segment in segments).strip()


async def transcribe_video(video_path: str) -> str:
    """Transcribe local audio with Faster Whisper Small."""
    allowed_directory = os.path.abspath(os.path.join(data_dir, "entrada"))
    video_abs_path = os.path.abspath(video_path)

    if os.path.commonpath([video_abs_path, allowed_directory]) != allowed_directory:
        return f"Error: Security Error: Path '{video_path}' is outside the allowed directory."
    if not os.path.exists(video_abs_path):
        return f"Error: Video file not found at {video_path}"

    stem = os.path.splitext(os.path.basename(video_abs_path))[0]
    cache_path = os.path.join(TRANSCRIPTION_CACHE_DIR, f"{stem}_faster-whisper_transcricao.txt")
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as file:
            return file.read()

    try:
        text = await asyncio.to_thread(_run_transcription, video_abs_path)
        if not text:
            raise RuntimeError("O Faster Whisper retornou uma transcrição vazia.")
        with open(cache_path, "w", encoding="utf-8") as file:
            file.write(text)
        return text
    except Exception as exc:
        return f"Error: Falha na transcrição com Faster Whisper: {exc}"
