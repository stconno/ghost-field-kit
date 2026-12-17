# Customize Ghost Field Kit

Start from a fork or a local clone. Create a topic branch with `git switch -c customize-dashboard`. Run the README demo before editing so you know what changed. Keep deployments on separate media.

## First change

1. Open [ui/tablet.html](ui/tablet.html) and find the text “Ask Ghost…”. Change the placeholder and save.
2. Restart `python3 runtime/server.py`, then refresh the page. The project assembles the tablet UI on startup.
3. Try Connection and Return to chat with a draft. Open Knowledge and check that the user manual still opens.
4. Run `python3 -m unittest discover -s tests -v` and `python3 tools/build.py`. Review `git diff`. Commit the source, not generated pairing cards or device files.

## Source map

| File | Change here |
| --- | --- |
| [ui/tablet.html](ui/tablet.html) | Connection retries, GPS fields, message composer, offline manual buttons and related CSS |
| [builder/matrix.html](builder/matrix.html) | Base theme, header, sections, regional lists, state priorities, local notes, RF simulation |
| [ui/states.svg](ui/states.svg) | State outlines, labels and schematic insets. Preserve data-state attributes |
| [runtime/server.py](runtime/server.py) | Development HTTP handlers, local chat and GPS adapters |
| [builder/network.py](builder/network.py) | Proposed AP, DHCP and private pairing card. Change the subnet, lease range, card URL and UI instructions together |
| [builder/manual.py](builder/manual.py) | PDF name, checksum and embedding. Update the digest after approving a replacement PDF |
| [builder/__main__.py](builder/__main__.py) | Builder commands, staging checks and manifest |
| [tools/build.py](tools/build.py) | Approved zipapp input list and template expansion |
| [tests/test_kit.py](tests/test_kit.py) | Hardware-free acceptance tests |

## Developer HTTP interface

The server accepts requests on 127.0.0.1 only. Use the exact address printed at startup. Requests with a mismatched Host or Origin are rejected. No authentication or TLS is implemented.

| Request | Response |
| --- | --- |
| GET /matrix | Dashboard with embedded manual |
| GET /health | service, status, memory, knowledge and mode. Demo health only confirms the adapter |
| POST /chat | JSON message string in, reply string out. Body limit 16 KiB. Invalid requests return 400, unavailable model returns 503 |
| GET /api/gps | fix false when unavailable. Otherwise lat and lon, optionally speed_mph and alt_ft |

For new integrations, start with an explicit unavailable state and a fixture containing synthetic data. Keep optional hardware imports out of the default path. Document units, timeout behavior and recovery. Avoid automatic retries of commands that may already have reached a device.

## Submitting changes

Explain what changed, list tests run and distinguish simulation from real hardware. Crop identifiers and location data from screenshots. Before opening a pull request, check [security guidance](SECURITY.md) and [project notices](NOTICE.md).
