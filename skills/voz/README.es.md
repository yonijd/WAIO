# VOZ - Skill de voz para WAIO

> ⚠️ **SKILL EN DESARROLLO Y PRUEBA - v4.2**
>
> Este skill está en desarrollo activo y en prueba constante. No está terminado.
>
> No usa internet, ni API, ni nube, ni tokens. Todo pasa en tu PC.
>
> Usa el sintetizador de voz de Windows, `System.Speech`, que se apoya en **SAPI, la Speech API de Microsoft**.
>
> SAPI nació con un equipo formado en **1994** y su primera versión se lanzó en **1995 con Windows 95**. O sea, es una tecnología con más de 30 años de historia, que cualquiera daría por muerta u obsoleta.
>
> Este skill la revive y la deja funcionando como un sistema de voz en tiempo real, casi sin delay, llamándola desde PowerShell.
>
> Como SAPI no fue pensada para trabajar así, no tiene cola ni avisa cuando termina. Si la llamás directo, se pisa o entra en loop. Por eso el skill usa un modo alternativo: encolar mensajes + procesador en segundo plano con lock + registro de procesados.
>
> Hasta el momento, esta es la mejor forma que encontré para integrarlo de forma efectiva, sin loop y sin que se pise. Puede que haya otra manera de encararlo, pero las pruebas hasta ahora me demostraron que esta es la correcta.
>
> No hice pruebas todavía en sistemas operativos más viejos, pero por cómo está construido, usando SAPI 5.1 / 5.3, .NET 3.0 y PowerShell 1.0, debería funcionar también en Windows XP / Vista / 7. Si lo probás ahí, contame cómo te fue.

---

## Qué es

`voz` es el skill de WAIO para convertir texto en voz hablada, usando solo lo que ya trae Windows.

No es un TTS de nube. Es **texto a voz** local:

- La IA genera un JSON con el texto.
- WAIO lo encola.
- Un procesador en segundo plano lo habla con la voz del sistema.
- WAIO devuelve enseguida que quedó encolado, no cuando terminó de hablar.

## Cómo funciona por dentro

Son dos partes:

### 1. `voz.py` - El encolador

- Recibe `texto` + opcionales `voz_nombre`, `velocidad`, `volumen`.
- Crea un archivo `msg_<timestamp>.json` en `waiovoz/mensajescreados` y lo copia a `waiovoz/mensajesleidos`.
- Si no hay procesador activo, lanza `vozs.py` en segundo plano.
- Devuelve enseguida:
  - `"Encolado y procesando en segundo plano."` si lanzó el procesador.
  - `"Encolado. Procesador ya activo."` si ya había uno corriendo.

### 2. `vozs.py` - El procesador

- Crea un lock `waiovoz/vozs.lock` para que no haya dos procesadores a la vez.
- Lee `waiovoz/mensajesleidos` en orden.
- Saltea los que ya están en `waiovoz/procesados.json`.
- Habla uno por uno con PowerShell:

```powershell
Add-Type -AssemblyName System.Speech
$voz = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voz.Speak("...")
```

- Cuando termina uno, lo marca en `procesados.json` y sigue con el siguiente.
- Cuando no hay pendientes, escribe en el log `No hay mensajes pendientes. Cerrando.`, borra el lock y se cierra.

**Consecuencia clave:** varias `voz` en el mismo JSON de WAIO **no se pisan**. Se encolan en orden y se hablan una atrás de la otra.

Prueba real del 2026-12-08, 5 mensajes en un solo JSON:

- 1er mensaje: `procesador_lanzado: true`
- 2do al 5to: `procesador_lanzado: false` / `Procesador ya activo`
- En `voz.log` se procesaron en orden, sin superponerse, y al final se eliminó el lock.

## Ejemplo mínimo

Lo que le mandás a WAIO:

```json
{
  "transaccion_id": "tx_voz_hola_soy_waio_20261208_234500",
  "acciones": [
    {"comando": "voz", "texto": "Hola, soy WAIO. Te estoy hablando con la voz del sistema, sin internet y sin API."}
  ]
}
```

Lo que te devuelve WAIO al toque:

