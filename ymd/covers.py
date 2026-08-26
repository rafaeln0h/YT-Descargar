"""High-quality square cover retrieval and cross-format embedding helpers."""

from __future__ import annotations

import base64
import io
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

import musicbrainzngs
import requests
from mutagen import File as MutagenFile
from mutagen.flac import FLAC, Picture
from mutagen.id3 import APIC, ID3, ID3NoHeaderError
from mutagen.mp4 import MP4, MP4Cover
from mutagen.wave import WAVE
from PIL import Image, ImageOps, UnidentifiedImageError

from .version import VERSION

ALLOWED_COVER_HOSTS = {
    "coverartarchive.org",
    "archive.org",
    "i.ytimg.com",
    "i9.ytimg.com",
    "lh3.googleusercontent.com",
    "yt3.googleusercontent.com",
    "cdn-images.dzcdn.net",
    "e-cdns-images.dzcdn.net",
}
MAX_DOWNLOAD_BYTES = 20 * 1024 * 1024

try:
    musicbrainzngs.set_useragent("YT-Descargar", VERSION)
except Exception:
    pass


def clean_artist(value: str) -> str:
    text = str(value or "").strip()
    return re.sub(r"\s+(oficial|official)(\s+channel)?\s*$", "", text, flags=re.I).strip()


def clean_album(value: str) -> str:
    text = str(value or "").strip()
    text = re.sub(r"^\s*\d{4}\s*-\s*", "", text)
    text = re.sub(r"^\s*(album|single|ep)\s*[-:|]\s*", "", text, flags=re.I)
    return text.strip()


def normalized_identity(value: str) -> str:
    text = unicodedata.normalize("NFKD", str(value or "").casefold())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def musicbrainz_release_matches(release: dict, artist: str, album: str) -> bool:
    """Accept only an exact normalized release and artist identity."""

    release_title = normalized_identity(release.get("title") or "")
    release_artist = normalized_identity(release.get("artist-credit-phrase") or "")
    wanted_title = normalized_identity(clean_album(album))
    wanted_artist = normalized_identity(clean_artist(artist))
    return bool(
        release_title
        and release_artist
        and release_title == wanted_title
        and release_artist == wanted_artist
    )


def _allowed_cover_url(url: str) -> bool:
    parsed = urlparse(str(url or ""))
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and any(
        host == allowed or host.endswith("." + allowed)
        for allowed in ALLOWED_COVER_HOSTS
    )


def normalize_cover_bytes(raw: bytes, *, max_size: int = 1600) -> tuple[bytes, int, int]:
    """Decode, orient, center-crop and encode a high-quality square JPEG."""

    if not raw or len(raw) > MAX_DOWNLOAD_BYTES:
        raise ValueError("Imagen de cover vacia o demasiado grande")
    try:
        with Image.open(io.BytesIO(raw)) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Respuesta de cover invalida") from exc

    width, height = image.size
    if width < 120 or height < 120:
        raise ValueError("Cover con resolucion insuficiente")
    side = min(width, height, max_size)
    if width != height or width > max_size:
        image = ImageOps.fit(
            image,
            (side, side),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=94, optimize=True, progressive=True)
    return buffer.getvalue(), image.width, image.height


def download_square_cover(
    url: str,
    *,
    timeout: int = 15,
    http_get=requests.get,
) -> tuple[bytes, int, int]:
    if not _allowed_cover_url(url):
        raise ValueError("Host de cover no permitido")
    response = http_get(
        url,
        timeout=timeout,
        stream=True,
        headers={"User-Agent": "YT-Descargar cover-fetcher"},
    )
    response.raise_for_status()
    final_url = str(getattr(response, "url", url) or url)
    if not _allowed_cover_url(final_url):
        raise ValueError("Redireccion de cover no permitida")
    content_type = str(response.headers.get("Content-Type") or "").lower()
    if content_type and not content_type.startswith("image/"):
        raise ValueError("La URL no devolvio una imagen")
    chunks: list[bytes] = []
    size = 0
    for chunk in response.iter_content(64 * 1024):
        if not chunk:
            continue
        size += len(chunk)
        if size > MAX_DOWNLOAD_BYTES:
            raise ValueError("Cover remoto demasiado grande")
        chunks.append(chunk)
    return normalize_cover_bytes(b"".join(chunks))


def _download_cover_candidate(
    url: str,
    source: str,
    *,
    http_get=requests.get,
) -> tuple[bytes, dict[str, str | int]] | None:
    try:
        cover_bytes, width, height = download_square_cover(url, http_get=http_get)
        return cover_bytes, {
            "cover_source": source,
            "cover_source_url": url,
            "cover_width": width,
            "cover_height": height,
        }
    except Exception:
        return None


def _deezer_cover_url(
    artist: str,
    album: str,
    *,
    http_get=requests.get,
) -> str:
    try:
        response = http_get(
            "https://api.deezer.com/search/album",
            params={"q": f'artist:"{artist}" album:"{album}"'},
            timeout=10,
        )
        response.raise_for_status()
        candidates = response.json().get("data") or []
        wanted_artist = normalized_identity(artist)
        wanted_album = normalized_identity(album)

        def match_score(item: dict) -> int:
            found_artist = normalized_identity((item.get("artist") or {}).get("name"))
            found_album = normalized_identity(item.get("title"))
            album_score = 3 if found_album == wanted_album else 1 if wanted_album in found_album else 0
            artist_score = 2 if found_artist == wanted_artist else 1 if wanted_artist in found_artist else 0
            return album_score + artist_score

        ranked = sorted(candidates, key=match_score, reverse=True)
        if not ranked or match_score(ranked[0]) < 4:
            return ""
        item = ranked[0]
        return item.get("cover_xl") or item.get("cover_big") or item.get("cover_medium") or ""
    except Exception:
        return ""


