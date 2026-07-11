from pathlib import Path
import asyncio
import importlib

module = importlib.import_module(
    "app.create.subagents.transcription.tools.transcribe_video"
)


def test_supported_models_expose_both_granite_variants():
    assert "granite" in module.SUPPORTED_TRANSCRIPTION_MODELS
    assert "granite-plus-speakers" in module.SUPPORTED_TRANSCRIPTION_MODELS
    assert "granite-plus-timestamps" in module.SUPPORTED_TRANSCRIPTION_MODELS


def test_formats_plus_speaker_labels_in_portuguese():
    raw = "[Speaker 1]: bom dia [Speaker 2]: tudo bem"
    assert module._format_plus_output(raw, "granite-plus-speakers") == (
        "Falante 1: bom dia\nFalante 2: tudo bem"
    )


def test_unwraps_plus_timestamps_after_ten_seconds():
    raw = "ola [T:950] mundo [T:20]"
    assert module._format_plus_output(raw, "granite-plus-timestamps") == (
        "ola [9.50s] mundo [10.20s]"
    )


def test_cache_is_isolated_per_model(tmp_path, monkeypatch):
    allowed = Path(module.data_dir) / "entrada"
    allowed.mkdir(parents=True, exist_ok=True)
    audio = allowed / "unit-model-cache.wav"
    audio.write_bytes(b"placeholder")
    calls = []

    def fake_transcription(path, mode):
        calls.append(mode)
        return f"texto {mode}"

    monkeypatch.setattr(module, "TRANSCRIPTION_CACHE_DIR", str(tmp_path))
    monkeypatch.setattr(module, "_run_transcription", fake_transcription)

    assert asyncio.run(module.transcribe_video(str(audio), "granite")) == "texto granite"
    assert asyncio.run(module.transcribe_video(str(audio), "granite-plus-speakers")) == "texto granite-plus-speakers"
    assert calls == ["granite", "granite-plus-speakers"]
