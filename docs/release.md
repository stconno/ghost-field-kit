# Release checklist

## Developer package

Run tests and rebuild from a clean checkout. Compare the extracted manual to the source PDF. Test the dashboard offline. The zipapp includes the builder, not the development server. Keep the source checkout for developer mode. Archive only tracked source files or the reviewed zipapp. Never archive your entire working directory.

## Master Pi export and integration

The source capture is for the maintainer's own Pi only. Back up the device independently first. From outside the repository, use the absolute path to the built archive and run its capture command as the normal ghost account, as described in [the builder guide](../builder/GUIDE.txt). Do not attach that archive to a GitHub issue or release.

1. Inspect the private copy of ghost_web.py, ghost_api.py, helper modules, live dashboard patches and dependency lists offline. Inspect service units separately. Capture skips symlinks and many file types. Replace personal paths, logs, IDs, credentials and sample locations with documented configuration.
2. Compare /health, /chat, /api/gps and map-serving behavior against the developer server. Preserve the live scanner and map code separately until verified. Use a new empty memory database. Keep personal prompts, camera tokens and model caches out.
3. Provision a matching 64-bit Pi OS test environment on spare media. Verify service paths, executable permissions, system packages, Python libraries, SSD mounts and device IDs. Rebuild the virtual environment for the target. The staging tool rejects symlinks, including standard virtual environment links. Prepare a regular-file overlay separately.
4. Assemble only the reviewed assets. Check distribution rights, record file hashes and use a second review before marking a source approved. See the guide for the exact folder layout. The stage command requires external inputs unavailable in this checkout. The approval file is an operator assertion. Checksums detect changed bytes, not malicious or incomplete inputs.
5. Prepare networking with a local console available. Confirm the country, AP support and DHCP service. Review firewall rules and prevent forwarding. Keep the credentials and private card with the device. Use fresh SSH host keys and per-device OS credentials. Do not expose an unauthenticated control interface to the internet.
6. Verify boot, SSD mount, model response, article citations, all four regional map sets, GPS freshness, scanner display and tablet reconnection with internet disconnected. Check manual opening, safe shutdown and recovery from spare media. The reference tablet is the 2023 onn. 11-inch Tablet Pro.

## Current limits

Generated files are staging inputs. No automatic root filesystem installation, system service activation, storage formatting, boot image creation, APK deployment or factory recovery is included. No release should describe these as tested until the corresponding devices pass.

## Updating the downloadable builder

Build from reviewed sources with Python 3.12 on Linux. Run the tests, create a fresh preview and verify it. Copy both dist/Ghost-Link.pyz and dist/Ghost-Link.sha256 into downloads/. Commit the pair with their source changes. Compression may differ across platforms. Compare the uncompressed members when validating a rebuild on another system. Keep credentials and generated overlays outside the checkout.
