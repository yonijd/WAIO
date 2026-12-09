# VOZ - Voice Skill for WAIO

> ⚠ **SKILL IN DEVELOPMENT AND TESTING - v4.2**
>
> This skill is in active development and constant testing. It is not finished.
>
> It does not use internet, API, cloud, or tokens. Everything happens on your PC.
>
> It uses the 【entity-Windows¦canonical_name=Windows】 voice synthesizer, `System.Speech`, which relies on **SAPI, the 【entity-Microsoft¦canonical_name=Microsoft】 Speech API**.
>
> SAPI was born with a team formed in **1994** and its first version was released in **1995 with 【entity-Windows¦canonical_name=Windows】 95**. So it is a technology with more than 30 years of history, that anyone would consider dead or obsolete.
>
> This skill revives it and makes it work as a real-time voice system, almost without delay, calling it from PowerShell.
>
> Since SAPI was not designed to work like this, it has no queue and does not warn when it finishes. If you call it directly, it overlaps or enters a loop. That is why the skill uses an alternative mode: enqueue messages + background processor with lock + processed registry.
>
> So far, this is the best way I found to integrate it effectively, without loop and without overlap. There may be another way to approach it, but tests so far showed me this is the right one.
>
> I have not tested yet on older operating systems, but by how it is built, using SAPI 5.1 / 5.3, .NET 3.0 and PowerShell 1.0, it should also work on 【entity-Windows XP¦canonical_name=Windows】 / Vista / 7. If you test it there, tell me how it went.

---

## What is it

`voz` is the WAIO skill to convert text to spoken voice, using only what 【entity-Windows¦canonical_name=Windows】 already brings.

It is not a cloud TTS. It is local **text to speech**:

- The AI generates a JSON with the text.
- WAIO enqueues it.
- A background processor speaks it with the system voice.
- WAIO returns immediately that it was enqueued, not when it finished speaking.

## How it works inside

It has two parts:

### 1. `voz.py` - The enqueuer

- Receives `texto` + optional `voz_nombre`, `velocidad`, `volumen`.
- Creates a file `msg_<timestamp>.json` in `waiovoz/mensajescreados` and copies it to `waiovoz/mensajesleidos`.
- If there is no active processor, it launches `vozs.py` in background.
- Returns immediately:
  - `"Encolado y procesando en segundo plano."` if it launched the processor.
  - `"Encolado. Procesador ya activo."` if one was already running.

### 2. `vozs.py` - The processor

- Creates a lock `waiovoz/vozs.lock` so there are not two processors at once. This lock is created at runtime, it does not come in the repo.
- Reads `waiovoz/mensajesleidos` in order.
- Skips those already in `waiovoz/procesados.json`. This file is also created at runtime, it does not come in the repo.
- Speaks one by one with PowerShell:

```powershell
Add-Type -AssemblyName System.Speech
$voz = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voz.Speak("...")
```

- When it finishes one, it marks it in `procesados.json` and continues with the next.
- When there are no pending messages, it writes in the log `No hay mensajes pendientes. Cerrando.`, deletes the lock and closes.

**Key consequence:** several `voz` in the same WAIO JSON **do not overlap**. They are enqueued in order and spoken one after another.

Real test of 2026-12-08, 5 messages in a single JSON:

- 1st message: `procesador_lanzado: true`
- 2nd to 5th: `procesador_lanzado: false` / `Procesador ya activo`
- In `voz.log` they were processed in order, without overlapping, and at the end the lock was deleted.

## Minimal example

What you send to WAIO:

```json
{
  "transaccion_id": "tx_voz_hola_soy_waio_20261208_234500",
  "acciones": [
    {"comando": "voz", "texto": "Hola, soy WAIO. Te estoy hablando con la voz del sistema, sin internet y sin API."}
  ]
}
```

What WAIO returns immediately:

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

> `encolado: true` does not mean it already finished speaking. It means it entered the queue. For this text, with Ana, wait about 15 seconds.

## Parameters

Defined in `voz.json` (v4.2, minimum profile `standard`):

| Parameter | Type | Required | Description |
|---|---|---|---|
| `texto` | string | Yes | Text to speak |
| `voz_nombre` | string | No | Exact voice name, e.g. `【entity-Microsoft¦canonical_name=Microsoft】 Pablo`. If not passed, uses config |
| `velocidad` | number | No | Speed between -10 and 10. If not passed, uses config |
| `volumen` | number | No | Volume between 0 and 100. If not passed, uses config |

The parameters `voz_nombre`, `velocidad` and `volumen` are **only for that message**. They do not change the global config.

Examples:

```json
{"comando": "voz", "texto": "Hola"}
```

```json
{"comando": "voz", "texto": "Hola", "voz_nombre": "Microsoft Pablo", "velocidad": -2}
```

```json
{"comando": "voz", "texto": "Atencion, esto es urgente", "voz_nombre": "Microsoft Helena", "velocidad": 0, "volumen": 100}
```

## Voices

In this repo only Spanish voices are added. On the internet there are voices in other languages with the same `.reg` mechanism.

