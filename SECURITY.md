# Security and privacy

Use synthetic data in public reports. Never include raw captures, GPS tracks, Wi-Fi credentials, QR cards, database files, keys or live screenshots containing personal details. The ignore list is only a convenience. Inspect every staged file with git diff --cached before committing.

The desktop server binds to loopback. Leave it there. The historical Flask prototype listens on all interfaces and should only be inspected in isolation. The generated hotspot configuration is unvalidated and can displace an existing connection if applied. Do not apply it to a working kit over SSH.

If credentials are accidentally published, revoke and replace them immediately. Removing a file in a later commit does not remove it from earlier Git history. Report vulnerabilities privately to the maintainer. Do not post secrets in issues.
