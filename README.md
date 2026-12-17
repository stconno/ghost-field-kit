![Ghost Field Kit](docs/ghost.png)

# Ghost Field Kit

A Raspberry Pi 5 field computer with a tablet dashboard for local AI, offline references, location and radio tools. This is the **Friends & Family 0.2 developer edition**. It includes the Matrix interface and builder, a separate local test server and a 14-page [illustrated user manual](builder/Ghost_Interface_User_Manual.pdf).

**Start here** if you want to change a button, try the offline interface or work on a Pi integration. The original truck's live services, personal memory and device image are outside this repository. The test server is a new implementation of selected interfaces. This release does not flash a Pi or install an Android app.

## Download Ghost Link 0.2

[Download the builder](https://raw.githubusercontent.com/stconno/ghost-field-kit/main/downloads/Ghost-Link.pyz) and [its checksum](https://raw.githubusercontent.com/stconno/ghost-field-kit/main/downloads/Ghost-Link.sha256) into the same folder. Use **Save link as** if the browser displays text. The [complete project ZIP](https://github.com/stconno/ghost-field-kit/archive/refs/heads/main.zip) contains both under `downloads/`. The manual is embedded in the preview so it opens without internet access.

From that folder on Linux or WSL with Python 3.11+, run as a regular user. Pick an unused folder name for the preview.

```bash
sha256sum -c Ghost-Link.sha256 && python3 Ghost-Link.pyz preview Ghost-Test
python3 Ghost-Link.pyz verify Ghost-Test
python3 Ghost-Link.pyz serve Ghost-Test
```

Continue only if the checksum passes. Visit [the preview](http://127.0.0.1:5099/matrix) on the same computer. This mode shows a static interface. Stop it with Ctrl+C before starting the interactive demo below. The builder can also prepare files for a separate installation. See [what a complete Pi deployment requires](docs/release.md).

## Run the interactive demo

Use Linux or WSL with Python 3.11+ and Git. No third-party Python packages, hardware or network access are needed after download for the current demo. For a downloaded ZIP, extract it and start in the directory containing this README. For Git, use these commands.

```bash
git clone https://github.com/stconno/ghost-field-kit.git
cd ghost-field-kit
python3 runtime/server.py
```

Open [the local dashboard](http://127.0.0.1:5099/matrix) on the **same computer**. Send a message to check the demo reply. Open Knowledge and try the PDF. Under AO select a priority tile, an area and Field notes. Save a test note and reopen the same area. Browser storage can persist after you stop the server. Press Ctrl+C to stop.

## Build and verify

```bash
python3 -m unittest discover -s tests -v
python3 tools/build.py
(cd dist && sha256sum -c Ghost-Link.sha256)
python3 dist/Ghost-Link.pyz preview build-preview
python3 dist/Ghost-Link.pyz verify build-preview
```

Open the generated matrix.html locally for a static preview. Use a fresh destination for each run. For the command guide run `python3 dist/Ghost-Link.pyz guide`. The build script assembles UI fragments and embeds the manual. Running zipapp directly on the builder folder skips assembly.

## What you can use

| Area | Available here | Still needed for a field build |
| --- | --- | --- |
| Dashboard | Menu, AO state map, saved notes, priorities, help PDF | Live street maps, tablet reconnect checks |
| AI | Fixed test reply or local llama.cpp chat | Verified Pi memory and retrieval implementation |
| GPS | Optional gpsd position reader | Live follow, routing and hardware checks |
| COMMS | Simulated RF display and scanner layout | Reviewed scanner driver, real receiver integration |
| Wi-Fi | Generate a unique staged hotspot profile and QR pairing card | OS integration and offline cold boot tests |
| Distribution | Python zipapp and reviewed-folder staging | Boot image, Android APK and recovery validation |

## Build path

1. [Understand the architecture and milestones](docs/architecture.md).
2. [Set up hardware, model, GPS, storage and networking](docs/build.md).
3. [Change the UI or extend the Python API](CONTRIBUTING.md).
4. [Review the builder commands](builder/GUIDE.txt) and [release checklist](docs/release.md).
5. [Check sources, dependencies and rights](NOTICE.md) before distributing changes.

Never submit personal captures, passwords, QR cards, saved locations or private databases. See [security notes](SECURITY.md).
