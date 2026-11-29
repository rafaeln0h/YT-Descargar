# Guía de uso de YT-Descargar

YT-Descargar se abre en tu navegador y guarda los archivos en una carpeta de
tu computadora. Puedes usarlo para descargar y reproducir contenido propio,
de dominio público o cuya descarga esté autorizada. [Uso legal](LEGAL.md)

Las capturas usan enlaces, nombres y archivos de ejemplo.

- [Instalar en Windows](#instalar-en-windows)
- [Descargar](#descargar)
- [Explorar](#explorar)
- [Actividad](#actividad)
- [Biblioteca y reproductor](#biblioteca-y-reproductor)
- [Ajustes](#ajustes)
- [Vista en ventanas estrechas](#vista-en-ventanas-estrechas)
- [Si algo falla](#si-algo-falla)

## Instalar en Windows

### 1. Descargar la aplicación

- **Para seguir esta guía**, abre la pestaña **Code** del repositorio y
  selecciona la rama donde estás leyendo esta guía. Pulsa el botón verde
  **Code** y elige **Download ZIP**.
- **Para usar la versión estable**, abre [Releases de YT-Descargar](https://github.com/rafaeln0h/YT-Descargar/releases/latest).
  En **Assets**, descarga el ZIP que empieza por **YT-Descargar-v**.
  Esta versión puede mostrar una interfaz anterior a las capturas.

<details>
<summary>Cómo comprobar el ZIP de Releases</summary>

1. En **Assets**, descarga también **SHA256SUMS.txt**. Ábrelo con el Bloc de notas.
   Contiene la huella del ZIP, una cadena de 64 letras y números.
2. En el Explorador de archivos, abre la carpeta que contiene el ZIP. Escribe
   `powershell` en la barra de direcciones del Explorador y pulsa **Enter**.
3. Copia lo siguiente en la ventana y pulsa **Enter**. Cambia
   `YT-Descargar-v0.013.zip` por el nombre del ZIP que descargaste.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\YT-Descargar-v0.013.zip'
```

4. Compara el valor de **Hash** con la huella publicada. Si es distinto,
   vuelve a descargar el ZIP oficial antes de extraerlo.

</details>

### 2. Instalar Python

1. Si ya tienes Python **3.11 o posterior**, ve al siguiente paso.
2. Abre [Python para Windows](https://www.python.org/downloads/windows/) y
   descarga un instalador para tu equipo.
3. Abre el instalador. Si aparece **Add python.exe to PATH** o **Add Python to PATH**,
   marca la casilla y continúa con **Install Now**. Esto permite que
   `start.bat` encuentre Python.

### 3. Extraer y ejecutar

1. Abre el Explorador de archivos y entra en **Descargas**.
2. Haz clic derecho sobre el ZIP, elige **Extraer todo** y pulsa **Extraer**.
   Puedes guardar la carpeta resultante en **Documentos**.
3. Entra en la carpeta extraída hasta ver **start.bat**. Si Windows oculta las
   extensiones, puede aparecer como **start**, de tipo **Archivo por lotes de Windows**.
4. Haz doble clic en el archivo. El primer arranque puede tardar unos minutos.
   El iniciador prepara los componentes de Python y configura FFmpeg, que se
   usa para procesar audio y video. Ten conexión a Internet durante el arranque.
5. Si el navegador no se abre, escribe en su barra de direcciones la dirección
   que aparece junto a **URL local**. Normalmente es `http://127.0.0.1:5000`.
   Si ese puerto está ocupado, usa el que indica la ventana.
   Si el navegador abrió antes de que la aplicación estuviera lista, espera
   unos segundos y recarga la pestaña.

### 4. Abrir de nuevo, cerrar o actualizar

- Para abrir la aplicación otro día, vuelve a hacer doble clic en **start.bat**.
- Deja abierta la ventana negra mientras usas la aplicación. Para cerrar el
  programa, espera a que terminen las descargas, pulsa **Ctrl + C** en esa
  ventana y confirma si Windows lo pide.
- Para actualizar, cierra la aplicación y extrae el ZIP nuevo en otra carpeta.
  Abre el **start.bat** de esa carpeta. Los archivos descargados siguen en la
  ubicación que elegiste. La configuración y el historial se guardan en tu
  perfil de Windows. La [guía de dependencias](DEPENDENCIES_AND_APIS.md) describe
  los componentes y servicios que usa el programa.

## Descargar

![Pantalla Descargar con el enlace y los formatos](assets/screenshots/descargas.png)

### Una canción, un video o una lista

1. En YouTube o YouTube Music, abre el contenido autorizado. Copia la dirección
   del navegador o usa **Compartir > Copiar enlace**.
2. En YT-Descargar, entra en **Descargar**. Pega el enlace con **Ctrl + V**
   o con **Pegar enlace**. Pulsa **Detectar**.
3. Revisa **Contenido detectado**. Si aparecen varios elementos, marca los que
   quieres guardar. En catálogos grandes puedes buscar por título, artista o
   álbum, cambiar entre lista, grupos y cuadrícula o elegir qué categorías mostrar.
4. Elige un perfil de **Formato de descarga**. Usa **MP3** si quieres audio para
   reproducir en distintos equipos, **M4A** si tu reproductor lo admite o
   **MP4 720p / 1080p** si quieres video.
5. Pulsa **Descargar ahora** o **Agregar a cola**. Para iniciar una cola pendiente,
   abre **Actividad** y pulsa **Iniciar cola**.

![Ficha de contenido detectado y opciones de descarga](assets/screenshots/contenido-detectado.png)

Puedes abrir **Personalizar formato y calidad** para elegir audio **MP3, M4A, FLAC, OPUS o
WAV** y video **MP4 o MKV**. La calidad depende del material de origen. Elegir
320 kbps o 1080p no añade detalle que el original no tenga.

### Selección y opciones de una descarga

- **Elegir el tipo de enlace manualmente** permite indicar si es una canción o
  video, playlist o canal cuando quieras cambiar la detección automática.
- Para playlists, álbumes, artistas y canales, los controles disponibles
  dependen del contenido encontrado. Puedes seleccionar todo o solo unas pistas,
  álbumes, sencillos, EP, playlists o elementos de una discografía.
- Puedes corregir artista y álbum cuando aparezcan sus campos. En **Etiquetas
  avanzadas de esta descarga** también puedes indicar datos como año, género,
  compositor, pista, disco o sello. Las etiquetas son datos guardados dentro del
  archivo para que otros reproductores también puedan leerlos. [Etiquetas y letras](TAGS.md)
- Puedes elegir cómo organizar sencillos y playlists, guardar subtítulos si
  existen o incorporarlos al video cuando el formato lo permite.
- Usa **Forzar redescarga** si ya eliminaste un archivo que sigue registrado
  como descargado. La opción de duplicados determina qué pasa si el archivo
  todavía existe en la carpeta.
- **Consultar datos públicos oficiales** es opcional. La consulta adicional
  necesita una clave de YouTube Data API y un enlace de video o canal con ID.
  [Dependencias, APIs y privacidad](DEPENDENCIES_AND_APIS.md)

![Selección de pistas y filtros para una playlist](assets/screenshots/seleccion-playlist.png)

### Varios enlaces

1. Abre **Agregar varios enlaces** y pega un enlace por línea.
2. Pulsa **Usar la primera URL** para revisar ese enlace o **Agregar todas a
   la cola** para preparar el lote con el formato elegido.
3. Abre **Actividad** e inicia la cola. Si una tarea requiere elegir pistas,
   usa la detección del enlace individual para decidir qué guardar.

![Formulario para preparar varios enlaces a la vez](assets/screenshots/enlaces-multiples.png)

## Explorar

![Búsqueda pública en la pestaña Explorar](assets/screenshots/explorar.png)

1. Escribe el nombre en **Qué quieres escuchar o ver**. Pueden aparecer
   sugerencias mientras escribes.
2. Elige **Canciones**, **Álbumes**, **Artistas**, **Playlists** o **Videos**.
   Pulsa **Buscar**. También puedes abrir **Tendencias** o **Novedades**.
3. Pulsa un resultado para pasar su enlace a **Descargar**. Ahí puedes
   revisarlo con **Detectar** antes de guardar contenido autorizado.
4. Si una canción muestra **Radio**, púlsalo para consultar canciones
   relacionadas en YouTube Music.

![Resultados de radio a partir de una canción](assets/screenshots/radio.png)

## Actividad

![Cola e historial de descargas en Actividad](assets/screenshots/actividad.png)

- **Cola de descargas** muestra tareas pendientes, en curso o con error. Pulsa
  **Iniciar cola** para procesar los pendientes. Según el estado, podrás cambiar
  el orden, quitar una tarea, pausarla, reanudarla, cancelarla o reintentarla.
- **Reintentar fallidos** vuelve a intentar tareas con error. **Limpiar
  pendientes** quita las tareas que esperan turno. **Actualizar** vuelve a
  consultar el estado.
- Cambiar de pestaña dentro de YT-Descargar permite seguir la descarga en
  segundo plano. La cola por lotes se guarda para recuperar tareas tras
  reiniciar. Mantén abierto el programa mientras descarga.
- **Activar avisos** pide permiso al navegador para mostrar notificaciones.
  **Registro de descargas** muestra mensajes de la sesión para localizar errores.

En **Historial**, abre la carpeta de una descarga terminada con **Abrir
carpeta**. Pulsa **Validar archivos** para comprobar si siguen disponibles o
**Reintentar** cuando la entrada lo permita.

## Biblioteca y reproductor

![Biblioteca local y sus categorías](assets/screenshots/biblioteca.png)

1. Entra en **Biblioteca**. La ruta que aparece bajo el título es la carpeta
   que examina el programa. La ubicación inicial es `Music\YouTube` dentro
   de tu carpeta de usuario de Windows. El Explorador puede mostrar
   **Música** como nombre de esa carpeta.
2. Usa **Buscar** o navega por **Inicio**, **Artistas**, **Álbumes**,
   **Playlists**, **Canciones** y **Videos**. Puedes copiar archivos
   compatibles a la carpeta para agregarlos a la biblioteca.
3. Si agregas, mueves o renombras archivos, pulsa **Reescanear carpeta**.
   El escaneo solo actualiza el catálogo.
4. Pulsa una pista o un video para reproducirlo. Desde una colección puedes
   reproducir sus elementos juntos o en orden aleatorio.

![Reproductor con controles de audio, cola y letras](assets/screenshots/reproductor.png)

La barra del reproductor incluye reproducción y pausa, anterior y siguiente,
posición, volumen, silencio, velocidad, orden aleatorio y repetición de la
cola o de una pista. **Cola** muestra lo que sigue. **Letra** se activa cuando
el archivo tiene letra disponible. Si contiene tiempos, el texto puede seguir
la reproducción. Los videos se abren en un panel ampliado.

| Cola de reproducción | Video |
| --- | --- |
| ![Panel de la cola de reproducción](assets/screenshots/reproductor-cola.png) | ![Vista ampliada de video](assets/screenshots/reproductor-video.png) |

| Tecla, con el cursor fuera de un campo | Acción |
| --- | --- |
| Espacio | Reproducir o pausar |
| N / P | Siguiente o anterior |
| M | Silenciar o recuperar el volumen |
| Flechas izquierda / derecha | Retroceder o avanzar cinco segundos |
| Escape | Cerrar cola, letra o video |

[Detalles de la biblioteca y el reproductor](LIBRARY_PLAYER.md)

## Ajustes

Abre **Ajustes** en el menú superior. Pulsa **Guardar cambios** al terminar.
El botón **Tema**, en el menú superior, alterna entre claro y oscuro y
recuerda tu elección en ese navegador.

### General

![Ajustes generales de audio y ubicación](assets/screenshots/ajustes-general.png)

- Cambia el formato y la calidad de audio predeterminados. En **Duplicados**
  puedes omitir, reemplazar o conservar ambos archivos.
- En **Carpeta de descargas**, escribe la ruta donde quieres guardar tu
  música y video. Es también la carpeta que lee la biblioteca. Pulsa
  **Guardar cambios** y usa **Abrir carpeta actual** para verla en Windows.
- En **Organización de carpetas y nombres**, usa la vista previa para revisar
  cómo quedarán tus archivos. El modo inteligente distingue entre un álbum
  oficial y una playlist normal. Los sencillos se pueden agrupar por artista,
  por artista y año o por lanzamiento. Una playlist normal puede guardar un
  archivo `.m3u8` con el orden de las pistas.

### Etiquetas

![Ajustes de etiquetas, letras y datos técnicos](assets/screenshots/ajustes-etiquetas.png)

- Configura qué nombre de álbum, artista, artista del álbum, número de pista
  y género se guardan al descargar playlists.
- Elige si se incorporan letras de YouTube o LRCLIB y datos técnicos como el
  códec, la procedencia y los capítulos, cuando el formato lo admite.
- **Etiquetas avanzadas por defecto** rellena campos vacíos, como idioma,
  sello, compositor, disco, pistas o comentario. Los datos detectados y las
  correcciones manuales tienen prioridad.
- La aplicación puede consultar fuentes musicales para completar datos y
  portadas. La disponibilidad y coincidencia dependen de cada fuente.
  [Fuentes y campos compatibles](TAGS.md)

### Descargas

![Ajustes del motor de descargas](assets/screenshots/ajustes-descargas.png)

- **Cookies y cliente** permite elegir un navegador y perfil para usar tu
  sesión si una descarga autorizada lo requiere. Deja el cliente de YouTube
  y el runtime de JavaScript en automático durante el uso habitual.
- **Resiliencia** configura los intentos ante fallos y cuántos fragmentos se
  descargan a la vez.
- **Archivo de historial** guarda qué videos ya descargaste para evitar
  repeticiones. También puedes definir un intervalo entre descargas.

### Sistema

![Ajustes de energía, actualizaciones y diagnóstico](assets/screenshots/ajustes-sistema.png)

- **Energía** permite evitar la suspensión durante descargas activas en
  sistemas compatibles.
- **Actualizaciones desde GitHub > Comprobar ahora** busca una Release estable.
  Si hay una nueva, la aplicación muestra un enlace para revisarla e instalarla.
- **Restaurar desde archivo** vuelve a cargar la configuración guardada.
  **Restablecer configuración** vuelve a los valores predeterminados.
- **Diagnóstico del motor** muestra los componentes disponibles y sus
  versiones. Pulsa **Volver a comprobar** si acabas de arreglar una dependencia.

### Mantenimiento

![Ajustes de reparación de biblioteca y limpieza de registros](assets/screenshots/ajustes-mantenimiento.png)

1. Pulsa **Analizar organización y etiquetas** para ver los cambios propuestos
   antes de modificar tus archivos.
2. Si el resultado es el que esperas, usa **Aplicar reparación de carpetas y
   etiquetas**. La reparación puede mover archivos y escribir etiquetas.
   Crea respaldos y un registro reversible.
3. Usa **Reparar portadas** para buscar imágenes de álbum que puedan sustituir
   miniaturas de video. En **Opciones de reparación** puedes elegir buscar
   letras y portadas faltantes o calcular ReplayGain, un dato que algunos
   reproductores usan para equilibrar el volumen.

En **Limpiar historial y archivos** hay acciones distintas. **Limpiar historial
de la app** borra la lista visible de descargas. **Limpiar archivo de descargas**
quita el registro que evita descargar de nuevo un enlace. Puedes limpiar ambos
registros juntos. **Eliminar JSON de metadatos antiguos** quita archivos
auxiliares `.info.json` que la aplicación reconoce como propios y que tienen
su audio o video correspondiente.

## Vista en ventanas estrechas

El menú y las pantallas se ajustan al ancho del navegador. Si el navegador
ofrece **Instalar aplicación**, esa opción permite abrir YT-Descargar en una
ventana propia. Inicia primero el programa con **start.bat** para que la
ventana pueda conectarse.

<details>
<summary>Ver captura en una ventana estrecha</summary>

![Diseño de YT-Descargar con el ancho de pantalla de un teléfono](assets/screenshots/vista-movil.png)

</details>

## Si algo falla

| Lo que ves | Qué puedes hacer |
| --- | --- |
| Windows abre el ZIP, pero el programa no inicia | Haz clic derecho sobre el ZIP y usa **Extraer todo**. Abre **start.bat** desde la carpeta extraída. |
| La ventana indica que falta Python | Instala Python 3.11 o posterior, vuelve a abrir **start.bat** y revisa la versión que muestra la ventana. |
| El navegador no abre o indica que la página no está disponible | Conserva abierta la ventana negra y usa exactamente la **URL local** que indica. Si aparece un error de arranque, revisa el archivo que indica **Log de inicio**. |
| No encuentras lo descargado | Abre **Actividad > Historial > Abrir carpeta**, o en **Ajustes > General** usa **Abrir carpeta actual**. |
| La biblioteca está vacía | Revisa la carpeta que aparece bajo **Biblioteca**, confirma que contiene los archivos y pulsa **Reescanear carpeta**. |
| Un enlace falla al detectar o descargar | Confirma que abra en YouTube y que puedas descargarlo. Reinicia con **start.bat** para actualizar dependencias y revisa **Ajustes > Sistema > Diagnóstico del motor**. |
| La aplicación dice que ya descargaste un enlace | Si eliminaste el archivo y tienes permiso para volver a descargarlo, activa **Forzar redescarga** en esa descarga. |

[Solución de problemas](TROUBLESHOOTING.md) · [Ayuda y reporte de problemas](../SUPPORT.md)
