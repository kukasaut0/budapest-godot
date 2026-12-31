"""Re-point the vendored godot-osm-city tables from Dhaka to Budapest. usage: localize.py <project>"""
import re, sys
from pathlib import Path
W = Path(sys.argv[1])/'scripts/world'
p = W/'geojson_projector.gd'; s = p.read_text()
s = s.replace('ORIGIN_LAT := 23.7575', 'ORIGIN_LAT := 47.4975').replace('ORIGIN_LON := 90.3800', 'ORIGIN_LON := 19.0550'); p.write_text(s)
p = W.parent.parent/'assets/shaders/shop_table.gdshaderinc'; s = p.read_text()   # muted Central European shopfronts
def hues(name, cols):
    global s
    s, n = re.subn(r'(?s)(const vec3 '+name+r'\[SHOP_TYPE_COUNT\] = \{\n).*?\n(\s*\})', lambda m: m[1]+',\n'.join('\tvec3(%.2f, %.2f, %.2f)' % c for c in cols)+'\n'+m[2], s); assert n == 1, name
hues('SHOP_SHUTTER_HUE', [(.16,.13,.10),(.20,.19,.17),(.30,.30,.30),(.14,.10,.09),(.09,.14,.11),(.12,.15,.12),(.10,.12,.17),(.20,.11,.10),(.22,.10,.08),(.24,.23,.22)])
hues('SHOP_SIGN_HUE', [(.32,.20,.10),(.12,.16,.26),(.08,.24,.14),(.24,.10,.12),(.42,.32,.14),(.38,.18,.10),(.10,.18,.34),(.30,.28,.26),(.36,.09,.08),(.22,.22,.22)])
p.write_text(s)
p = W/'districts.gd'; s = p.read_text()
def block(name, body):
    global s
    n = re.subn(r'(?ms)^const '+name+r'(: Array)? := ?[\[{].*?^[\]}]\n|^const '+name+r': Array = \[.*?^\]\n', lambda m: body+'\n', s); assert n[1] == 1, (name, n[1]); s = n[0]
D = [ # name, style, palette, commercial, weather, land value, density, age, polygon
 ('Hegyvidék', 7, 3, .10, .22, .90, .25, .50, [47.5100,19.0086, 47.5084,19.0209, 47.5061,19.0248, 47.4950,19.0238, 47.4953,19.0262, 47.4883,19.0304, 47.4881,19.0263, 47.4864,19.0228, 47.4850,19.0220, 47.4828,19.0228, 47.4854,19.0178, 47.4838,19.0198, 47.4839,19.0165, 47.4828,19.0138, 47.4846,19.0095, 47.4838,19.0052, 47.4810,19.0044, 47.4822,18.9995, 47.4812,18.9931, 47.4785,18.9921, 47.4763,18.9870, 47.4810,18.9800, 47.4813,18.9781, 47.4789,18.9780, 47.4795,18.9758, 47.4761,18.9703, 47.4823,18.9637, 47.4863,18.9551, 47.4843,18.9523, 47.4824,18.9471, 47.4870,18.9415, 47.4884,18.9417, 47.4915,18.9359, 47.4979,18.9399, 47.4970,18.9446, 47.4993,18.9455, 47.5012,18.9439, 47.5035,18.9441, 47.5071,18.9339, 47.5124,18.9383, 47.5125,18.9399, 47.5171,18.9429, 47.5175,18.9448, 47.5226,18.9353, 47.5207,18.9335, 47.5222,18.9269, 47.5243,18.9280, 47.5246,18.9304, 47.5226,18.9353, 47.5336,18.9348, 47.5269,18.9467, 47.5257,18.9473, 47.5279,18.9496, 47.5282,18.9523, 47.5247,18.9577, 47.5202,18.9730, 47.5173,18.9967]),   # official XII district boundary (OSM)
 ('Várnegyed', 1, 2, .25, .22, .92, .55, .95, [47.5075,19.0270, 47.5060,19.0335, 47.5015,19.0368, 47.4925,19.0425, 47.4920,19.0375, 47.4985,19.0320, 47.5050,19.0255]),
 ('Víziváros', 1, 2, .35, .38, .75, .75, .80, [47.5150,19.0290, 47.5150,19.0400, 47.4985,19.0420, 47.5015,19.0368, 47.5060,19.0335, 47.5075,19.0270]),
 ('Gellérthegy-Tabán', 7, 3, .08, .25, .85, .25, .55, [47.4925,19.0220, 47.4925,19.0480, 47.4840,19.0510, 47.4800,19.0400, 47.4800,19.0220]),
 ('Belváros', 1, 2, .75, .35, .88, .92, .92, [47.4990,19.0450, 47.4980,19.0545, 47.4930,19.0610, 47.4870,19.0600, 47.4860,19.0555]),
 ('Lipótváros', 1, 2, .60, .30, .92, .85, .85, [47.5140,19.0440, 47.5115,19.0540, 47.4980,19.0545, 47.4990,19.0450]),
 ('Terézváros', 1, 2, .60, .42, .80, .92, .88, [47.5115,19.0540, 47.5160,19.0680, 47.5130,19.0760, 47.4980,19.0560]),
 ('Erzsébetváros', 1, 2, .60, .55, .62, .97, .90, [47.4980,19.0560, 47.5130,19.0760, 47.5060,19.0850, 47.4990,19.0830, 47.4940,19.0600]),
 ('Józsefváros', 1, 2, .40, .62, .45, .92, .88, [47.4940,19.0600, 47.4990,19.0830, 47.4960,19.0890, 47.4800,19.0890, 47.4860,19.0680, 47.4900,19.0620]),
 ('Ferencváros', 1, 2, .35, .50, .50, .80, .75, [47.4880,19.0590, 47.4860,19.0680, 47.4800,19.0890, 47.4710,19.0890, 47.4710,19.0660, 47.4830,19.0580]),
 ('Újlipótváros', 0, 0, .40, .32, .82, .85, .55, [47.5230,19.0460, 47.5230,19.0660, 47.5115,19.0560, 47.5140,19.0440]),
 ('Városliget', 5, 6, .10, .25, .85, .15, .80, [47.5210,19.0760, 47.5180,19.0890, 47.5090,19.0880, 47.5130,19.0760]),
 ('Újbuda', 0, 0, .30, .38, .65, .65, .55, [47.4840,19.0510, 47.4800,19.0400, 47.4800,19.0220, 47.4710,19.0220, 47.4710,19.0600])]
