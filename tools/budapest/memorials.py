"""Memorials and works of art that the map has as points. Mapped (g.json, mapdata.py): place, kind, name, inscription, for one in two the material.
Plaques go to the nearest wall (plates.py draws them, bake_city.gd moves them off windows); what stands alone becomes a stele, stone, obelisk, carved wooden post, flag
memorial or sculpture (prop_kit.gd). Guessed: all sizes and forms, the material where it is missing, and that a work of art without a kind is an abstract sculpture.
The Shoes on the Danube stand along the edge of the quay, sixty pairs over 40 m as published."""
import math, re
FIGURE = ('statue', 'bust', 'statue;relief', 'figurine'); FLAT = ('plaque', 'relief')
KINDS = ['memstone', 'stele', 'warmem', 'obelisk', 'kopjafa', 'flagmem', 'sculp_a', 'sculp_b', 'sculp_c', 'stolper', 'szekely', 'shoes1', 'shoes2', 'boulder', 'memcross', 'zerokm']; DONE = {736140407}; WOMAN = re.compile('anya|nő\\b|női|lány|leány|asszony|vénusz|akt|táncos|múzsa|nimf|fürdőző|család', re.I)
NONE = re.compile(r'\b(fa|fája|emlékfa|park|kert|liget|kút|kútja|forrás|híd|falfestmény|graffiti)\b', re.I); WALL = re.compile('tábla|dombormű|relief|plakett', re.I); HERO = re.compile('világháború|hősi|hősök|honvéd|áldozat|1914|1918|1956|56-os|Trianon|vértanú', re.I)


def figure(t): return t.get('artwork_type') in FIGURE or 'statue' in t.get('memorial', '') or 'bust' in t.get('memorial', '') or 'Turul' in t.get('name', '')      # monuments.py gives these their form


def mine(t): return 'building' not in t and (t.get('historic') in ('memorial', 'monument') or t.get('tourism') == 'artwork' or t.get('natural') in ('stone', 'rock')) and not figure(t)


def kind(t, wall):
    """form of a memorial; wall: it is mapped on or right before a house"""
    m, a, n, mat = t.get('memorial', ''), t.get('artwork_type', ''), t.get('name', ''), t.get('material', '')+t.get('description', '').lower()
    if t.get('natural') in ('stone', 'rock') and not m and not t.get('historic'): return None if wall else 'boulder'
    if m == 'stolperstein': return 'stolper'
    if 'Cipők a Duna' in n: return 'shoes'
    if 'kilométerkő' in n: return 'zerokm'
    if 'Szabadság-szobor' in n or t.get('_id') in DONE: return None      # by hand
    if t.get('level', '0') not in ('0', '') or a in ('mural', 'graffiti', 'painting', 'street_art', 'sgraffito', 'mosaic', 'fountain', 'architecture', 'installation') or t.get('indoor') == 'yes' or t.get('location') == 'indoor': return None
    if wall: return 'plaque' if m == 'plaque' or a == 'plaque' or WALL.search(n) or not m and t.get('historic') == 'memorial' else 'relief' if m == 'relief' or a == 'relief' else None if t.get('tourism') == 'artwork' and not m else 'plaque'
    if a == 'szekely_gate' or re.search('székely ?kapu', n, re.I): return 'szekely'
    if 'kopjafa' in (n+mat).lower() or 'wood' in mat and t.get('historic') == 'memorial': return 'kopjafa'
    if re.search('országzászló|zászló', n, re.I): return 'flagmem'
    if m == 'cross' or re.search('kereszt', n, re.I): return 'memcross'
    if m == 'obelisk' or re.search('obeliszk', n, re.I): return 'obelisk'
    if m == 'war_memorial' or m in ('', 'stele', 'column', 'monument') and t.get('historic') and HERO.search(n): return 'warmem'
    if m in ('stele', 'column', 'khachkar', 'tombstone'): return 'stele'
    if m in FLAT or m in ('stone', 'yes', 'memorial', 'grave') or a in ('stone', 'plaque', 'relief') or not m and t.get('historic') == 'memorial': return None if NONE.search(n) and not m else 'memstone'
    if not wall and WOMAN.search(n): return 'sculp_c'
    if m == 'sculpture' or a in ('sculpture', '') and t.get('tourism') == 'artwork': return None if a == '' and not (n or mat) or NONE.search(n) else 'sculp_b' if re.search('stone|marble|limestone|granite|concrete', mat) else 'kopjafa' if 'wood' in mat else 'sculp_a' if re.search('steel|metal|alumin|iron', mat) else None
    return None


def shoes(p, edge, at):
    """[(kind, x, z, yaw)] along the edge of the quay, at: line of the bank"""
    v = edge.project(p); out = []
    for k in range(60):
        u = v-20+k*40/59+((k*37) % 11-5)*.018
        a, b = (edge.interpolate(u+o) for o in (-.5, .5)); d = (b.x-a.x, b.y-a.y); L = math.hypot(*d); q = edge.interpolate(u); n = (-d[1]/L, d[0]/L); s = 1 if (p.x-q.x)*n[0]+(p.y-q.y)*n[1] >= 0 else -1; w = -.02+((k*53) % 7)*.04      # on the coping, build_data.embankment
        out.append((('shoes1', 'shoes2')[k*7 % 3 % 2], q.x+n[0]*s*w, q.y+n[1]*s*w, math.atan2(-n[0]*s, -n[1]*s)+((k*29) % 13-6)*.07))
    return out
