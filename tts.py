#!/usr/bin/env python3
"""
Convert a PDF or text file to an audio file using the Mistral Voxtral TTS API.

Usage:
    python3 tts.py input.pdf output.mp3 --voice-ref reference.mp3
    python3 tts.py input.pdf output.mp3 --voice-id <id>
    python3 tts.py input.txt output.mp3 --voice-id <id>
    python3 tts.py --list-voices

The API key is read from MISTRAL_API_KEY env var or ~/.bashrc automatically.
"""

import argparse
import base64
import os
import re
import struct
import sys
import time
from pathlib import Path

# Ensure the user-local site-packages is on the path (needed on some systems)
_local_site = Path.home() / ".local/lib/python3.11/site-packages"
if str(_local_site) not in sys.path:
    sys.path.insert(0, str(_local_site))

from mistralai.client import Mistral


def load_api_key() -> str:
    key = os.getenv("MISTRAL_API_KEY")
    if key:
        return key
    bashrc = Path.home() / ".bashrc"
    if bashrc.exists():
        match = re.search(r'export\s+MISTRAL_API_KEY=["\']?([^"\'\s]+)["\']?', bashrc.read_text())
        if match:
            return match.group(1)
    print("Error: MISTRAL_API_KEY not found in environment or ~/.bashrc", file=sys.stderr)
    sys.exit(1)


def extract_text_from_pdf(pdf_path: Path) -> str:
    import pypdf
    reader = pypdf.PdfReader(pdf_path)
    parts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            parts.append(text)
    return "\n".join(parts)


def extract_text(file_path: Path) -> str:
    if file_path.suffix.lower() == ".pdf":
        return extract_text_from_pdf(file_path)
    return file_path.read_text(encoding="utf-8")


def clean_text(text: str) -> str:
    text = re.sub(r'\[[\d,\s]+\]', '', text)          # citation brackets [1,2]
    text = re.sub(r'Figure\s+\d+[\.:]\s*', '', text)  # Figure 1.
    text = re.sub(r'\n{3,}', '\n\n', text)             # collapse excessive newlines
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)       # fix hyphenated line breaks
    text = re.sub(r'\n(?=[a-z])', ' ', text)            # join soft-wrapped lines
    return text.strip()


def chunk_text(text: str, max_words: int = 250) -> list[str]:
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    chunks = []
    current: list[str] = []
    count = 0
    for sentence in sentences:
        words = sentence.split()
        if not words:
            continue
        if len(words) > max_words:
            if current:
                chunks.append(" ".join(current))
                current, count = [], 0
            for i in range(0, len(words), max_words):
                chunks.append(" ".join(words[i : i + max_words]))
            continue
        if count + len(words) > max_words and current:
            chunks.append(" ".join(current))
            current, count = [], 0
        current.append(sentence)
        count += len(words)
    if current:
        chunks.append(" ".join(current))
    return [c for c in chunks if c.strip()]


def get_voice_id(client: Mistral, voice_id: str | None, voice_ref: Path | None) -> str:
    if voice_id:
        return voice_id
    if voice_ref:
        print(f"Creating voice from {voice_ref.name} ...")
        sample_b64 = base64.b64encode(voice_ref.read_bytes()).decode()
        voice = client.audio.voices.create(
            name=f"tts-{int(time.time())}",
            sample_audio=sample_b64,
            sample_filename=voice_ref.name,
            languages=["en"],
        )
        print(f"Created voice ID: {voice.id}")
        return voice.id
    print("Error: provide --voice-id <id> or --voice-ref <audio_file>", file=sys.stderr)
    print("       Use --list-voices to see your saved voices.", file=sys.stderr)
    sys.exit(1)


def concatenate_wav(parts: list[bytes]) -> bytes:
    data_sections = []
    header = None
    for chunk in parts:
        data_offset = chunk.find(b'data')
        if data_offset == -1:
            data_sections.append(chunk)
            continue
        if header is None:
            header = chunk[:data_offset + 8]
        data_size = struct.unpack_from('<I', chunk, data_offset + 4)[0]
        data_sections.append(chunk[data_offset + 8 : data_offset + 8 + data_size])
    if header is None:
        return b"".join(parts)
    combined_data = b"".join(data_sections)
    header = bytearray(header)
    header[4:8] = struct.pack('<I', 36 + len(combined_data))
    data_marker_pos = bytes(header).find(b'data')
    header[data_marker_pos + 4 : data_marker_pos + 8] = struct.pack('<I', len(combined_data))
    return bytes(header) + combined_data


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF/text to audio with Mistral Voxtral TTS"
    )
    parser.add_argument("input", type=Path, nargs="?", help="Input PDF or text file")
    parser.add_argument("output", type=Path, nargs="?", help="Output audio file")
    parser.add_argument("--voice-id", help="Saved Mistral voice ID")
    parser.add_argument("--voice-ref", type=Path, help="Reference audio for voice cloning (3-25s)")
    parser.add_argument(
        "--format", default="mp3", choices=["mp3", "wav", "flac", "opus"],
        help="Output audio format (default: mp3)"
    )
    parser.add_argument("--max-words", type=int, default=250, help="Words per TTS chunk (default: 250)")
    parser.add_argument("--list-voices", action="store_true", help="List saved voices and exit")
    args = parser.parse_args()

    client = Mistral(api_key=load_api_key())

    if args.list_voices:
        all_voices = []
        offset = 0
        limit = 100
        while True:
            resp = client.audio.voices.list(limit=limit, offset=offset)
            all_voices.extend(resp.items)
            if len(all_voices) >= resp.total:
                break
            offset += limit
        if not all_voices:
            print("No voices found.")
        else:
            print(f"{'ID':<40} {'Name':<30} Languages")
            print("-" * 80)
            for v in all_voices:
                langs = ", ".join(getattr(v, "languages", []) or [])
                print(f"{v.id:<40} {v.name:<30} {langs}")
        return

    if not args.input or not args.output:
        parser.error("input and output are required unless using --list-voices")

    print(f"Reading {args.input} ...")
    text = extract_text(args.input)
    text = clean_text(text)
    print(f"  {len(text.split())} words extracted")

    chunks = chunk_text(text, max_words=args.max_words)
    print(f"  {len(chunks)} chunks to synthesize")

    voice_id = get_voice_id(client, args.voice_id, args.voice_ref)

    # Cache directory: one file per chunk, named by index
    cache_dir = args.output.with_suffix(f".parts")
    cache_dir.mkdir(exist_ok=True)

    audio_parts: list[bytes] = []
    for i, chunk in enumerate(chunks, 1):
        cache_file = cache_dir / f"{i:04d}.{args.format}"
        if cache_file.exists():
            print(f"  Chunk {i:>3}/{len(chunks)}  (cached)")
            audio_parts.append(cache_file.read_bytes())
            continue
        print(f"  Chunk {i:>3}/{len(chunks)}  ({len(chunk.split())} words) ...", end=" ", flush=True)
        response = client.audio.speech.complete(
            model="voxtral-mini-tts-2603",
            input=chunk,
            voice_id=voice_id,
            response_format=args.format,
        )
        data = base64.b64decode(response.audio_data)
        cache_file.write_bytes(data)
        audio_parts.append(data)
        print("ok")

    print(f"Saving {args.output} ...")
    if args.format == "wav":
        audio_bytes = concatenate_wav(audio_parts)
    else:
        audio_bytes = b"".join(audio_parts)

    args.output.write_bytes(audio_bytes)
    # Clean up cache only after successful save
    for f in cache_dir.iterdir():
        f.unlink()
    cache_dir.rmdir()
    print(f"Done: {args.output}  ({args.output.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
