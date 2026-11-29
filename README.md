# YT-Descargar

[![Releases de GitHub](https://img.shields.io/github/v/release/rafaeln0h/YT-Descargar)](https://github.com/rafaeln0h/YT-Descargar/releases/latest)
[![Pruebas](https://github.com/rafaeln0h/YT-Descargar/actions/workflows/tests.yml/badge.svg)](https://github.com/rafaeln0h/YT-Descargar/actions/workflows/tests.yml)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-2d3436)](LICENSE)

YT-Descargar es una aplicación gratuita y de código abierto que abre en tu
navegador. Permite descargar, organizar y reproducir en tu computadora audio y
video autorizado de YouTube y YouTube Music.

> Usa contenido propio, de dominio público, con una licencia que permita la
> descarga o para el que tengas permiso. Consulta [Uso legal](docs/LEGAL.md).

## Descargar y abrir en Windows

Puedes seguir estos pasos sin conocer programación ni instalar Git.

1. Elige qué versión descargar.
   - **Para seguir esta guía**, abre la pestaña **Code** del repositorio y
     selecciona la rama donde estás leyendo este README. Pulsa el botón verde
     **Code** y elige **Download ZIP**.
   - **Para usar la versión estable**, abre [Releases](https://github.com/rafaeln0h/YT-Descargar/releases/latest).
     En **Assets**, descarga el archivo **YT-Descargar-v…zip**.
2. Si aún no tienes Python, instala [Python para Windows](https://www.python.org/downloads/windows/),
   versión **3.11 o posterior**. Si el instalador muestra **Add python.exe to PATH**,
   marca esa casilla y elige **Install Now**.
3. Ve a **Descargas** en el Explorador de archivos. Haz clic derecho en el ZIP,
   pulsa **Extraer todo** y elige una carpeta donde quieras conservar la aplicación.
4. Abre la carpeta extraída hasta ver **start.bat**. Haz doble clic en ese archivo.
   El primer arranque usa Internet para preparar la aplicación. Mantén abierta la
   ventana negra mientras uses YT-Descargar.
5. El navegador debería abrirse solo. Si no lo hace, copia en su barra de
   direcciones la dirección que aparece junto a **URL local** en la ventana
   negra. Normalmente es `http://127.0.0.1:5000`. Si la pestaña abrió antes de
   que la aplicación estuviera lista, espera unos segundos y recárgala.

La versión de **Releases** puede mostrar una interfaz anterior a estas capturas.
La [guía ilustrada](docs/GUIA_DE_USO.md#instalar-en-windows) explica cómo verificar el ZIP,
encontrar la carpeta que guarda los archivos y resolver problemas de arranque.

## Primera descarga

1. Copia el enlace del video, canción o lista que puedes descargar.
2. En **Descargar**, pega el enlace y pulsa **Detectar**.
3. Elige **MP3** si quieres audio o **MP4** si quieres video. Si aparece una lista,
   marca los elementos que quieres guardar.
4. Pulsa **Descargar ahora**. En **Actividad** puedes seguir el progreso y abrir
   la carpeta desde el historial.
5. En **Biblioteca**, pulsa una canción o un video para reproducirlo. Si acabas de
   copiar o descargar archivos y aún no aparecen, pulsa **Reescanear carpeta**.

![Pantalla Descargar con el campo de enlace y los formatos disponibles](docs/assets/screenshots/descargas.png)

## Guía de las pantallas

| Pantalla | Qué puedes hacer |
| --- | --- |
| [Descargar](docs/GUIA_DE_USO.md#descargar) | Detectar videos, canciones, playlists, álbumes, artistas y canales. Elegir formato, seleccionar pistas y enviar varios enlaces a la cola. |
| [Explorar](docs/GUIA_DE_USO.md#explorar) | Buscar en YouTube Music, ver tendencias y novedades o consultar canciones relacionadas. |
| [Actividad](docs/GUIA_DE_USO.md#actividad) | Iniciar la cola, ver el progreso, reintentar fallos, validar archivos y abrir las carpetas de descargas terminadas. |
| [Biblioteca y reproductor](docs/GUIA_DE_USO.md#biblioteca-y-reproductor) | Buscar y reproducir tus archivos locales por artista, álbum, playlist, canción o video. Ver letras cuando estén disponibles. |
| [Ajustes](docs/GUIA_DE_USO.md#ajustes) | Cambiar la carpeta y los formatos, configurar etiquetas, comprobar el motor de descarga y reparar la biblioteca. |

## Linux y macOS

Instala **Python 3.11 o posterior** y asegúrate de que `ffmpeg` y `ffprobe` se
puedan ejecutar desde la terminal. Descarga y extrae el ZIP, abre una terminal en
la carpeta que contiene `app_playlist.py` y ejecuta:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app_playlist.py
```

Abre `http://127.0.0.1:5000` en el navegador. Mantén abierta la terminal mientras
uses la aplicación. [Dependencias y diagnóstico](docs/DEPENDENCIES_AND_APIS.md)

## Desarrollo

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
python -m compileall app_playlist.py setup_ffmpeg.py ymd
ruff check app_playlist.py setup_ffmpeg.py ymd tests
```

- [Arquitectura](docs/ARCHITECTURE.md) y [API local](docs/API.md).
- [Etiquetas y letras](docs/TAGS.md), [reproductor](docs/LIBRARY_PLAYER.md) y [enlaces de artista y discografía](docs/YOUTUBE_MUSIC_LINKS.md).
- [Dependencias, APIs y privacidad](docs/DEPENDENCIES_AND_APIS.md), [fuentes y atribuciones](docs/SOURCES.md) y [solución de problemas](docs/TROUBLESHOOTING.md).
- [Historial de cambios](CHANGELOG.md), [notas de publicación](https://github.com/rafaeln0h/YT-Descargar/releases), [proceso de publicación](docs/RELEASE_PROCESS.md) y [planes del proyecto](docs/ROADMAP.md).
- [Contribuir](CONTRIBUTING.md), [comunidad y solicitudes](docs/COMMUNITY.md), [gobernanza](GOVERNANCE.md) y [seguridad](SECURITY.md).
