# Zenn 用カバー（500x700）。頂点は HR スキーマの 7 テーブル、辺は宣言された外部キー 10 本（自己参照を含む）
import math
P = {'EMPLOYEES': (250, 432, 52, '従業員'), 'DEPARTMENTS': (404, 402, 38, '部門'), 'JOBS': (92, 408, 38, '職種'),
     'JOB_HISTORY': (118, 556, 38, '職務履歴'), 'LOCATIONS': (398, 552, 36, '拠点'), 'COUNTRIES': (276, 610, 32, '国'), 'REGIONS': (180, 650, 28, '地域')}
FK = [('EMPLOYEES', 'DEPARTMENTS'), ('EMPLOYEES', 'JOBS'), ('EMPLOYEES', 'EMPLOYEES'), ('DEPARTMENTS', 'EMPLOYEES'), ('DEPARTMENTS', 'LOCATIONS'),
      ('LOCATIONS', 'COUNTRIES'), ('COUNTRIES', 'REGIONS'), ('JOB_HISTORY', 'EMPLOYEES'), ('JOB_HISTORY', 'JOBS'), ('JOB_HISTORY', 'DEPARTMENTS')]
assert len(FK) == 10
HOT = {('EMPLOYEES', 'DEPARTMENTS')}  # 吹き出しの質問に答えるのに使う結合
o = []; w = o.append
w('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700" width="500" height="700" font-family="\'Noto Sans CJK JP\',\'Noto Sans JP\',\'Yu Gothic\',sans-serif">')
w('<defs><linearGradient id="bg" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="#2b3a78"/><stop offset="1" stop-color="#141a3c"/></linearGradient>'
  '<radialGradient id="sun"><stop offset="0" stop-color="#8fb4ff" stop-opacity=".28"/><stop offset="1" stop-color="#8fb4ff" stop-opacity="0"/></radialGradient>'
  '<marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="#c9d6ff"/></marker>'
  '<marker id="h" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0L10,5L0,10z" fill="#ffb347"/></marker></defs>')
w('<rect width="500" height="700" fill="url(#bg)"/>')
for x, y, r in ((455, 20, 210), (250, 440, 220), (60, 640, 150)): w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#sun)"/>')
for a, b in FK:
    x1, y1, r1, _ = P[a]; x2, y2, r2, _ = P[b]
    if a == b:
        w(f'<path d="M{x1-20},{y1-r1+3} C{x1-46},{y1-r1-38} {x1+46},{y1-r1-38} {x1+20},{y1-r1+1}" fill="none" stroke="#c9d6ff" stroke-opacity=".75" stroke-width="2" marker-end="url(#a)"/>'); continue
    d = math.hypot(x2-x1, y2-y1); ux, uy = (x2-x1)/d, (y2-y1)/d; hot = (a, b) in HOT
    k = 11 if (b, a) in FK else 0  # 往復の 2 本をずらす（向きが逆なので同じ符号で左右に分かれる）
    x1, y1, x2, y2 = x1+uy*k, y1-ux*k, x2+uy*k, y2-ux*k
    if (a, b) == ('JOB_HISTORY', 'DEPARTMENTS'):  # 従業員の円を避けて下を回す
        w('<path d="M156,561 Q300,560 374,427" fill="none" stroke="#c9d6ff" stroke-opacity=".75" stroke-width="2" marker-end="url(#a)"/>'); continue
    w(f'<line x1="{x1+ux*(r1+2):.1f}" y1="{y1+uy*(r1+2):.1f}" x2="{x2-ux*(r2+4):.1f}" y2="{y2-uy*(r2+4):.1f}" '
      + ('stroke="#ffb347" stroke-width="5" marker-end="url(#h)"/>' if hot else 'stroke="#c9d6ff" stroke-opacity=".75" stroke-width="2" marker-end="url(#a)"/>'))
for t, (x, y, r, name) in P.items():
    hot = any(t in e for e in HOT); fs = {2: 21, 3: 24, 4: 16}[len(name)] if len(name) > 1 else 21
    if t == 'REGIONS': fs = 17
    w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fffdf5" stroke="{"#ffb347" if hot else "#8fa8f0"}" stroke-width="{5 if hot else 3}"/>')
    w(f'<text x="{x}" y="{y+fs*.18:.1f}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="#1a2250">{name}</text>')
    w(f'<text x="{x}" y="{y+fs*.18+13:.1f}" text-anchor="middle" font-size="{9 if r > 50 else 7.5 if r > 30 else 7}" font-family="Consolas,\'Noto Sans Mono\',monospace" fill="#5a669c">{t}</text>')
w('<path d="M60,268 h380 a16,16 0 0 1 16,16 v24 a16,16 0 0 1 -16,16 h-50 l-14,16 l-6,-16 h-310 a16,16 0 0 1 -16,-16 v-24 a16,16 0 0 1 16,-16z" fill="#ffb347"/>')
w('<text x="250" y="303" text-anchor="middle" font-size="19" font-weight="700" fill="#1a2250">「部門ごとの平均給与を教えてください」</text>')
w('<text x="36" y="72" font-size="30" font-weight="700" fill="#fffdf5">人事データで学ぶ</text>')
w('<text x="36" y="112" font-size="27" font-weight="700" fill="#c9d6ff">NVIDIA</text>')
w('<text x="33" y="176" font-size="62" font-weight="900" fill="#fffdf5" textLength="434" lengthAdjust="spacingAndGlyphs">Auto Ontology</text>')
w('<rect x="36" y="196" width="56" height="5" fill="#ffb347"/>')
w('<text x="36" y="236" font-size="19" font-weight="500" fill="#dfe7ff">オントロジーを作り、答え、育てる</text>')
w('</svg>')
open(__file__.replace('make_cover.py', 'cover.svg'), 'w', encoding='utf-8', newline='\n').write('\n'.join(o))
