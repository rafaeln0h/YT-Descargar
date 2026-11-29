import hashlib
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

FFMPEG_DIR = Path(__file__).parent / 'ffmpeg_portable'
FFMPEG_BIN = FFMPEG_DIR / 'bin' / 'ffmpeg.exe'
FFPROBE_BIN = FFMPEG_DIR / 'bin' / 'ffprobe.exe'
RELEASE_URL = 'https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/download/latest'
ARCHIVE_NAME = 'ffmpeg-n9.1-latest-win64-gpl-9.1.zip'
EXECUTABLE_NAMES = ('ffmpeg.exe', 'ffprobe.exe')


def check_ffmpeg():
    """Devuelve el directorio de una pareja FFmpeg/ffprobe válida."""
    if FFMPEG_BIN.is_file() and FFPROBE_BIN.is_file():
        return str(FFMPEG_BIN.parent)
    ffmpeg = shutil.which('ffmpeg')
    ffprobe = shutil.which('ffprobe')
    if ffmpeg and ffprobe:
        return str(Path(ffmpeg).resolve().parent)
    return None


def _safe_extract(zip_ref, destination, members=None):
    """Extrae sin permitir rutas absolutas o traversal dentro del ZIP."""
    destination = Path(destination).resolve()
    selected = zip_ref.infolist() if members is None else members
    for member in selected:
        target = (destination / member.filename).resolve()
        try:
            target.relative_to(destination)
        except ValueError as exc:
            raise ValueError(f"Entrada ZIP insegura: {member.filename}") from exc
    zip_ref.extractall(destination, selected)


def _published_checksum():
    with urllib.request.urlopen(f'{RELEASE_URL}/checksums.sha256', timeout=30) as response:
        checksums = response.read(65536).decode('ascii')
    matches = []
    for line in checksums.splitlines():
        checksum, separator, filename = line.partition(' ')
        if separator and filename.lstrip().removeprefix('*') == ARCHIVE_NAME:
            matches.append(checksum)
    if len(matches) != 1 or not re.fullmatch(r'[0-9a-fA-F]{64}', matches[0]):
        raise ValueError(f"No se encontró un SHA-256 válido para {ARCHIVE_NAME}")
    return matches[0].lower()


def _stage_pair(zip_path, staging_dir):
    binaries = staging_dir / 'bin'
    with zipfile.ZipFile(zip_path) as archive:
        members = [
            info for info in archive.infolist()
            if not info.is_dir()
            and PurePosixPath(info.filename).parent.name == 'bin'
            and PurePosixPath(info.filename).name in EXECUTABLE_NAMES
            and info.file_size > 0
        ]
        if sorted(PurePosixPath(info.filename).name for info in members) != sorted(EXECUTABLE_NAMES):
            raise ValueError("El ZIP debe contener una sola copia de ffmpeg.exe y ffprobe.exe")
        if len({PurePosixPath(info.filename).parent for info in members}) != 1:
            raise ValueError("FFmpeg y ffprobe deben estar en la misma carpeta del ZIP")
        extraction_dir = staging_dir / 'extracted'
        _safe_extract(archive, extraction_dir, members)
        binaries.mkdir()
        for member in members:
            (extraction_dir / member.filename).replace(binaries / PurePosixPath(member.filename).name)
    return binaries


def _commit_pair(staged_binaries):
    destination = FFMPEG_BIN.parent
    if not destination.exists():
        staged_binaries.rename(destination)
        return

    targets = (FFMPEG_BIN, FFPROBE_BIN)
    existing = [target for target in targets if target.is_file()]
    if len(existing) == len(targets):
        return

    # Aparta una instalación incompleta para que el arranque nunca detecte
    # una combinación de dos compilaciones distintas.
    previous = []
    installed = []
    try:
        for target in existing:
            backup = staged_binaries.parent / f'previous-{target.name}'
            target.replace(backup)
            previous.append((backup, target))
        for target in targets:
            (staged_binaries / target.name).replace(target)
            installed.append(target)
    except OSError:
        for target in installed:
            target.unlink(missing_ok=True)
        for backup, target in previous:
            backup.replace(target)
        raise


def _install_pair(staged_binaries):
    if sys.platform == 'win32':
        import msvcrt

        # Windows libera el bloqueo también si se interrumpe el proceso.
        with (FFMPEG_DIR / 'install.lock').open('a+b') as lock:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            _commit_pair(staged_binaries)
    else:
        _commit_pair(staged_binaries)


def download_ffmpeg():
    """Descarga y verifica FFmpeg portable para Windows."""
    if check_ffmpeg():
        return True
    if os.name != 'nt':
        print("[AVISO] La descarga automática de FFmpeg sólo está disponible en Windows.")
        print("[TIP] Instala ffmpeg y ffprobe con el gestor de paquetes de tu sistema.")
        return False
    print("[SETUP] Descargando FFmpeg portable 9.1 (aprox. 200 MB)...")
    print("[SETUP] Esto puede tomar varios minutos...")

    try:
        FFMPEG_DIR.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='download-', dir=FFMPEG_DIR) as directory:
            staging_dir = Path(directory)
            zip_path = staging_dir / ARCHIVE_NAME
            expected_checksum = _published_checksum()
            with urllib.request.urlopen(f'{RELEASE_URL}/{ARCHIVE_NAME}', timeout=60) as response:
                with zip_path.open('wb') as archive:
                    shutil.copyfileobj(response, archive)
            with zip_path.open('rb') as archive:
                actual_checksum = hashlib.file_digest(archive, 'sha256').hexdigest()
            if actual_checksum != expected_checksum:
                raise ValueError("El SHA-256 del ZIP de FFmpeg no coincide con el publicado")

            print("[OK] Descarga verificada. Preparando FFmpeg y ffprobe...")
            _install_pair(_stage_pair(zip_path, staging_dir))
        print("[OK] FFmpeg instalado")
        return bool(check_ffmpeg())
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"[ERROR] {exc}")
        return False


def setup_ffmpeg_path():
    """Configura la ruta de FFmpeg portable."""
    bin_path = str(FFMPEG_BIN.parent)
    entries = os.environ.get('PATH', '').split(os.pathsep)
    if bin_path not in entries:
        os.environ['PATH'] = os.pathsep.join([bin_path, *filter(None, entries)])
    return bin_path


def ensure_ffmpeg():
    """Asegura que FFmpeg esté disponible."""
    print("\n[SETUP] Verificando FFmpeg...")
    detected = check_ffmpeg()
    if detected:
        print("[OK] FFmpeg ya está instalado")
        if Path(detected).resolve() == FFMPEG_BIN.parent.resolve():
            setup_ffmpeg_path()
        return detected

    print("[AVISO] FFmpeg no encontrado")
    if download_ffmpeg():
        detected = check_ffmpeg()
        if detected:
            setup_ffmpeg_path()
        print(f"[OK] FFmpeg configurado en: {detected}")
        return detected

    print("[ERROR] No se pudo instalar FFmpeg")
    print("Intenta ejecutar: python setup_ffmpeg.py")
    return None


if __name__ == '__main__':
    bin_path = ensure_ffmpeg()
    sys.exit(0 if bin_path else 1)