```json
{
  "herramienta": "voz",
  "version": "4.2.0",
  "status": "ok",
  "encolado": true,
  "archivo": "msg_20261208_234500_123.json",
  "procesador_lanzado": true,
  "mensaje": "Encolado y procesando en segundo plano."
}
```

> `encolado: true` no significa que ya terminó de hablar. Significa que entró en la cola. Para este texto, con Ana, esperá unos 15 segundos.

## Parámetros

Definidos en `voz.json` (v4.2, perfil mínimo `standard`):

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `texto` | string | Sí | Texto a reproducir por voz |
| `voz_nombre` | string | No | Nombre exacto de la voz, ej: `Microsoft Pablo`. Si no se pasa, usa el config |
| `velocidad` | number | No | Velocidad entre -10 y 10. Si no se pasa, usa el config |
| `volumen` | number | No | Volumen entre 0 y 100. Si no se pasa, usa el config |

Los parámetros `voz_nombre`, `velocidad` y `volumen` son **solo para ese mensaje**. No cambian el config global.

Ejemplos:

```json
{"comando": "voz", "texto": "Hola"}
```

```json
{"comando": "voz", "texto": "Hola", "voz_nombre": "Microsoft Pablo", "velocidad": -2}
```

```json
{"comando": "voz", "texto": "Atención, esto es urgente", "voz_nombre": "Microsoft Helena", "velocidad": 0, "volumen": 100}
```

## Voces

En este repo solo se agregan voces en español. En internet hay voces en otros idiomas con el mismo mecanismo de `.reg`.

| Voz | Género | Edad | Idioma | Velocidad base en código |
|---|---|---|---|---|
| Microsoft Ana Desktop | Female | Adult | es-ES, C0A | 15 caracteres/seg |
| Microsoft Helena | Female | Adult | es-ES, C0A | 14 caracteres/seg |
| Microsoft Laura | Female | Adult | es-ES, C0A | 13 caracteres/seg |
| Microsoft Pablo | Male | Adult | es-ES, C0A | 12 caracteres/seg |

Todas son Microsoft, versión 11.0, familia SAPI 5.

### Instalación de voces

Los pasos son solo doble clic:

1. Hacé doble clic en el archivo `.reg` de la voz que querés en la carpeta `reg/`:
   - `ana_ambas.reg`
   - `helena.reg`
   - `laura.reg`
   - `pablo.reg`
2. Aceptá el aviso de Windows.
3. Verificá con `voces.py listar` o desde WAIO.

Qué hace el `.reg`:

- Registra la voz en `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech\Voices\Tokens\...`
- Y también en `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Microsoft\Speech\Voices\Tokens\...` (la rama de 32 bits).
- Por eso hay que registrarla en los dos lugares: si solo está en una, algunos programas no la ven.
- Datos que deja: `Name`, `Language = C0A` (español de España), `Gender`, `Age = Adult`, `Vendor = Microsoft`, `Version = 11.0`.

## Configuración

### Config global: `waiovoz/voz_config.json`

```json
{
  "voz": "Microsoft Ana Desktop",
  "velocidad": 0,
  "volumen": 100,
  "chars_por_segundo": 15.0,
  "timeout_maximo": 300
}
```

Si un mensaje no trae `voz_nombre` / `velocidad` / `volumen`, se usan estos valores.

### Cambiar la config por CLI: `voces.py`

```bash
voces.py listar
voces.py usar "Microsoft Pablo"
voces.py velocidad -2
voces.py volumen 100
voces.py reset
```

- `listar`: muestra las voces instaladas y cuál está configurada.
- `usar`: guarda la voz elegida en el config.
- `velocidad`: entre -10 y 10.
- `volumen`: entre 0 y 100.
- `reset`: borra el config y vuelve a la voz predeterminada del sistema.

### Cambiar la config por GUI: `voces_gui.py`

Ventana Tkinter `Configuración de voz` para el usuario que no quiere usar WAIO ni la consola:

- **Voz:** desplegable con las voces instaladas.
- **Velocidad:** slider de -10 a 10.
- **Volumen:** slider de 0 a 100.
- **Texto de prueba:** "Hola, esta es una prueba de voz. Estoy comprobando la voz, la velocidad y el volumen. Si me escuchas bien, guarda la configuración."
- **Botones:** Probar / Guardar / Recargar / Reset.

