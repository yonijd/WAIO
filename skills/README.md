# WAIO Skills

In this folder are the WAIO skills: the ones already in version 3.3 and the new ones being healed or created.

## Current status
- **Skills from 3.3:** 14 skills already in release 3.3. They are kept here to keep the full set visible and keep healing them without touching the release.
- **New skills in progress:** `listlog` and `leer_github`, each with its own `README.md` and examples.

## Organization
- Each skill lives in its own folder, with its definition file (`.json`) and its script (`.py`).
- Where possible, each skill includes its own `README.md` with parameters, behavior and ready-to-run JSON examples.
- Before a new skill enters a stable version, its status and tests are documented.

## How to incorporate a skill
1. Download the skill folder from this `skills/` directory.
2. Copy it inside the `skills` folder of WAIO.
3. Activate WAIO in any work folder: automatic indexing will run and it will be added to `index.json`.
