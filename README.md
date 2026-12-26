# Docvanban — Vietnamese Text-to-Speech

Docvanban is an early-stage, Python-based tool for turning Vietnamese and English text into speech. It provides a Windows desktop interface and a Gradio web interface for local-network use. It is intended to make voice generation accessible to Vietnamese content creators and educators.

## Features

- Vietnamese speech generation through VieNeu-TTS, with regional voice selections.
- English speech generation through Edge TTS (requires Internet access).
- Adjustable speaking speed and audio preview in the desktop application.
- Import of authorized local reference audio to create custom voices.
- Text-file import and audio export.
- A password-protected Gradio interface for access over a trusted local network.

## Getting started

The original project targets Windows and Python 3.12. Install the dependencies into a virtual environment before running the application:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The first Vietnamese synthesis request may require downloading the VieNeu-TTS model. Model and dependency availability can vary by platform and version.

### Desktop app

```powershell
python doc_van_ban.py
```

Select a voice, enter text, and choose to preview or save the audio.

### Web app

```powershell
python web_doc.py
```

The original web application binds to port 7860 on the local network. Use it only on a trusted network, keep its generated or locally configured password private, and do not expose it directly to the public Internet. For local-only use, change the launch address to `127.0.0.1`.

## Project structure

- `doc_van_ban.py`: synthesis logic and desktop interface.
- `web_doc.py`: Gradio web interface.
- `chay_phan_mem.bat`, `chay_web.bat`: Windows launchers.
- `requirements.txt`: Python dependency list.

## Privacy and responsible use

The original archive's local password file, personal reference voice recordings and compiled Python cache are intentionally excluded. Add custom voice samples locally only when you own the recordings or have the speaker's permission. Do not impersonate others or misrepresent AI-generated audio. Review the individual licenses and terms of the speech models, voices and third-party services for your intended use.

## Status and roadmap

This is an initial source snapshot. It has not yet been verified against a clean installation of all current model dependencies. Planned work includes reproducible dependency versions, automated tests, improved audio-format handling, better access controls, and bilingual documentation.

## License

The project is awaiting a license decision by its owner. Public visibility alone does not grant permission to redistribute or reuse the source code. Third-party models and libraries retain their own licenses and terms.
