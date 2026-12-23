#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يطبع نص صفحات من كتاب الحديث (تيسير فتح المبدي) منظفًا."""
import pymupdf, re, sys

d = pymupdf.open('/tmp/pdf/hadith.pdf')

def clean(t):
    out = []
    for ln in t.split('\n'):
        s = ln.strip()
        if not s or s == 'X' or re.fullmatch(r'[0-9]{1,3}', s):
            continue
        if s.startswith('للصف') or 'تيسري فتح' in s or 'تيسير فتح' in s:
            continue
        out.append(s)
    return '\n'.join(out)

a, b = int(sys.argv[1]), int(sys.argv[2])
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 1100
for p in range(a - 1, b):
    print('=== ص', p + 1, '===')
    print(clean(d[p].get_text())[:limit])
