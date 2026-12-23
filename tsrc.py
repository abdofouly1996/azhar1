#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, re
t = open('/tmp/pdf/tawhid.txt', encoding='utf-8', errors='replace').read()
pages = t.split('\f')
a, b = int(sys.argv[1]), int(sys.argv[2])
lim = int(sys.argv[3]) if len(sys.argv) > 3 else 700
for i in range(a - 1, min(b, len(pages))):
    s = pages[i].strip()
    if not s:
        continue
    s = re.sub(r'[\u200e\u200f\u202a-\u202e]', '', s)
    print('=== ص %d ===' % (i + 1))
    print(s[:lim])
