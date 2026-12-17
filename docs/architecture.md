# From first dashboard to field kit

The repository history is an import of available milestones. It does not reproduce the original development dates or private Pi history.

1. [V1](../archive/v1) used Flask and psutil for host telemetry. This historical prototype binds all interfaces on port 3000. Keep it off shared networks. It is not part of the modern build.
2. Matrix moved the controls to a tablet page with an expandable sidebar, RF animation, offline state outlines and device-local notes.
3. The separate Master Pi added Qwen, Kiwix searches, local maps, live GPS and scanner controls. Its current source still needs a reviewed export. Do not infer support in the family build from the manual's architecture page.
4. Ghost Link 0.2 added the pairing card, network staging and manual. The development server in this repository lets contributors test chat and GPS contracts separately.

## Code that runs here

```mermaid
flowchart TD
  A["Browser on the development computer"] <-->|HTTP 5099| B["runtime/server.py"]
  B --> C["Static dashboard and embedded manual"]
  B --> D["Demo reply by default"]
  B <-->|Optional local HTTP 8081| E["llama-server"]
  B <-->|Optional local TCP 2947| F["gpsd"]
  A --> G["Browser notes and priorities"]
```

## Intended Pi deployment

The tablet joins a private WLAN and opens /matrix on 10.42.0.1 port 5000. The Pi web layer serves the UI and routes requests to the API on 3000. The API can consult memory and the Kiwix service on 8086 before asking llama-server on 8081 for a reply. Keep internal services private. The planned browser map reads PMTiles via HTTP byte ranges from SSD storage. The reference zones are NY, VT, OH and FL. Nationwide data coverage is a goal.

The M9N uses gpsd. The Uniden BCD996P2 uses a separate USB serial link. The CB is standalone. SDR reception, scanner GPS forwarding, camera support and APK deployment are future work. See the [manual, page 14](../builder/Ghost_Interface_User_Manual.pdf#page=14) for the full diagram.

## Where data lives

The developer server creates a temporary preview and removes it on normal exit. It does not save prompts or access a memory database. Browser notes are scoped to site, state and area. A model process may log its own requests. Treat those logs as private. Keep all device-specific data outside the checkout.
