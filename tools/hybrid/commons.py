"""Wikimedia Commons through its public API, one request at a time, with a generic user agent."""
import json, re, time, urllib.parse, urllib.request
INSIDE = re.compile(r'interior|inside|bels[őo]|staircase|plaque|fortepan|19[0-7]\d|18\d\d|logo|\.(pdf|tif|svg|png|ogg|webm|stl)|mosaic|mozaik|ceiling|map|plan', re.I)


def get(u, tries=5):
    for t in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'generic-client/1.0'}), timeout=60).read()
            if b'too-busy' not in b[:400]: return b
        except Exception as e:
            if getattr(e, 'code', 0) not in (429, 500, 502, 503, 504): return None
        time.sleep(4*(t+1))


def api(host, **q):
    b = get(f'https://{host}/w/api.php?'+urllib.parse.urlencode(dict(q, format='json'))); return json.loads(b) if b else {}
