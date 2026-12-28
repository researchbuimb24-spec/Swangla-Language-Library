"""WAV and FLAC audio inspection and metadata extraction using Python stdlib."""

from __future__ import annotations

import hashlib
import struct
import wave
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

SUPPORTED_AUDIO_FORMATS = frozenset({".wav", ".flac"})


class AudioError(ValueError):
    """Raised when an audio file is missing, unsupported, or malformed."""


@dataclass
class AudioMetadata:
    """Technical metadata for a WAV or FLAC recording."""

    path: str
    format: str
    file_size_bytes: int
    sample_rate_hz: int
    channels: int
    bits_per_sample: int
    total_frames: int
    duration_sec: float
    sha256: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _inspect_wav(path: Path) -> tuple[int, int, int, int]:
    try:
        with wave.open(str(path), "rb") as wf:
            return (
                wf.getframerate(),
                wf.getnchannels(),
                wf.getsampwidth() * 8,
                wf.getnframes(),
            )
    except wave.Error as exc:
        raise AudioError(f"Invalid WAV file '{path}': {exc}") from exc


def _inspect_flac(path: Path) -> tuple[int, int, int, int]:
    """Parse the FLAC STREAMINFO metadata block directly from binary header."""
    with path.open("rb") as fh:
        magic = fh.read(4)
        if magic != b"fLaC":
            raise AudioError(f"Invalid FLAC header in '{path}' (missing fLaC magic).")
        header = fh.read(4)
        if len(header) < 4:
            raise AudioError(f"Truncated FLAC metadata header in '{path}'.")
        block_type = header[0] & 0x7F
        length = int.from_bytes(header[1:4], "big")
        if block_type != 0 or length < 34:
            raise AudioError(f"Missing/invalid FLAC STREAMINFO block in '{path}'.")
        info = fh.read(34)
        if len(info) < 34:
            raise AudioError(f"Truncated FLAC STREAMINFO block in '{path}'.")
        # Bytes 10..17 contain sample rate (20b), channels-1 (3b), bps-1 (5b), total samples (36b)
        packed = struct.unpack(">Q", info[10:18])[0]
        sample_rate = (packed >> 44) & 0xFFFFF
        channels = ((packed >> 41) & 0x7) + 1
        bits_per_sample = ((packed >> 36) & 0x1F) + 1
        total_samples = packed & 0xFFFFFFFFF
        if sample_rate == 0:
            raise AudioError(f"Invalid sample rate 0 in FLAC '{path}'.")
        return sample_rate, channels, bits_per_sample, total_samples


class AudioManager:
    """Validates and extracts technical metadata from WAV and FLAC files."""

    def inspect(self, audio_path: Path | str) -> AudioMetadata:
        path = Path(audio_path)
        if not path.exists():
            raise AudioError(f"Audio file does not exist: {path}")
        ext = path.suffix.lower()
        if ext not in SUPPORTED_AUDIO_FORMATS:
            raise AudioError(
                f"Unsupported audio format '{ext}'. Supported: {sorted(SUPPORTED_AUDIO_FORMATS)}."
            )
        sr, ch, bps, frames = _inspect_wav(path) if ext == ".wav" else _inspect_flac(path)
        duration = round(frames / sr, 4) if sr > 0 else 0.0
        return AudioMetadata(
            path=str(path),
            format=ext.lstrip("."),
            file_size_bytes=path.stat().st_size,
            sample_rate_hz=sr,
            channels=ch,
            bits_per_sample=bps,
            total_frames=frames,
            duration_sec=duration,
            sha256=_sha256_file(path),
        )
