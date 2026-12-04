# Network Knight Beta 2 - developer source

This folder is for development. To install the application, return to the
release's main folder and run **01 - INSTALL NETWORK KNIGHT.exe**.

| Location | Purpose |
| --- | --- |
| `src/` | React dashboard and styles |
| `backend/` | FastAPI server, database, detection rules and AI processing |
| `backend/tests/` | Backend and setup checks |
| `agent/` | Real device log collection and server communication |
| `installer/` | Native Windows launcher, installer and packaging scripts |
| `desktop.py` | Setup and background monitoring host |
| `tools/` | Developer utilities and lab certificate setup |
| `public/`, `dist/` | Static assets and built dashboard |
| `requirements-lock.txt`, `package-lock.json` | Python and frontend dependencies |
| `README.md` | Architecture reference and rebuild instructions |

The source directory structure is preserved so imports and build commands still
work. Runtime data, enrollment credentials, developer dependencies and test
installers are excluded. Packaging scripts expect a prepared runtime/toolchain;
the setup executable already bundles the end-user dependencies.

Beta 2 remains the tested Beta AI installer build. This layout change does not
alter detection behavior, installed application naming or existing data paths.
