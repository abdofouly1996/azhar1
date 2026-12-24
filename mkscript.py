#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني نص الشرح الصوتي من صفحة الدرس نفسها: ٤ مقاطع على حدود الفقرات، كل مقطع ٩٠٠–١٠٠٠ حرف."""
import re, sys, html, os, json
from build import render_ayat

ORD = {1:'الأول',2:'التاني',3:'التالت',4:'الرابع',5:'الخامس',6:'السادس',7:'السابع',8:'التامن',9:'التاسع',10:'العاشر',
 11:'الحادي عشر',12:'الاتناشر',13:'التلتاشر',14:'الأربعتاشر',15:'الخمستاشر',16:'الستاشر',17:'السبعتاشر',18:'التامنتاشر',
 19:'التاسعتاشر',20:'العشرين',21:'الواحد والعشرين',22:'الاتنين والعشرين',23:'التلاتة والعشرين',24:'الأربعة والعشرين',
 25:'الخمسة والعشرين',26:'الستة والعشرين',27:'السبعة والعشرين',28:'التمانية والعشرين',29:'التسعة والعشرين',30:'التلاتين'}

def blocks(body, with_aya=True):
    """يرجّع قطع نصية بالترتيب: عناوين، فقرات، عناصر قوائم، آيات، أحاديث، تعريفات."""
    out = []
    # بلوك التدريبات مقصود إنه يبقى في الصفحة بس، مش في نص الصوت
    body = re.sub(r'<div class="drills">.*?</div>', ' ', body, flags=re.S)
    # الآيات والأحاديث: نأخذ نصها كما هو
    for m in re.finditer(r'<div class="aya">.*?<div class="txt">(.*?)</div>.*?</div>|<h2>(.*?)</h2>|<p>(.*?)</p>|<li>(.*?)</li>|<div class="txt">(.*?)</div>|<div class="t">(.*?)</div>', body, re.S):
        txt = next((g for g in m.groups() if g), '')
        txt = re.sub(r'<span class="n">.*?</span>', '', txt)
        txt = re.sub(r'<[^>]+>', ' ', txt)
        txt = html.unescape(txt)
        txt = re.sub(r'\s+', ' ', txt).strip()
        txt = re.sub(r'\uFD3F[^\uFD3E]*\uFD3E', ' . ', txt).strip()
        if not with_aya and 'aya' in (m.group(0)[:40] or ''):
            continue
        if 'aya' in (m.group(0)[:40] or '') and len(txt) > 260:
            # الآيات الطويلة: نقرأ أول آيتين بس في الصوت، والباقي في الشرح المكتوب
            parts_ = txt.split(' . ')
            keep, acc = [], 0
            for pt in parts_:
                if acc + len(pt) > 240:
                    break
                keep.append(pt); acc += len(pt) + 3
            txt = ' . '.join(keep).strip()
        if txt:
            out.append(txt)
    return out

def to_text(bs, intro, outro):
    parts = [intro] + bs + [outro]
    return parts

def sentences(parts):
    """جمل وفواصل: تقطيع أدق عند النقطة والفواصل، مع علامة لنهاية الجملة."""
    out = []
    for p in parts:
        chunks = re.split(r'(?<=[.!؟؛:،])\s*', p)
        for c in chunks:
            c = c.strip()
            if c:
                out.append((c, c.endswith(('.', '!', '؟', ':', '؛'))))
    return out

def split4(parts, lo=900, hi=1000):
    """توزيع على ٤ مقاطع: أقل انحراف عن المتوسط، مع تفضيل الوقوف عند نهاية جملة."""
    cs = sentences(parts)
    n = len(cs)
    L = [len(c[0]) + 1 for c in cs]
    pre = [0]
    for x in L:
        pre.append(pre[-1] + x)
    total = pre[-1]
    aim = total / 4.0
    INF = float('inf')
    PEN = 2500.0
    dp = [[INF] * (n + 1) for _ in range(5)]
    cut = [[0] * (n + 1) for _ in range(5)]
    dp[0][0] = 0
    for k in range(1, 5):
        for i in range(k, n + 1):
            for j in range(k - 1, i):
                seg = pre[i] - pre[j]
                over = max(0, seg - (hi + 120))
                pen = 0.0 if cs[i-1][1] else PEN
                cost = dp[k-1][j] + (seg - aim) ** 2 + pen + 60.0 * over * over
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
    intro = 'الدرس %s في %s: %s.' % (ORD.get(meta.get('n'), meta.get('n')), meta.get('subject', ''), meta.get('title', ''))
    outro = 'وكده نكون خلصنا %s. راجع الدرس مكتوب، وحل الأسئلة الخمسة اللي تحت الشرح.' % meta.get('title', '')
    segs = split4(to_text(bs, intro, outro))
    txt = '\n'.join('--- مقطع %d ---\n%s' % (i + 1, s) for i, s in enumerate(segs))
    open(out_path, 'w', encoding='utf-8').write(txt + '\n')
    return [len(s) for s in segs]

if __name__ == '__main__':
    # usage: mkscript.py content/tafsir/01.html
    p = sys.argv[1]
    d = os.path.dirname(p)
    n = os.path.basename(p)[:-5]
    meta = json.load(open(os.path.join(d, n + '.json'), encoding='utf-8'))
    meta.setdefault('subject', '')
    lens = build(p, meta, os.path.join(d, n + '.script.txt'))
    print(n, lens, sum(lens))