def resolve_cover_art(
    metadata: dict,
    *,
    http_get=requests.get,
    musicbrainz_search=musicbrainzngs.search_releases,
) -> tuple[bytes, dict[str, str | int]] | None:
    artist = clean_artist(metadata.get("album_artist") or metadata.get("artist") or "")
    album = clean_album(metadata.get("album") or "")
    collection_kind = str(metadata.get("collection_kind") or "")
    playlist_cover = str(metadata.get("playlist_cover_url") or "")
    track_thumbnail = str(metadata.get("thumbnail_url") or "")

    if collection_kind == "official_album":
        result = _download_cover_candidate(playlist_cover, "youtube_music_album", http_get=http_get)
        if result:
            return result

    release_id = str(metadata.get("musicbrainz_releaseid") or "")
    if release_id:
        result = _download_cover_candidate(
            f"https://coverartarchive.org/release/{release_id}/front",
            "cover_art_archive",
            http_get=http_get,
        )
        if result:
            return result

    if artist and album:
        try:
            search = musicbrainz_search(query=f'artist:"{artist}" release:"{album}"', limit=3)
            for release in search.get("release-list") or []:
                if not musicbrainz_release_matches(release, artist, album):
                    continue
                release_id = release.get("id")
                if not release_id:
                    continue
                result = _download_cover_candidate(
                    f"https://coverartarchive.org/release/{release_id}/front",
                    "cover_art_archive",
                    http_get=http_get,
                )
                if result:
                    return result
        except Exception:
            pass

        deezer_url = _deezer_cover_url(artist, album, http_get=http_get)
        result = _download_cover_candidate(deezer_url, "deezer_album", http_get=http_get)
        if result:
            return result

    result = _download_cover_candidate(playlist_cover, "youtube_music_playlist", http_get=http_get)
    if result:
        return result
    return _download_cover_candidate(track_thumbnail, "youtube_thumbnail_cropped", http_get=http_get)


def download_and_apply_cover(file_path: str | Path, metadata: dict) -> dict[str, str | int]:
    resolved = resolve_cover_art(metadata)
    if not resolved:
        return {}
    cover_bytes, cover_metadata = resolved
    write_cover(file_path, cover_bytes)
    return cover_metadata


def write_cover(file_path: str | Path, cover_bytes: bytes) -> None:
    """Replace the front cover in common audio containers."""

    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".mp3":
        try:
            tags = ID3(path)
        except ID3NoHeaderError:
            tags = ID3()
        tags.delall("APIC")
        tags.add(APIC(encoding=3, mime="image/jpeg", type=3, desc="Front Cover", data=cover_bytes))
        tags.save(path, v2_version=4)
        return

    if suffix in {".m4a", ".mp4"}:
        audio = MP4(path)
        audio["covr"] = [MP4Cover(cover_bytes, imageformat=MP4Cover.FORMAT_JPEG)]
        audio.save()
        return

    picture = Picture()
    picture.type = 3
    picture.mime = "image/jpeg"
    picture.desc = "Front Cover"
    picture.data = cover_bytes
    with Image.open(io.BytesIO(cover_bytes)) as image:
        picture.width, picture.height = image.size
        picture.depth = 24

    if suffix == ".flac":
        audio = FLAC(path)
        audio.clear_pictures()
        audio.add_picture(picture)
        audio.save()
        return

    if suffix in {".ogg", ".oga", ".opus"}:
        audio = MutagenFile(path)
        if audio is None:
            raise ValueError("Contenedor Ogg/Opus no reconocido")
        if audio.tags is None:
            audio.add_tags()
        audio["metadata_block_picture"] = [base64.b64encode(picture.write()).decode("ascii")]
        audio.save()
        return

    if suffix == ".wav":
        audio = WAVE(path)
        if audio.tags is None:
            audio.add_tags()
        audio.tags.delall("APIC")
        audio.tags.add(
            APIC(encoding=3, mime="image/jpeg", type=3, desc="Front Cover", data=cover_bytes)
        )
        audio.save()
        return

    raise ValueError(f"El formato {suffix or 'desconocido'} no admite covers")


def remove_cover(file_path: str | Path) -> None:
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".mp3":
        try:
            tags = ID3(path)
        except ID3NoHeaderError:
            return
        tags.delall("APIC")
        tags.save(path, v2_version=4)
        return

    if suffix in {".m4a", ".mp4"}:
        audio = MP4(path)
        audio.pop("covr", None)
        audio.save()
        return

    if suffix == ".flac":
        audio = FLAC(path)
        audio.clear_pictures()
        audio.save()
        return

    if suffix in {".ogg", ".oga", ".opus"}:
        audio = MutagenFile(path)
        if audio is None or audio.tags is None:
            return
        try:
            del audio["metadata_block_picture"]
        except KeyError:
            pass
        audio.save()
        return

    if suffix == ".wav":
        audio = WAVE(path)
        if audio.tags is None:
            return
        audio.tags.delall("APIC")
        audio.save()
