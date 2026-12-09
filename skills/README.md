# WAIO Skills

Folder for incorporating new or audited skills developed for WAIO, whether final or in testing stage.

## Status of folders in this directory
- **New skills incorporated in this shipment:** `listlog` and `leer_github` (each with its `README.md` and usage examples).
- **Skills already present in release 3.3:** the rest of the folders correspond to skills already included in version `3.3` of WAIO. They are kept here to keep the full set visible without duplicating changes or leaving empty directories.

## Organization and conventions
- Each skill lives in its own subfolder with its definition file (`.json`) and its script (`.py`).
- Where possible, each skill includes its own `README.md` detailing parameters, behavior, recommendations (such as avoiding hardcoded absolute paths or restricted directories) and ready-to-run JSON examples.
- Before integrating a new skill into the stable flow, its status and performed tests are documented.

## How to incorporate a skill
1. Download the skill folder from this `skills/` directory.
2. Copy the folder inside the `skills` folder located in the WAIO directory (conceptual example: `<user>/.waio/skills`, without hardcoded fixed paths).
3. Activate WAIO in any work folder: automatic indexing will run and it will be added to `index.json` so you can use it.