| Voice | Gender | Age | Language | Base speed in code |
|---|---|---|---|---|
| Microsoft Ana Desktop | Female | Adult | es-ES, C0A | 15 chars/sec |
| Microsoft Helena | Female | Adult | es-ES, C0A | 14 chars/sec |
| Microsoft Laura | Female | Adult | es-ES, C0A | 13 chars/sec |
| Microsoft Pablo | Male | Adult | es-ES, C0A | 12 chars/sec |

All are Microsoft, version 11.0, SAPI 5 family.

### Voice installation

The steps are just double click:

1. Double click the `.reg` file of the voice you want in the `reg/` folder:
   - `ana_ambas.reg`
   - `helena.reg`
   - `laura.reg`
   - `pablo.reg`
2. Accept the Windows warning.
3. Verify with `voces.py listar` or from WAIO.

What the `.reg` does:

- Registers the voice in `HKEY_LOCAL_MACHINE\SOFTWARE\【entity-Microsoft¦canonical_name=Microsoft】\Speech\Voices\Tokens\...`
- And also in `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\【entity-Microsoft¦canonical_name=Microsoft】\Speech\Voices\Tokens\...` (the 32-bit branch).
- That is why it must be registered in both places: if it is only in one, some programs do not see it.
- Data it leaves: `Name`, `Language = C0A` (Spanish from Spain), `Gender`, `Age = Adult`, `Vendor = Microsoft`, `Version = 11.0`.

## Configuration

### Global config: `waiovoz/voz_config.json`

```json
{
  "voz": "Microsoft Ana Desktop",
  "velocidad": 0,
  "volumen": 100,
  "chars_por_segundo": 15.0,
  "timeout_maximo": 300
}
```

If a message does not bring `voz_nombre` / `velocidad` / `volumen`, these values are used.

### Change config by CLI: `voces.py`

```bash
voces.py listar
voces.py usar "Microsoft Pablo"
voces.py velocidad -2
voces.py volumen 100
voces.py reset
```

- `listar`: shows installed voices and which one is configured.
- `usar`: saves the chosen voice in the config.
- `velocidad`: between -10 and 10.
- `volumen`: between 0 and 100.
- `reset`: deletes the config and returns to the system default voice.

### Change config by GUI: `voces_gui.py`

Tkinter window `Configuracion de voz` for the user who does not want to use WAIO or console:

- **Voz:** dropdown with installed voices.
- **Velocidad:** slider from -10 to 10.
- **Volumen:** slider from 0 to 100.
- **Test text:** "Hola, esta es una prueba de voz. Estoy comprobando la voz, la velocidad y el volumen. Si me escuchas bien, guarda la configuracion."
- **Buttons:** Probar / Guardar / Recargar / Reset.

- **Probar:** speaks the test text with the config on screen, without saving it.
- **Guardar:** saves voice, speed and volume in `voz_config.json`.
- **Recargar:** reads again the saved config.
- **Reset:** deletes the config.

The GUI only writes the config. It does not touch the queue. The processor uses that config only when the message does not bring its own parameters.

## How long it takes to speak - real formula

The code in `vozs.py` calculates the timeout like this:

- Base speed per voice: Ana 15, Helena 14, Laura 13, Pablo 12 chars per second.
- Speed adjustment: `factor = 1 - (velocidad / 20)`
- `timeout = (largo / chars_por_seg / factor) * 1.4 + 10`
- Minimum 15s, maximum 300s.

Real examples from `voz.log` with Ana, speed 0:

- 95 chars -> 18.9s
- 127 chars -> 21.9s
- 167 chars -> 25.6s
- 272 chars -> 35.4s
- 319 chars -> 39.8s

Pablo is the slowest. If you raise the speed, the timeout goes down.

> WAIO returns `encolado` immediately. Use this formula to estimate when it will really finish speaking.

## How to write so it sounds natural

These voices are SAPI 11.0, not neural. If you give them text written to read, they sound robotic. Write for the ear, not for the eye.

1. **Short sentences.** Maximum 12-15 words per sentence.
   - BAD: "En el dia de la fecha se procede a informar a los presentes que la reunion ha sido reprogramada..."
   - GOOD: "Te aviso algo importante. La reunion cambio. Ahora es el miercoles, a las 3 de la tarde. En el salon principal."

2. **Punctuation = pauses.**
   - Comma `,` = short pause.
   - Period `.` = long pause, breath.
   - Question mark `?` = question intonation.
   - Never use `...`, `!!!`, `???`, emoticons, emojis, hashtags, asterisks, underscores, markdown.

3. **Numbers as they are said.**
   - BAD: "Son 15:30, tenes 2 archivos, el 100% listo"
   - GOOD: "Son las tres y media de la tarde, tenes dos archivos, todo listo"

4. **Expand abbreviations and acronyms.**
   - BAD: "El Dr. Perez de la ONU, con DNI 123, en Av. San Martin"
   - GOOD: "El doctor Perez, de la Organizacion de las Naciones Unidas, con documento 123, en avenida San Martin"

