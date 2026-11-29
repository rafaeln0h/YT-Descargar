# Orquestación de agentes

Este proyecto debe evolucionar por cortes incrementales. La prioridad es no
romper la aplicación local actual mientras se extraen límites claros desde
`app_playlist.py`.

## Reglas de trabajo

- Antes de editar, revisar `git status --short` y preservar cambios locales.
- Mantener endpoints `/api/*` compatibles hasta que exista un contrato `/api/v1`.
- Añadir o ajustar pruebas antes de mover cola, historial, descarga o storage.
- No introducir descargas no autorizadas, DRM bypass, telemetría ni secretos.
- Validar cada corte con:

```powershell
python -m pytest
python -m compileall app_playlist.py setup_ffmpeg.py ymd
ruff check app_playlist.py setup_ffmpeg.py ymd tests
```

## Agentes

### `architect-backend-agent`

Define contratos y cortes de migración.

Rutas principales:

- `app_playlist.py`
- `ymd/routes.py`
- `docs/API.md`
- `docs/ARCHITECTURE.md`

Entregable esperado: diseño de API, lista de funciones a mover y pruebas de
compatibilidad requeridas.

### `jobs-storage-agent`

Encapsula cola, batch queue e historial antes de migrar a SQLite.

Rutas principales:

- `app_playlist.py`
- futuro `ymd/jobs.py`
- futuro `ymd/storage.py`
- `tests/test_app_playlist.py`

Primer corte recomendado: envolver `DOWNLOAD_QUEUE`, `BATCH_JOBS`, locks,
deduplicación y transiciones sin cambiar respuestas JSON.

Estado actual: `ymd/jobs.py` ya contiene helpers puros para estados activos,
deduplicación, firma/proyección pública de batch jobs y orden de cola. El
siguiente paso es mover gradualmente persistencia y locks sin cambiar los
endpoints actuales.

### `downloader-engine-agent`

Extrae la ejecución de descargas.

Rutas principales:

- `app_playlist.py`
- futuro `ymd/downloader.py`
- `ymd/metadata.py`
- `ymd/covers.py`
- `ymd/lyrics.py`

Debe preservar el comportamiento best-effort: una fuente externa caída no debe
destruir un archivo válido.

### `frontend-pwa-agent`

Separa JavaScript inline y mejora UI/PWA.

Rutas principales:

- `templates/index_playlist.html`
- `templates/settings.html`
- `static/js/app-shell.js`
- `static/js/mini-player.js`
- `static/css/workspace.css` y estilos de cada sección `*-workspace.css`
- `static/service-worker.js`

Validación adicional recomendada:

```powershell
node --check static/js/app-shell.js
npx --yes lighthouse http://127.0.0.1:5000 --only-categories=accessibility,pwa,best-practices --output=html --output-path=output/playwright/lighthouse.html
```

### `security-compliance-agent`

Revisa superficie local, proveedores externos y publicación.

Rutas principales:

- `SECURITY.md`
- `docs/LEGAL.md`
- `docs/DEPENDENCIES_AND_APIS.md`
- `ymd/library.py`
- `ymd/covers.py`
- `setup_ffmpeg.py`

Checklist mínimo: traversal, XSS, SSRF, ejecución de comandos, CORS, host/debug,
logs sin secretos y licencias de artefactos.

### `qa-release-agent`

Endurece pruebas, CI y publicación.

Rutas principales:

- `tests/`
- `.github/workflows/tests.yml`
- `.github/workflows/release.yml`
- `docs/RELEASE_PROCESS.md`

Debe mantener las mismas comprobaciones en CI y en publicación con pytest, compileall y Ruff.