- **Probar:** habla el texto de prueba con la config que está en pantalla, sin guardarla.
- **Guardar:** guarda voz, velocidad y volumen en `voz_config.json`.
- **Recargar:** vuelve a leer el config guardado.
- **Reset:** borra el config.

La GUI solo escribe el config. No toca la cola. El procesador usa ese config solo cuando el mensaje no trae parámetros propios.

## Cuánto tarda en hablar - fórmula real

El código en `vozs.py` calcula el timeout así:

- Velocidad base por voz: Ana 15, Helena 14, Laura 13, Pablo 12, Zira 16 caracteres por segundo.
- Ajuste por velocidad: `factor = 1 - (velocidad / 20)`
- `timeout = (largo / chars_por_seg / factor) * 1.4 + 10`
- Mínimo 15s, máximo 300s.

Ejemplos reales de `voz.log` con Ana, velocidad 0:

- 95 caracteres -> 18.9s
- 127 caracteres -> 21.9s
- 167 caracteres -> 25.6s
- 272 caracteres -> 35.4s
- 319 caracteres -> 39.8s

Pablo es el más lento, Zira la más rápida. Si subís la velocidad, el timeout baja.

> WAIO te devuelve `encolado` enseguida. Usá esta fórmula para estimar cuándo va a terminar de hablar de verdad.

## Cómo escribir para que suene natural

Estas voces son SAPI 11.0, no neuronales. Si le das texto escrito para leer, suena robótico. Escribí para el oído, no para el ojo.

1. **Frases cortas.** Máximo 12-15 palabras por oración.
   - MAL: "En el día de la fecha se procede a informar a los presentes que la reunión ha sido reprogramada..."
   - BIEN: "Te aviso algo importante. La reunión cambió. Ahora es el miércoles, a las 3 de la tarde. En el salón principal."

2. **Puntuación = pausas.**
   - Coma `,` = pausa corta.
   - Punto `.` = pausa larga, respiro.
   - Signo `?` = entonación de pregunta.
   - Nunca uses `...`, `!!!`, `???`, emoticones, emojis, hashtags, asteriscos, guiones bajos, markdown.

3. **Números como se dicen.**
   - MAL: "Son 15:30, tenés 2 archivos, el 100% listo"
   - BIEN: "Son las tres y media de la tarde, tenés dos archivos, todo listo"

4. **Expandí abreviaturas y siglas.**
   - MAL: "El Dr. Pérez de la ONU, con DNI 123, en Av. San Martín"
   - BIEN: "El doctor Pérez, de la Organización de las Naciones Unidas, con documento 123, en avenida San Martín"

5. **Sin URLs, sin rutas, sin código.**
   - MAL: "Andá a C:\\Users\\Jonatan\\Downloads\\archivo.txt o a https://ejemplo.com"
   - BIEN: "Andá a la carpeta de Descargas, al archivo que se llama archivo punto te equis te"

6. **Sin mayúsculas sostenidas.**
   - MAL: "ATENCIÓN URGENTE"
   - BIEN: "Atención, esto es urgente"

7. **Repetí lo importante al final.**
   - BIEN: "En resumen: miércoles, tres de la tarde, salón principal."

8. **Listas habladas.**
   - BIEN: "Son tres cosas. Primero, ... Segundo, ... Y tercero, ..."

9. **Si el usuario te pasa un texto largo, no lo mandes tal cual.** Primero reescribilo con estas reglas y después generá el JSON.

## Mezclar voz con otras acciones

La IA que usa WAIO tiene que saber esto:

- **Voz va siempre primero** si hay otras acciones en el mismo JSON.
- **Aviso corto + otra acción:** se puede mezclar en el mismo JSON, voz primero. Ej: voz "Listo, ya te listo el directorio" + `listia`.
- **Contenido largo que hay que escuchar completo:** mejor un JSON solo con voz, y avisar el tiempo estimado. Después, en otro JSON, las demás acciones.
- **El usuario manda más que el prompt.** Si pide `listia`, se hace `listia`. No se lo manda a cambiar de prompt.
- **Nunca decir "listo" como si ya hubiera terminado de hablar** si no pasó el tiempo estimado.