5. **No URLs, no paths, no code.**
   - BAD: "Anda a C:\\Users\\Jonatan\\Downloads\\archivo.txt o a https://ejemplo.com"
   - GOOD: "Anda a la carpeta de Descargas, al archivo que se llama archivo punto te equis te"

6. **No sustained uppercase.**
   - BAD: "ATENCION URGENTE"
   - GOOD: "Atencion, esto es urgente"

7. **Repeat the important thing at the end.**
   - GOOD: "En resumen: miercoles, tres de la tarde, salon principal."

8. **Spoken lists.**
   - GOOD: "Son tres cosas. Primero, ... Segundo, ... Y tercero, ..."

9. **If the user gives you a long text, do not send it as is.** First rewrite it with these rules and then generate the JSON.

## Mixing voice with other actions

The AI using WAIO has to know this:

- **Voice always goes first** if there are other actions in the same JSON.
- **Short notice + another action:** it can be mixed in the same JSON, voice first. Example: voice "Listo, ya te listo el directorio" + `listia`.
- **Long content to listen completely:** better a JSON only with voice, and warn the estimated time. Then, in another JSON, the other actions.
- **The user sends more than the prompt.** If they ask for `listia`, do `listia`. Do not send them to change prompt.
- **Never say "listo" as if it already finished speaking** if the estimated time did not pass.

## Skill files

```
skills/voz/
├── voz.json            # Skill definition for WAIO, v4.2
├── voz.py              # Enqueuer
├── vozs.py             # Background processor
├── voces.py            # CLI to list / use / speed / volume / reset
├── voces_gui.py        # Tkinter window to configure voice
├── voces_gui.bat       # GUI launcher
├── limpiar_voz.py      # Queue, processed and log maintenance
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

Note: `procesados.json` and `vozs.lock` are created at runtime when the processor runs. They do not come in the repo.

Example of enqueued message `waiovoz/mensajescreados/msg_....json`:

```json
{
  "texto": "Tercera pregunta. Un ejemplo real. Pasame el contenido de un mensaje de la carpeta mensajes creados.",
  "timestamp": "20261208_234526_013"
}
```

Example of `voz.log`:

```
[2026-12-08 23:45:24] EJECUCION: Iniciando vozs.py
[2026-12-08 23:45:24] EJECUCION: Lock creado (PID: 3840)
[2026-12-08 23:45:24] PROCESAR: Reproduciendo: 127 caracteres | voz=Microsoft Ana Desktop | vel=0 | timeout=21.9s
[2026-12-08 23:45:45] HABLAR: 127 caracteres | voz=Microsoft Ana Desktop | velocidad=0 | timeout=21.9s
[2026-12-08 23:45:45] PROCESAR: Mensaje msg_20261208_234524_558.json procesado
[2026-12-08 23:47:19] ESCUCHA: No hay mensajes pendientes. Cerrando.
[2026-12-08 23:47:19] EJECUCION: Lock eliminado
```

## Maintenance: `limpiar_voz.py`

It is not an emergency button. It does **not** delete the queue, **does not** stop the processor, **does not** delete the lock.

What it does is maintenance:

- In `mensajescreados` and `mensajesleidos`: keeps only the last 50 files, deletes the oldest.
- In `procesados.json`: keeps only the last 50.
- In `voz.log`: if it passes 100 KB, it renames it to `voz.log.20261208_...` as backup and starts a new one.

It is to keep the folder from growing infinitely, not to unblock.

## Common problems

**It does not speak anything:**
- Verify the voice exists with `voces.py listar`.
- If not, double click the corresponding `.reg` and list again.
- Check `voz.log` to see if there is a processing error.

**It cuts in the middle:**
- Probably the timeout was short. Check the formula with the real voice and speed. Maximum is 300s.

**A lock was left hanging:**
- If `vozs.py` closed badly, `waiovoz/vozs.lock` may remain. The next processor will think there is another active and will close. Delete the lock by hand and enqueue again.

**The queue grows a lot:**
- Run `limpiar_voz.py`. It keeps the last 50 and rotates the log.

**WAIO says `encolado: true` but nothing is heard yet:**
- It is normal. It is async. Wait the estimated time from the formula. Check `voz.log` to see if it is already processing.

## Technical history

- **1994:** SAPI 1.0 team is formed at Microsoft.
- **1995:** first SAPI version, with 【entity-Windows 95¦canonical_name=Windows】 and 【entity-Windows¦canonical_name=Windows】 NT 3.51.
- **SAPI 4:** predecessor of SAPI 5, in 【entity-Windows¦canonical_name=Windows】 2000 and 【entity-Microsoft Agent¦canonical_name=Microsoft】.
- **SAPI 5.1:** with 【entity-Windows XP¦canonical_name=Windows】.
- **SAPI 5.3:** with 【entity-Windows Vista¦canonical_name=Windows】, part of the system.
- **2006:** `System.Speech` with .NET Framework 3.0, and PowerShell 1.0 on November 14, 2006.
- **Voices of this skill:** SAPI 5 / version 11.0, Spanish from Spain.

## License

MIT. Author: Yonijd.

---

*Made in Argentina, with mate and patience. 🧉*
