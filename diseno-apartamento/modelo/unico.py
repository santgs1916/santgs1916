"""Junta toda la página en un solo archivo, apartamento.html, que se abre con doble clic y sin internet.

uso: python modelo/unico.py
"""
import base64
import json
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
WEB = AQUI / 'web'


def modulo(texto):
    return 'data:text/javascript;base64,' + base64.b64encode(texto.encode()).decode()


def main():
    html = (WEB / 'index.html').read_text()
    # cada módulo queda como una dirección data: dentro del mapa de importación
    mapa = {'three-core': modulo((WEB / 'lib/three.core.min.js').read_text()),
            'three': modulo(re.sub(r'(["\'])\./three\.core\.min\.js\1', '"three-core"', (WEB / 'lib/three.module.min.js').read_text()))}
    for f in sorted((WEB / 'js').glob('*.js')):
        mapa['apto/' + f.name] = modulo(re.sub(r"from '\./([\w.]+)'", r"from 'apto/\1'", f.read_text()))
    datos = []
    for f in sorted([*(WEB / 'datos').iterdir(), *(WEB / 'luz').iterdir(), *(WEB / 'tex').iterdir(), *(WEB / 'img').iterdir()]):
        if f.suffix in ('.json', '.jpg'):
            datos.append(f'<script type="text/plain" id="f:{f.relative_to(WEB)}">{base64.b64encode(f.read_bytes()).decode()}</script>')
    n = html.count('<script type="importmap">')
    html = re.sub(r'<script type="importmap">.*?</script>', lambda _: '<script type="importmap">' + json.dumps({'imports': mapa}) + '</script>', html, flags=re.S)
    fin = '<script type="module" src="./js/principal.js"></script>'
    assert n == 1 and html.count(fin) == 1
    arranque = """<script type="module">
import { BASE } from 'apto/datos.js';
BASE.dentro = new Proxy({}, { get: (_, r) => document.getElementById('f:' + r)?.textContent });
await import('apto/principal.js');
</script>"""
    html = html.replace(fin, '\n'.join(datos) + '\n' + arranque)
    sal = AQUI / 'apartamento.html'
    sal.write_text(html)
    print(sal.name, round(sal.stat().st_size / 1e6, 1), 'MB,', len(datos), 'archivos y', len(mapa), 'módulos dentro')


if __name__ == '__main__':
    main()