f = lambda i: ', '.join(f'"{d[0]}": {d[i]}' for d in D)
block('_DISTRICTS', 'const _DISTRICTS: Array = [\n'+''.join('\t{"name": "%s", "style": %d, "pal": %d, "floors": [2, 5, 7], "commercial": %s, "weather": %s, "poly": %s},\n' % (d[0], d[1], d[2], d[3], d[4], d[8]) for d in D)+']')
for n, i in (('_LAND_VALUE', 5), ('_URBAN_DENSITY', 6), ('_BUILDING_AGE', 7)): block(n, 'const %s := {%s}' % (n, f(i)))
block('_LANDMARKS', 'const _LANDMARKS: Array = []   # Budapest landmarks come from OSM 3D parts + tools/budapest')
s = re.sub(r'(?s)const _DEFAULT_DISTRICT := \{.*?\}', 'const _DEFAULT_DISTRICT := {"name": "Budapest", "style": STYLE_RCC, "pal": PAL_WARM,\n\t"floors": [2, 4, 7], "commercial": 0.2, "weather": 0.4, "poly": []}', s, count=1)
# Budapest facade palettes: Habsburg ochre, cream stucco, sandstone, dusty rose, grey-green
PAL = [[0xD9CBAE,0xCFC0A2,0xE3D8C2,0xC9BBA0,0xD6C49A,0xBFB5A2,0xDDD3C4,0xC8B08C],None,
 [0xE2CF9C,0xD8BC7A,0xE8DCC0,0xCDBB98,0xDCC8A4,0xC9B79C,0xD9B08C,0xE4D6B4,0xBDB29C,0xD2A98E,0xC4C0A6,0xB8A88E,0xE6DDCB,0xCFA868],
 [0xEFE6D4,0xE8DAB8,0xE2CFA0,0xDCD0BC,0xD8C2A2,0xEDE6DA],None,None,[0xD9CDB2,0xCFC2A6,0xE2D6BC,0xC7B793,0xD8C08C,0xB98F6E]]
a, b = s.index('const _PALETTES'), s.index(']\n', s.index('const _PALETTES')); body = s[a:]; end = body.index('\n]\n')
rows = re.findall(r'(?s)\t\[(0x.*?)\]', body[:end]); assert len(rows) == 9
rows = ['['+(', '.join('0x%06X' % v for v in PAL[i]) if i < len(PAL) and PAL[i] else r)+']' for i, r in enumerate(rows)]
s = s[:a]+'const _PALETTES: Array = [\n\t'+',\n\t'.join(rows)+',\n]\n'+body[end+3:]; p.write_text(s)
