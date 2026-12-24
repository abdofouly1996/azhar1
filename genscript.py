#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني نص الشرح الصوتي (٤ مقاطع على حدود الفقرات) من صفحة الدرس.

- يشيل مربع التدريبات (مش في الصوت) والآيات لو audio_aya = false.
- العناوين تاخد وقفة، ومابنكررهاش لو الفقرة اللي بعدها بتبدأ بنفس كلامها.
- التقطيع عند نهاية جملة حقيقية (. ! ؟ ؛ ») مش عند النقطتين.
"""
import re, sys, html, json
from build import render_ayat

def cut_drills(s):
    while True:
        i = s.find('<div class="drills">')
        if i < 0:
            return s
        j = i + len('<div class="drills">')
        depth = 1
        while depth and j < len(s):
            no = s.find('<div', j)
            nc = s.find('</div>', j)
            if nc < 0:
                return s[:i]
            if 0 <= no < nc:
                depth += 1
                j = no + 4
            else:
                depth -= 1
                j = nc + 6
        s = s[:i] + ' ' + s[j:]

def blocks(body, audio_aya=True):
    out = []
    body = cut_drills(body)
    if not audio_aya:
        body = re.sub(r'<div class="aya">.*?<span class="ref">.*?</span></div>', ' ', body, flags=re.S)
    for m in re.finditer(r'<h2>(.*?)</h2>|<p>(.*?)</p>|<li>(.*?)</li>', body, re.S):
        kind = 'h' if m.group(1) else ('p' if m.group(2) else 'li')
        txt = next((g for g in m.groups() if g), '')
        txt = re.sub(r'<span class="n">.*?</span>', '', txt)
        txt = re.sub(r'<span class="ref">.*?</span>', '', txt)
        txt = re.sub(r'<[^>]+>', ' ', txt)
        txt = html.unescape(txt)
        txt = re.sub(r'\s+', ' ', txt).strip()
        txt = re.sub(r'\uFD3F[^\uFD3E]*\uFD3E', ' . ', txt).strip()
        txt = re.sub(r'\s+([.،؛:])', r'\1', txt)
        if txt:
            out.append((kind, txt))
    clean = []
    for i, (k, t) in enumerate(out):
        if k == 'h' and i + 1 < len(out) and out[i+1][1].startswith(t):
            continue
        clean.append((k, t))
    return [t + (' .' if k == 'h' else '') for k, t in clean]

BREAK = ('.', '!', '؟', '؛', '»')

def split4(parts, aim_lo=550, hi=1150):
    cs = []
    for p in parts:
        for c in re.split(r'(?<=[.!؟؛،:])\s*', p):
            c = c.strip()
            if c:
                cs.append((c, c.endswith(BREAK)))
    n = len(cs)
    L = [len(c[0]) + 1 for c in cs]
    pre = [0]
    for x in L:
        pre.append(pre[-1] + x)
    total = pre[-1]
    aim = total / 4.0
    INF = float('inf')
    PEN = 4000.0
    dp = [[INF] * (n + 1) for _ in range(5)]
    cut = [[0] * (n + 1) for _ in range(5)]
    dp[0][0] = 0
    for k in range(1, 5):
        for i in range(k, n + 1):
            for j in range(k - 1, i):
                seg = pre[i] - pre[j]
                over = max(0, seg - hi)
                pen = 0.0 if cs[i-1][1] else PEN
                cost = dp[k-1][j] + (seg - aim) ** 2 + pen + 40.0 * over * over
                if cost < dp[k][i]:
                    dp[k][i] = cost
                    cut[k][i] = j
    idx = [n]
    i = n
    for k in range(4, 0, -1):
        i = cut[k][i]
        idx.append(i)
    idx.reverse()
    return [' '.join(c[0] for c in cs[idx[k]:idx[k+1]]) for k in range(4)]

def build(html_path, meta, out_path):
    body = render_ayat(open(html_path, encoding='utf-8').read())
    bs = blocks(body, meta.get('audio_aya', True))
    intro = 'الدرس %s في %s: %s.' % (meta.get('n'), meta.get('subject', ''), meta.get('title', ''))
    outro = 'وكده نكون خلصنا %s. راجع الدرس مكتوب، وحل الأسئلة الخمسة اللي تحت الشرح.' % meta.get('title', '')
    segs = split4([intro] + bs + [outro])
    txt = '\n'.join('--- مقطع %d ---\n%s' % (i + 1, s) for i, s in enumerate(segs))
    open(out_path, 'w', encoding='utf-8').write(txt + '\n')
    return [len(s) for s in segs]

if __name__ == '__main__':
    subj = sys.argv[1]
    for n in sys.argv[2:]:
        base = 'content/%s/%s' % (subj, n)
        meta = json.load(open(base + '.json', encoding='utf-8'))
        lens = build(base + '.html', meta, base + '.script.txt')
        print(subj, n, lens, 'total', sum(lens))
