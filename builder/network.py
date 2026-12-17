from manual import dashboard
import os
from pathlib import Path
from qrencoder import QRCode, QRErrorCorrectLevel
import uuid,secrets,zipfile,sys
def qr(text):
    code=QRCode(5,QRErrorCorrectLevel.M)
    code.addData(text)
    code.make()
    n=code.getModuleCount()
    path=''.join(f'M{x+4} {y+4}h1v1h-1z' for y in range(n) for x in range(n) if code.isDark(y,x))
    return f'<svg width="225" height="225" viewBox="0 0 {n+8} {n+8}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/><path d="{path}"/></svg>'
def network(out):
    r=out/'rootfs'
    def put(name,text):
        p=r/name
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('x') as f:f.write(text)
        return p
    ssid='Ghost-'+secrets.token_hex(4)
    key=secrets.token_hex(10)
    url='http://10.42.0.1:5000/matrix'
    conf=put('etc/NetworkManager/system-connections/Ghost.nmconnection',f"""[connection]
id={ssid}
uuid={uuid.uuid4()}
type=wifi
interface-name=wlan0
autoconnect=true
autoconnect-priority=999
autoconnect-retries=0
[wifi]
mode=ap
band=bg
ssid={ssid}
ap-isolation=1
[wifi-security]
key-mgmt=wpa-psk
proto=rsn;
pairwise=ccmp;
group=ccmp;
psk={key}
[ipv4]
method=manual
address1=10.42.0.1/24
never-default=true
[ipv6]
method=disabled
""")
    conf.chmod(0o600)
    put('etc/ghost/dhcp.conf',"""port=0
interface=wlan0
bind-dynamic
dhcp-range=10.42.0.20,10.42.0.180,255.255.255.0,12h
dhcp-option=option:router
dhcp-option=option:dns-server
dhcp-authoritative
dhcp-leasefile=/run/ghost-dhcp/leases
""")
    unit=put('etc/systemd/system/ghost-dhcp.service',"""[Unit]
Description=Ghost local DHCP
After=NetworkManager.service
Wants=NetworkManager.service
[Service]
Type=simple
RuntimeDirectory=ghost-dhcp
ExecStartPre=/usr/sbin/dnsmasq --test --conf-file=/etc/ghost/dhcp.conf
ExecStart=/usr/sbin/dnsmasq --keep-in-foreground --conf-file=/etc/ghost/dhcp.conf
Restart=on-failure
RestartSec=5
[Install]
WantedBy=multi-user.target
""")
    wants=unit.parent/'multi-user.target.wants'
    wants.mkdir(exist_ok=True)
    os.link(unit,wants/unit.name)
    put('etc/hostname',ssid.lower()+'\n')
    with zipfile.ZipFile(sys.argv[0]) as z:
        put('opt/ghost-tablet/matrix.html',dashboard(z,r/'opt/ghost-tablet'))
    wifi=qr(f'WIFI:T:WPA;S:{ssid};P:{key};;')
    (out/'PAIRING-PRIVATE.html').write_text(f"""<!doctype html><meta charset=utf-8><title>Ghost • Pair tablet</title>
<style>body{{font:17px system-ui;text-align:center;color:#241434;margin:6vh auto;max-width:800px}}section{{display:inline-block;vertical-align:top;margin:12px;border:2px solid #633392;border-radius:16px;padding:10px;width:310px}}b{{display:block}}p{{line-height:1.5}}</style>
<h1>GHOST / Tablet setup</h1><p>Power on the kit. Scan these codes in order.</p>
<section><h2>01 · Join Wi-Fi</h2>{wifi}<b>{ssid}</b><p>{key}</p></section>
<section><h2>02 · Open Ghost</h2>{qr(url)}<b>Save to your home screen</b><p>{url}</p></section>
<p>Stay connected without internet. Keep this card private.<br>Requires a configured Pi running the dashboard.</p>""")
