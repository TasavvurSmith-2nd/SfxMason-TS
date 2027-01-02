"""Defensive ZIP staging for user-provided SFX collections."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import stat
import zipfile


AUDIO_EXTENSIONS = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}
SIDECAR_EXTENSIONS = {".txt", ".md", ".json", ".pdf", ".html", ".htm", ".csv", ".xml"}
SIDECAR_FILENAMES = {"license", "licenses", "copying", "notice", "attribution",
                     "readme", "credits", "copyright"}
DEFAULT_MAX_FILES = 500
DEFAULT_MAX_MEMBER_BYTES = 250 * 1024 * 1024
DEFAULT_MAX_TOTAL_BYTES = 1024 * 1024 * 1024
DEFAULT_MAX_COMPRESSION_RATIO = 200


@dataclass(frozen=True)
class ArchiveReport:
    extracted_files: tuple[str, ...]
    ignored_non_audio: tuple[str, ...]
    total_bytes: int
    extracted_sidecars: tuple[str, ...] = ()


def stage_audio_archive(archive_path: Path, destination: Path, *,
                        max_files: int = DEFAULT_MAX_FILES,
                        max_member_bytes: int = DEFAULT_MAX_MEMBER_BYTES,
                        max_total_bytes: int = DEFAULT_MAX_TOTAL_BYTES,
                        max_compression_ratio: int = DEFAULT_MAX_COMPRESSION_RATIO) -> ArchiveReport:
    """Extract supported audio members only; reject traversal, links and oversized archives."""
    archive = Path(archive_path).resolve(strict=True)
    root = Path(destination).resolve()
    if not archive.is_file() or not root.is_absolute():
        raise ValueError("archive must be a file and destination must be an absolute path")
    if min(max_files, max_member_bytes, max_total_bytes, max_compression_ratio) <= 0:
        raise ValueError("archive safety limits must be positive")
    root.mkdir(parents=True, exist_ok=True)
    extracted: list[str] = []
    sidecars: list[str] = []
    ignored: list[str] = []
    total = 0
    with zipfile.ZipFile(archive, "r") as bundle:
        members = bundle.infolist()
        if len(members) > max_files:
            raise ValueError("archive contains too many entries")
        planned: list[tuple[zipfile.ZipInfo, Path, bool]] = []
        for item in members:
            name = item.filename
            if "\\" in name:
                raise ValueError("archive member contains a backslash path")
            rel = PurePosixPath(name)
            if rel.is_absolute() or any(part in ("..", "") for part in rel.parts):
                raise ValueError("archive member path traversal rejected")
            mode = (item.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                raise ValueError("archive symbolic links are not allowed")
            if item.is_dir():
                continue
            if item.flag_bits & 0x1:
                raise ValueError("encrypted archive members are not supported")
            if item.file_size > max_member_bytes:
                raise ValueError("archive member exceeds size limit")
            total += item.file_size
            if total > max_total_bytes:
                raise ValueError("archive exceeds total uncompressed size limit")
            if item.file_size and (item.compress_size == 0 or item.file_size / item.compress_size > max_compression_ratio):
                raise ValueError("archive member compression ratio exceeds safety limit")
            suffix = rel.suffix.casefold()
            is_sidecar = suffix in SIDECAR_EXTENSIONS or rel.name.casefold() in SIDECAR_FILENAMES
            if suffix not in AUDIO_EXTENSIONS and not is_sidecar:
                ignored.append(name)
                continue
            relative_target = (Path("_metadata") / Path(*rel.parts)) if is_sidecar else Path(*rel.parts)
            target = (root / relative_target).resolve()
            try:
                target.relative_to(root)
            except ValueError as exc:
                raise ValueError("archive member escapes staging directory") from exc
            planned.append((item, target, is_sidecar))
        for item, target, is_sidecar in planned:
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                target.relative_to(root)
            except ValueError as exc:
                raise ValueError("staged path escapes destination") from exc
            with bundle.open(item, "r") as source, target.open("xb") as output:
                while True:
                    block = source.read(1024 * 1024)
                    if not block:
                        break
                    output.write(block)
            if is_sidecar:
                sidecars.append(str(target))
            else:
                extracted.append(str(target))
    return ArchiveReport(tuple(extracted), tuple(ignored), total, tuple(sidecars))
