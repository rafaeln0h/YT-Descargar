# FFmpeg portable

Si FFmpeg falta en Windows de 64 bits, el instalador descarga la compilación
GPL de la rama 9.1 de BtbN, compara el SHA-256 del ZIP con
`checksums.sha256` del mismo release y coloca `ffmpeg.exe` y `ffprobe.exe`
en `ffmpeg_portable/bin/`.

El arranque reutiliza una pareja ya instalada. Para actualizarla manualmente,
cierra YT-Descargar y sustituye ambos ejecutables por los de una misma
compilación. También puedes instalar FFmpeg y ffprobe en `PATH`.

Git excluye los ejecutables de esta carpeta. Puedes consultar
[las descargas de FFmpeg](https://ffmpeg.org/download.html) y
[los archivos publicados por BtbN](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/latest).
