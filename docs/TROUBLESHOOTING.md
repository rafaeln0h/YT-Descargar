# Diagnóstico de fallos

Para instalar y abrir YT-Descargar por primera vez, sigue la [guía de uso](GUIA_DE_USO.md#instalar-en-windows).

## La detección o descarga dejó de funcionar

1. En Windows, vuelve a abrir **start.bat** para que busque actualizaciones
   de las dependencias. Si usas instalación manual, ejecuta
   `python -m pip install -U -r requirements.txt` en el entorno de la aplicación.
2. Abre **Ajustes > Sistema > Diagnóstico del motor** y consulta el estado de
   `yt-dlp-ejs`, el runtime de JavaScript y FFmpeg.
3. En **Actividad > Registro de descargas** puedes ver mensajes de la sesión.
   Para más detalle, revisa `logs/ymd.log` o abre `/api/system/logs?limit=300`
   en la dirección local de la aplicación.
4. Si una descarga autorizada requiere sesión, configura navegador y perfil
   en **Ajustes > Descargas**.

No publiques cookies ni el contenido completo de perfiles del navegador.

## YouTube responde 403, 429 o pide inicio de sesión

- Reduce fragmentos concurrentes y añade intervalo entre solicitudes.
- Evita reintentos agresivos.
- Actualiza yt-dlp.
- Usa cookies solo desde un perfil que controles.
- Algunos formatos requieren un runtime JavaScript moderno; revisa el log de
  yt-dlp antes de cambiar clientes a ciegas.
- Conserva el cliente de YouTube en `auto`. No fuerces `web_music` sin un proveedor
  de PO Token: yt-dlp omitirá formatos afectados y puede recibir HTTP 403.
- Los PO Tokens manuales vinculados a un video no son una solución permanente.
  Si el modo automático continúa fallando, evalúa un proveedor recomendado por
  yt-dlp como plugin opcional y revisa primero su código y requisitos.

## “320 kbps” suena igual o peor

La fuente puede ser AAC/Opus de menor bitrate. La transcodificación no aumenta
la información. Prueba M4A u OPUS para evitar conversiones adicionales.

## El minirreproductor no muestra archivos

- Revisa **Carpeta de descargas** en **Ajustes > General**.
- Pulsa **Reescanear carpeta** en **Biblioteca**.
- Confirma que la extensión esté soportada.
- La biblioteca no sale de la raíz configurada por diseño.

## Etiquetas faltantes

- WAV tiene compatibilidad desigual entre reproductores.
- Un valor detectado tiene prioridad sobre los defaults.
- MusicBrainz, Cover Art Archive o Deezer pueden fallar temporalmente; la
  descarga continúa y el fallo queda en el log.
