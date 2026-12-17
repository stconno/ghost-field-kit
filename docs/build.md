# Build and integration guide

## 1. Choose a target

Use a Linux workstation for the first run. For bench testing use a separate Pi 5, appropriate power and cooling, spare boot media and a dedicated NVMe SSD. The reference setup uses 8 GB RAM and a 1 TB SSD, a USB M9N GNSS receiver with antenna, and an onn. 11-inch tablet. The tablet is a browser client. Radios are optional. Follow the [Raspberry Pi setup guide](https://www.raspberrypi.com/documentation/computers/getting-started.html) on spare media. Do not erase a working installation.

Install Git and Python 3.11 or newer. From the project root run the README demo and tests. Use the same Python interpreter for building and testing. The standard library supplies all Python dependencies for this path.

## 2. Optional offline AI

Obtain [llama.cpp](https://github.com/ggml-org/llama.cpp) and a compatible [Qwen3-4B GGUF](https://huggingface.co/Qwen/Qwen3-4B-GGUF). Choose a quantization appropriate for your RAM. The reference uses Q4_K_M. Record the source revision, license and checksum. Store weights outside Git. Follow the upstream [server build instructions](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md). After installing the executable on PATH, substitute your local file below.

```bash
llama-server -m "$HOME/models/Qwen3-4B-Q4_K_M.gguf" --host 127.0.0.1 --port 8081 -c 4096 -t 4 --parallel 1 --alias ghost-qwen
```

In a second terminal at the repository root run `python3 runtime/server.py --model`. Check System for local model mode. Ask a short question. A failed health check should show limited service. The adapter sends a single message per request. It has no chat memory or document retrieval. Stop both processes with Ctrl+C.

## 3. Optional GPS

Connect the GNSS receiver and configure [gpsd](https://gpsd.gitlab.io/gpsd/) for your device. Identify the receiver by its stable USB identifier when possible. Check for a TPV record with a fix in `gpspipe -w` locally. Do not post that output. Start `python3 runtime/server.py --gpsd` or combine both flags. Open NAV. The adapter reads [gpsd JSON](https://gpsd.gitlab.io/gpsd/gpsd_json.html) at loopback port 2947 and converts speed to mph and mean sea level altitude to feet if provided. It does not validate fix age. Do not depend on the test display for navigation.

## 4. Prepare offline data

Use [Kiwix](https://kiwix.org/en/) and the [ZIM catalog](https://download.kiwix.org/zim/) for local reading. Test one archive before a large transfer. Review the [historical inventory](Ghost_Field_Kit_Offline_Inventory.pdf) as a planning snapshot only. Verify actual title, size and date. A future search adapter should return the source article and handle missing archives explicitly.

For detailed mapping see [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/), [PMTiles](https://docs.protomaps.com/pmtiles/) and [OpenStreetMap attribution](https://www.openstreetmap.org/copyright). Keep regional tiles, compatible styles, sprites, fonts and licenses together on separate storage. Test HTTP 206 range requests and label rendering offline before adding follow mode. The built-in SVG selects areas only.

## 5. Generate network files

After building, run the following from the checkout. The destination should be a fresh directory outside Git.

```bash
python3 dist/Ghost-Link.pyz network "$HOME/ghost-bench"
python3 dist/Ghost-Link.pyz verify "$HOME/ghost-bench"
```

The folder contains a private pairing card and a proposed rootfs overlay with NetworkManager, dnsmasq and systemd configuration. It does not enable Wi-Fi or install packages. The HTTP 5099 demo stays on loopback. The pairing card requires a separate Pi web service listening on the kit network at port 5000. Review [release requirements](release.md) before using an overlay.
