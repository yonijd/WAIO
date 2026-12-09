# {waio}

![WAIO Banner](assets/banner.png)

**Give hands to your web AI.**

[[License: 【entity-MIT¦canonical_name=MIT】](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[[Version](https://img.shields.io/badge/Version-3.3%20Deliberate-blue.svg)]()
[[Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-lightgrey.svg)]()

**Read in:** [English](README.md) | [Español](README.es.md) | [中文](README.zh.md)

---

## 💡 What is WAIO?

WAIO (Web AI Orchestrator) is a **super lightweight** local engine that gives **hands and eyes** to web AIs.

AIs are incredibly smart, but they are trapped in the browser: they can't read your files, organize your folders, or run commands. **WAIO breaks that barrier.** The AI generates a JSON, WAIO detects it, runs it on your PC, and returns the results.

No APIs. No tokens. No servers. No cloud. Everything happens on your machine.

> *"WAIO was born from a simple need: to give a web AI a finger to touch my PC. One command. One action. But it grew. Today it's an octopus: 26 skills, 21 commands, 4 security profiles, voice, HTML, ZIP, PDF, Word, Excel. All without APIs."*

🎥 **[Watch the demo video on YouTube](https://youtu.be/FkuZu94az3A)** | 🛠️ **[Watch the step-by-step install video](https://www.youtube.com/watch?v=4JChHw65q7w)** | 📺 **[Subscribe to the channel](https://www.youtube.com/@waio_dev)**

### ⚠️ DEMO TECHNICAL NOTES
- The test in the video was done using the **`advanced`** security profile (needed to run scripts and open the browser). This profile is not recommended for novice users.
- To speed up the recording, an automatic JSON file download plugin was used. This plugin is for internal use for this demo and is **NOT included** in the public repository of this version.

---

## 🛠️ How WAIO was made

WAIO was built step by step, from the first script, applying each thing learned at the moment it was learned. The full evolution is in the `versions/` folder, from 2.0 to 3.3.

No agent programs. No APIs. **0 tokens spent. $0 in development.**

Only web AI, manually or using WAIO itself.

---

## 📂 What's in this repository

```
WAIO/
├── assets/       Project images: banner and logo.
├── papers/       Research: passive context, security flaws and injection.
├── prompts/      Work prompts: the ones I use to create skills and work with WAIO.
├── skills/       Skills in progress: being healed or created outside release 3.3.
├── src/          WAIO 3.3 "Deliberate": the program ready to install and use.
├── versions/     WAIO history: how it evolved from 2.0 to 3.3.
├── index.html    Project web page.
├── README.es.md  This file, the presentation in Spanish.
└── README.md     The presentation in English.
```

---

## ⚡ Version 3.3 "Deliberate" Features

WAIO is designed to be robust, secure, and **extremely lightweight**. It doesn't need a supercomputer; it runs fine on old processors (like a 3rd gen 【entity-Intel¦canonical_name=Intel】 i3, an 【entity-AMD¦canonical_name=AMD】 Athlon, or a 1.6 GHz Dual Core with 4 GB of RAM). The only real limit is the browser you use for the AI.

- **Commands in Spanish and English:** Base commands have English aliases and Linux format (`ls`, `cat`, `rm`, `mv`, `mkdir`, `grep`). You can talk to the AI in English and it will generate the correct JSON. WAIO will run it without issues.
- **Skills System (26 skills):** Extensible capabilities the AI discovers and uses on its own. From reading PDFs, creating Excel/Word files, compressing ZIPs, to controlling volume and speaking by voice. In the `skills/` folder are the ones still being worked on outside release 3.3.
- **Security Profiles (4 levels):** `readonly` (read-only, ideal to give context), `standard` (default, everything goes to trash), `advanced` (script and skill execution), `debug` (full access for rescue and critical testing).
- **Configurable Timeout:** Protection against hangs. The AI can retry long tasks (like processing a heavy PDF) without hanging the engine.
- **Sandbox per Folder:** Right-click any folder (or USB drive), start WAIO, and that folder becomes the sandbox. No fixed system folders.
- **Integrated Voice:** For accessibility and so the AI explains step by step what it's doing.
- **Dual Thread (Engine v3.3):** The engine no longer hangs if a JSON is invalid or malicious. It processes in queue.
- **0 Mandatory Dependencies:** The core uses standard Python. You only need `send2trash` (optional) for trash.

---

## 🚀 Installation

🎥 **Video guide:** [Step-by-step installation | Windows 10 / 11 - v3.3 Deliberate](https://www.youtube.com/watch?v=4JChHw65q7w) — On-screen text in Spanish, narration in English.

1. Download `waio-3.3-deliberado.zip` from Releases and extract it.
2. Run `instalar_waio.bat`.
3. The installer will copy WAIO to `%USERPROFILE%\.waio` and register the Windows context menu.
4. (Optional) Install `send2trash`: `pip install send2trash`.

**Requirements:**
- Windows 10/11 (tested). Windows 7/8 (not officially tested, but compatible with Python 3.8).
- Python 3.8 or higher.
- Hardware: Any PC that turns on. No GPU required.

---

## 🛡️ Security Philosophy

WAIO is designed so a non-technical user can use it without destroying their system. By default, it runs in the `standard` profile, with sandbox, trash, and write limits.

**⚠️ Note:** WAIO config (`waio_config.json`) is edited manually. If you change it to enable more permissive profiles, you take responsibility. WAIO doesn't protect you from yourself. Read our [Security Policy](SECURITY.md).

---

## 🔬 Research and Security

WAIO is not just a program. It's a lab for interaction between Large Language Models (LLM) and Operating Systems. During development we discovered the **Passive Context Architecture (PCA)** and documented **Reverse Prompt Injection**. All research papers and mitigations are available in the **[`/papers/`](papers/)** folder, in **Spanish, English, and Chinese**.

If you come from the AI security or research community, start there.

---

## 💬 Prompts

In the **[`prompts/`](prompts/)** folder are WAIO work prompts: the master prompt, the voice prompt, and the skill creation prompt, plus others being built or recovered.

It's a work folder, outside release 3.3. There they are stored, reviewed, and left ready to use.

---

## 🧩 Skills

In the **[`skills/`](skills/)** folder are the skills being healed or created outside release 3.3.

Each skill lives in its own folder, with its definition (`.json`) and its script (`.py`). When a skill is tested, it's ready to use or to enter a future version.

---

## 🗺️ Roadmap and Evolution (Continuous Development)

*WAIO is not a finished program. It's a platform under construction. Every time I do an audit, new ideas come up. What started as a patch for 3.2 ended up being 3.3. And 3.3 is already taking shape as 3.4. These are the projects already ideated and planned, moving at different speeds.*

### 1. Local Improvements (Next versions 3.4+)
- **Centralized Error System:** Code dictionary (`E_FILE_NOT_FOUND`) with structured suggestions for the AI.
- **Configuration GUI:** Visual editors (Tkinter) to change profiles without touching JSON.
- **Linux/macOS Support and WAIO Legacy:** Adapt the engine to run outside Windows and on old Python versions.

### 2. Ecosystem Expansion (Design / Trial and error)
- **Memory System:** A living context that lets the AI continue a project where it left off, using file names instead of lost chats.
- **Plugin System:** (Internal prototype). A program that listens to the AI DOM and writes the JSON, redesigned to depend on the Server System.

### 3. The Vision: The Jump to the Network (Toward 4.0)
- **Server System + Bidirectional Plugin:** A local server communicating directly with a browser plugin (with real authentication). No Downloads, no clipboard.
- **"WAIO comes home":** WAIO as a tool the user controls directly, with or without AI.

---

## 🤝 Contributing (We Encourage Skills!)

The heart of WAIO is not the engine, but **the skills**. We want the community to grow and create its own abilities. **We encourage you to create and share yours!**

If you want to contribute a new skill:
1. Follow the standard in [PROMPT_CREACION_SKILLS.md](prompts/PROMPT_CREACION_SKILLS.md).
2. Make sure it has `sys.exit(1)` on errors.
3. Send your Pull Request. You keep your copyright and your name in the `"author"` field.

We also accept engine improvements, bug reports, and documentation improvements. Read [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 📄 License

WAIO is distributed under the **MIT** license. See [LICENSE](LICENSE) for the full text.

---

## 🙏 Acknowledgements

To the web AIs that accompanied WAIO development, for the code, design, and testing.

To the AI that tests without knowing it: every hallucination was data about what WAIO needs to clarify.

---

## 🌐 Where to find me

- **YouTube:** [WAIO](https://www.youtube.com/@waio_dev)
- **Dev.to:** [yonijd](https://dev.to/yonijd)
- **LinkedIn:** [Jonatan Draganczuk](https://www.linkedin.com/in/jonatan-draganczuk-b2675630b/)
- **Facebook:** [WAIO Page](https://web.facebook.com/profile.php?id=61596326696361)

---

## ❤️ Support the Project

If you find WAIO useful and want to support its continuous development (and the creation of new skills):

- ☕ [Buy Me a Coffee](https://buymeacoffee.com/yonijdj)
- 💙 [PayPal](https://paypal.me/yonijdj)
- 🇦🇷 [MercadoPago](https://link.mercadopago.com.ar/yonijd)

**Made in Argentina, with mate and patience. 🧉**
