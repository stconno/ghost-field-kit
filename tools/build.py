"""Create a repeatable Python zipapp using only the reviewed source list."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ('GUIDE.txt', 'THIRD_PARTY.txt', 'Ghost_Interface_User_Manual.pdf', '__main__.py',
           'manual.py', 'matrix.html', 'network.py', 'qrencoder.py')


def build(dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(dest, 'w') as archive:
        for filename in SOURCES:
            path = ROOT / 'builder' / filename
            if path.is_symlink():
                raise ValueError('Unexpected symlink: ' + filename)
            data = path.read_bytes()
            if filename == 'matrix.html':
                for part in ('states.svg', 'tablet.html'):
                    source = ROOT / 'ui' / part
                    key = ('@@' + part + '@@').encode()
                    if source.is_symlink() or data.count(key) != 1:
                        raise ValueError('Missing or invalid UI part: ' + part)
                    data = data.replace(key, source.read_bytes())
            archive.writestr(ZipInfo(filename), data, ZIP_DEFLATED)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    dest.with_suffix('.sha256').write_text(f'{digest}  {dest.name}\n')
    return dest


if __name__ == '__main__':
    print(build(ROOT / 'dist/Ghost-Link.pyz'))
