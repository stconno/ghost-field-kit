import base64,hashlib
NAME='Ghost_Interface_User_Manual.pdf'
def dashboard(z,dest):
    pdf=z.read(NAME)
    if hashlib.sha256(pdf).hexdigest()!='e77b583b2abd0b894a5f0ad67339352338c33569984e4490ac6365026d312ba6':
        raise ValueError('Manual checksum failed')
    html=z.read('matrix.html').decode()
    if html.count('GHOST_MANUAL_DATA')!=1: raise ValueError('Missing manual slot')
    dest.mkdir(parents=True,exist_ok=True)
    with (dest/NAME).open('xb') as f: f.write(pdf)
    return html.replace('GHOST_MANUAL_DATA',base64.b64encode(pdf).decode('ascii'))