## Archivos del skill

```
skills/voz/
├── voz.json            # Definición del skill para WAIO, v4.2
├── voz.py              # Encolador
├── vozs.py             # Procesador en segundo plano
├── voces.py            # CLI para listar / usar / velocidad / volumen / reset
├── voces_gui.py        # Ventana Tkinter para configurar voz
├── voces_gui.bat       # Lanzador de la GUI
├── limpiar_voz.py      # Mantenimiento de cola, procesados y log
├── reg/
│   ├── ana_ambas.reg
│   ├── helena.reg
│   ├── laura.reg
│   └── pablo.reg
└── waiovoz/
    ├── voz_config.json
    ├── voz.log
    ├── procesados.json
    ├── mensajescreados/
    └── mensajesleidos/
```

Ejemplo de mensaje encolado `waiovoz/mensajescreados/msg_....json`:

```json
{
  "texto": "Tercera pregunta. Un ejemplo real. Pasame el contenido de un mensaje de la carpeta mensajes creados.",
  "timestamp": "20261208_234526_013"
}
```

Ejemplo de `voz.log`:

```
[2026-12-08 23:45:24] EJECUCION: Iniciando vozs.py
[2026-12-08 23:45:24] EJECUCION: Lock creado (PID: 3840)
[2026-12-08 23:45:24] PROCESAR: Reproduciendo: 127 caracteres | voz=Microsoft Ana Desktop | vel=0 | timeout=21.9s
[2026-12-08 23:45:45] HABLAR: 127 caracteres | voz=Microsoft Ana Desktop | velocidad=0 | timeout=21.9s
[2026-12-08 23:45:45] PROCESAR: Mensaje msg_20261208_234524_558.json procesado
[2026-12-08 23:47:19] ESCUCHA: No hay mensajes pendientes. Cerrando.
[2026-12-08 23:47:19] EJECUCION: Lock eliminado
```

## Mantenimiento: `limpiar_voz.py`

No es un botón de emergencia. **No** borra la cola, **no** detiene el procesador, **no** borra el lock.

Lo que hace es mantenimiento:

- En `mensajescreados` y `mensajesleidos`: deja solo los últimos 50 archivos, borra los más viejos.
- En `procesados.json`: deja solo los últimos 50.
- En `voz.log`: si pasa de 100 KB, lo renombra a `voz.log.20261208_...` como backup y empieza uno nuevo.

Sirve para que la carpeta no crezca infinito, no para destrabar.

## Problemas comunes

**No habla nada:**
- Verificá que la voz exista con `voces.py listar`.
- Si no está, hacé doble clic en el `.reg` correspondiente y volvé a listar.
- Revisá `voz.log` a ver si hay un error de procesamiento.

**Se corta a la mitad:**
- Probablemente el timeout quedó corto. Revisá la fórmula con la voz y velocidad reales. El máximo es 300s.

**Quedó un lock colgado:**
- Si `vozs.py` se cerró mal, puede quedar `waiovoz/vozs.lock`. El próximo procesador va a pensar que ya hay otro activo y se va a cerrar. Borrá el lock a mano y volvé a encolar.

**La cola crece mucho:**
- Corré `limpiar_voz.py`. Deja los últimos 50 y rota el log.

**WAIO dice `encolado: true` pero no se escucha nada todavía:**
- Es normal. Es asíncrono. Esperá el tiempo estimado según la fórmula. Revisá `voz.log` para ver si ya lo está procesando.

## Historia técnica

- **1994:** se forma el equipo de SAPI 1.0 en Microsoft.
- **1995:** primera versión de SAPI, con Windows 95 y Windows NT 3.51.
- **SAPI 4:** predecesor de SAPI 5, en Windows 2000 y Microsoft Agent.
- **SAPI 5.1:** con Windows XP.
- **SAPI 5.3:** con Windows Vista, parte del sistema.
- **2006:** `System.Speech` con .NET Framework 3.0, y PowerShell 1.0 el 14 de noviembre de 2006.
- **Voces de este skill:** SAPI 5 / versión 11.0, español de España.

## Licencia

MIT. Autor: Yonijd.

---

*Hecho en Argentina, con mate y paciencia. 🧉*
