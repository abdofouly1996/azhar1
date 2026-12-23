#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يطبع أهم صفحات سورة من كتاب التفسير: التعريف بالسورة + عناوين الموضوعات + البلاغي + المستفاد."""
import pymupdf, re, sys

def clean(t):
    out = []
    for ln in t.split('\n'):
        s = ln.strip()
        if not s or s == 'X':
            continue
        if re.fullmatch(r'[0-9]{1,3}', s):
            continue
        if s.startswith('للصف') or s.startswith('تفسري النسفي') or s.startswith('تفسير النسفي'):
            continue
        glyph = sum(1 for c in s if '\uFB50' <= c <= '\uFDFF' or '\uFE70' <= c <= '\uFEFF' or '\U000F0000' <= c)
        if glyph > len(s) * 0.15:
            continue
        out.append(s)
    return '\n'.join(out)

KEYS = ('بين يدي', 'الموضوع', 'املوضوع', 'اسم السورة', 'عدد آياتها', 'زمان نزولها', 'سبب نزولها',
        'يستفاد', 'البلاغي', 'محور', 'الدروس', 'مقاصد', 'الهدف')

d = pymupdf.open('/tmp/pdf/tafsir.pdf')
start, end = int(sys.argv[1]), int(sys.argv[2])
for p in range(start - 1, min(end, len(d))):
    txt = clean(d[p].get_text())
    head = txt[:200]
    if p < start + 1 or any(k in head for k in KEYS):
        print('===== ص', p + 1, '=====')
        print(txt[:1500])
