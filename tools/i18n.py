#!/usr/bin/env python3
"""Rebuild the language files for ร้านยาทันใจ (Rx, Please!).

Thai is the source language: every Thai string in index.html is wrapped as TX('ไทย') or TF('ไทย {0}', x).
i18n/strings.json maps each Thai string to {"en": ..., "zh": ..., "ja": ...} (zh = Traditional Chinese).

    python3 tools/i18n.py          # rebuild i18n/en.js, zh.js, ja.js and list strings that still need translating
    python3 tools/i18n.py --check  # also list Thai text in index.html that is not wrapped in TX()/TF()

New strings with no translation fall back to Thai in the game, so add them to strings.json and run this again.
"""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
script = re.sub(r'/\*.*?\*/', '', max(re.findall(r'<script>(.*?)</script>', html, re.S), key=len), flags=re.S)
lit = r"""(?:"((?:\\.|[^"\\])*)"|'((?:\\.|[^'\\])*)')"""
keys = []
for m in re.finditer(r'\bT[XF]\(\s*' + lit, script):
    raw = m.group(1) if m.group(1) is not None else m.group(2)
    k = json.loads('"' + raw.replace("\\'", "'").replace('"', '\\"').replace('\\\\"', '\\"') + '"') if '\\' in raw else raw
    if k not in keys: keys.append(k)
S = json.load(open(os.path.join(ROOT, 'i18n/strings.json'), encoding='utf-8'))
missing = [k for k in keys if k not in S or not all(S[k].get(l) for l in ('en', 'zh', 'ja'))]
unused = [k for k in S if k not in keys]
for l in ('en', 'zh', 'ja'):
    d = {k: S[k][l] for k in keys if k in S and S[k].get(l) and S[k][l] != k}
    with open(os.path.join(ROOT, f'i18n/{l}.js'), 'w', encoding='utf-8') as f:
        f.write(f'/* ร้านยาทันใจ · Rx, Please! — {l} strings, built by tools/i18n.py from i18n/strings.json. Keys are the Thai source text. */\n')
        f.write('window.RZ_TR=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'{len(keys)} strings in index.html · {len(missing)} need translating · {len(unused)} unused in strings.json')
for k in missing: print('  MISSING:', k)
if '--check' in sys.argv:
    body = re.sub(r'\bT[XF]\(\s*' + lit, '', script)
    for line in body.splitlines():
        if re.search(r'[฀-๿]', line): print('  NOT WRAPPED:', line.strip()[:120])
