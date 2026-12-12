"""
Track source: a folder of your own audio files.

Drop .mp3 / .wav / .m4a / .flac files into music/ (or set MUSIC_DIR).
Each run picks the next file that has not been posted yet and records it
in archive.txt. When every file has been posted, the one posted longest ago
is reused (set RECYCLE_TRACKS=false to stop instead).

Only upload music you own or have the rights to post.
"""

import logging
import os
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

MUSIC_DIR = os.getenv("MUSIC_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "music"))
ARCHIVE_FILE = os.getenv("ARCHIVE_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "archive.txt"))
AUDIO_EXTS = (".mp3", ".wav", ".m4a", ".flac", ".ogg")


def list_tracks(music_dir: Optional[str] = None) -> List[Dict]:
    """Return audio files in the music folder, sorted by name.
    Each track: {"id": filename, "title": name without extension, "path": full path}."""
    folder = music_dir or MUSIC_DIR
    if not os.path.isdir(folder):
        logger.error(f"Music folder not found: {folder}")
        return []
    tracks = []
    for name in sorted(os.listdir(folder)):
        if name.startswith(".") or not name.lower().endswith(AUDIO_EXTS):
            continue
        tracks.append({
            "id": name,
            "title": os.path.splitext(name)[0].replace("_", " ").strip(),
            "path": os.path.join(folder, name),
        })
    return tracks


def load_archive() -> List[str]:
    """Posted track ids, oldest first (a track can appear more than once)."""
    if not os.path.exists(ARCHIVE_FILE):
        return []
    with open(ARCHIVE_FILE) as f:
        return [line.strip() for line in f if line.strip()]


def save_to_archive(track_id: str) -> None:
    with open(ARCHIVE_FILE, "a") as f:
        f.write(track_id + "\n")


def _oldest_archived(tracks: List[Dict]) -> Optional[Dict]:
    """The track whose most recent post is the oldest."""
    archive = load_archive()
    last_seen = {tid: i for i, tid in enumerate(archive)}
    candidates = [t for t in tracks if t["id"] in last_seen]
    if not candidates:
        return None
    return min(candidates, key=lambda t: last_seen[t["id"]])


def pick_next_track(tracks: List[Dict]) -> Optional[Dict]:
    """Next unposted track; recycles the oldest-posted one when all are used."""
    posted = set(load_archive())
    for track in tracks:
        if track["id"] not in posted:
            return track
    if tracks and os.getenv("RECYCLE_TRACKS", "true").lower() in {"1", "true", "yes", "on"}:
        recycled = _oldest_archived(tracks)
        if recycled:
            logger.info(f"All tracks posted; reusing oldest: {recycled['id']}")
            return recycled
    logger.info("All tracks have been posted.")
    return None
