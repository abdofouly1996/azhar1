#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحات موقع مناهج الأزهر — أولى ثانوي بكالوريا أزهرية من ملفات content/."""
import json, os, glob, html, re

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'content')

ICONS = {
 'religion': '<path d="M12 3.5v17M7 20.5h10M5.5 8.5c0-2 1.6-3.4 3.6-3.4 1.3 0 2.4.7 2.9 1.8.5-1.1 1.6-1.8 2.9-1.8 2 0 3.6 1.4 3.6 3.4 0 3.4-4.6 5.6-6.5 7-1.9-1.4-6.5-3.6-6.5-7z"/>',
 'quran': '<path d="M4 5.5c2.6 0 4.6.6 6.2 2.1V19c-1.6-1.5-3.6-2.1-6.2-2.1zM20 5.5c-2.6 0-4.6.6-6.2 2.1V19c1.6-1.5 3.6-2.1 6.2-2.1z"/>',
 'hadith': '<path d="M5 4.5h11a3 3 0 0 1 3 3v12H8a3 3 0 0 1-3-3z"/><path d="M8 4.5v15M11 9h5M11 12.5h5"/>',
 'tawhid': '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
 'arabic': '<path d="M12 6.5c-1.6-1.5-3.7-2.1-6.2-2.1v12.4c2.5 0 4.6.6 6.2 2.1 1.6-1.5 3.7-2.1 6.2-2.1V4.4c-2.5 0-4.6.6-6.2 2.1z"/><path d="M12 6.5v12.4"/>',
 'nahw': '<path d="M4 6.5h9M8.5 4.5v2M11 6.5c0 4-3 6.5-6.5 7.5M5.5 9c1 2.6 3 4.2 5.5 5"/><path d="M12.5 20l3.5-8 3.5 8M13.9 17.4h4.2"/>',
 'sarf': '<path d="M12 4.5v15M8 8.5h8M8 15.5h8"/><path d="M6 4.5h12"/>',
 'balagha': '<path d="M4 18.5c3-6 5.5-9 8-9s5 3 8 9"/><circle cx="12" cy="6" r="2"/><path d="M4 20.5h16"/>',
 'adab': '<path d="M4 19.5V6a2 2 0 0 1 2-2h9l5 5v10.5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/><path d="M14.5 4v5.5H20"/><path d="M8 13h8M8 16.5h5"/>',
}

FOOT = '<p class="designer">تم التصميم بواسطة Abdulrahman El-Fouly</p>'

SUBJECTS = [
 dict(key='fiqh',   name='الفقه',              icon='religion', color='#0f766e', book='الفقه الحنفي — الصف الأول الثانوي',              note='٣ حصص أسبوعيًا'),
 dict(key='tafsir', name='التفسير وعلوم القرآن', icon='quran',   color='#15803d', book='تيسير تفسير النسفي — الصف الأول الثانوي',        note='٢ حصتان أسبوعيًا'),
 dict(key='hadith', name='الحديث وعلومه',        icon='hadith',  color='#4f46e5', book='تيسير فتح المبدي — الصف الأول الثانوي',          note='٢ حصتان أسبوعيًا'),
 dict(key='tawhid', name='التوحيد والمنطق القديم', icon='tawhid', color='#0e7490', book='التوحيد + المنطق — الصف الأول الثانوي',          note='٢ حصتان أسبوعيًا'),
 dict(key='nahw',   name='النحو',               icon='nahw',    color='#b45309', book='شرح ابن عقيل على ألفية ابن مالك — الصف الأول',    note='٢ حصتان أسبوعيًا'),
 dict(key='sarf',   name='الصرف',               icon='sarf',    color='#9333ea', book='الصرف الميسر — الصف الأول الثانوي',              note='٢ حصتان أسبوعيًا'),
 dict(key='balagha',name='البلاغة',             icon='balagha', color='#be185d', book='البلاغة — الصف الأول الثانوي',                   note='٢ حصتان أسبوعيًا'),
 dict(key='adab',   name='الأدب وفنون الكتابة',  icon='adab',    color='#1d4ed8', book='الأدب + المطالعة والإنشاء — الصف الأول الثانوي', note='٣ حصص أسبوعيًا'),
 dict(key='mutalaa',name='المطالعة والإنشاء',    icon='adab',    color='#7c3aed', book='المطالعة والإنشاء — الصف الأول الثانوي',        note='٣ حصص أسبوعيًا'),
 dict(key='mantiq', name='المنطق', icon='tawhid', color='#0891b2', book='تيسير شرح الملوي على السلم المنورق — الصف الأول الثانوي', note='ضمن التوحيد والمنطق'),
 dict(key='thaqafa', name='الثقافة الإسلامية', icon='religion', color='#7c2d12', book='الثقافة الإسلامية — الصف الأول الثانوي', note='مقرر إجباري'),
 dict(key='fiqh2', name='الفقه — تانية ثانوي', icon='religion', color='#115e59', book='المختار من الاختيار — الصف الثاني الثانوي', note='٣ حصص أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='tafsir2', name='التفسير وعلوم القرآن — تانية ثانوي', icon='quran', color='#15803d', book='تفسير النسفي — الصف الثاني الثانوي', note='حصتان أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='hadith2', name='الحديث وعلومه — تانية ثانوي', icon='hadith', color='#4f46e5', book='تيسير فتح المبدي بشرح مختصر الزبيدي — الصف الثاني الثانوي', note='حصتان أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='tawhid2', name='التوحيد — تانية ثانوي', icon='tawhid', color='#0e7490', book='تيسير شرح البيجوري على جوهرة التوحيد — الصف الثاني الثانوي', note='حصتان أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='nahw2', name='النحو — تانية ثانوي', icon='nahw', color='#b45309', book='شرح ابن عقيل — الصف الثاني الثانوي', note='حصتان أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='sarf2', name='الصرف — تانية ثانوي', icon='sarf', color='#9333ea', book='الصرف الميسر — الصف الثاني الثانوي', note='حصتان أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='balagha2', name='البلاغة — تانية ثانوي', icon='balagha', color='#be185d', book='البلاغة — الصف الثاني الثانوي', note='حصتان أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='adab2', name='الأدب والنصوص — تانية ثانوي', icon='adab', color='#1d4ed8', book='تاريخ الأدب العربي ونصوصه — الصف الثاني الثانوي', note='٣ حصص أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='mutalaa2', name='المطالعة والإنشاء — تانية ثانوي', icon='adab', color='#7c3aed', book='المطالعة والإنشاء — الصف الثاني الثانوي', note='٣ حصص أسبوعيًا', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='mantiq2', name='المنطق — تانية ثانوي', icon='tawhid', color='#0891b2', book='المنطق — الصف الثاني الثانوي', note='ضمن التوحيد والمنطق', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
 dict(key='thaqafa2', name='الثقافة الإسلامية — تانية ثانوي', icon='religion', color='#7c2d12', book='الثقافة الإسلامية — الصف الثاني الثانوي', note='مقرر إجباري', grade=2, grade_label='الصف الثاني الثانوي', grade_short='تانية ثانوي'),
]

def svg(k, size=24):
    return ('<svg viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (size, size, ICONS.get(k, ICONS['arabic']))


QURAN = json.load(open(os.path.join(ROOT, 'quran.json'), encoding='utf-8'))
AR_D = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def arnum(n):
    return str(n).translate(AR_D)

def render_ayat(text):
    """يستبدل {{aya:سورة:من-إلى}} بنص الآيات من ملف المصحف."""
    def rep(m):
        sura, rng = int(m.group(1)), m.group(2)
        if '-' in rng:
            a, b = rng.split('-')
        else:
            a = b = rng
        a, b = int(a), int(b)
        data = QURAN[str(sura)]
        ayat = data['ayat'][a-1:b]
        body = ''
        for i, v in enumerate(ayat):
            body += v + ' \uFD3F' + arnum(a + i) + '\uFD3E' + ' '
        ref = '%s: %s' % (data['name'].replace('سُورَةُ ', 'سورة '), arnum(a) if a == b else '%s–%s' % (arnum(a), arnum(b)))
        return ('<div class="aya"><div class="txt">%s</div><span class="ref">%s</span></div>' % (body.strip(), ref))
    return re.sub(r'\{\{aya:(\d+):([\d-]+)\}\}', rep, text)

def load_lessons(key):
    out = []
    for jf in sorted(glob.glob(os.path.join(CONTENT, key, '*.json'))):
        with open(jf, encoding='utf-8') as f:
            meta = json.load(f)
        base = jf[:-5]
        body = base + '.html'
        meta['body'] = render_ayat(open(body, encoding='utf-8').read()) if os.path.exists(body) else ''
        meta['file'] = '%s-%02d.html' % (key, meta['n'])
        meta['audio'] = 'audio/%s-%02d.mp3' % (key, meta['n'])
        meta['has_audio'] = os.path.exists(os.path.join(ROOT, meta['audio']))
        out.append(meta)
    out.sort(key=lambda m: m['n'])
    return out

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0d3b66">
<title>%(title)s</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
"""

PLAYER = """  <section class="player">
    <div class="top">
      <span class="ic"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h2.5a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1zM20 14h-2.5a1 1 0 0 0-1 1v4a1 1 0 0 0 1 1H19a1 1 0 0 0 1-1z"/></svg></span>
      <div>
        <b>الشرح الصوتي</b>
        <small>نفس الدرس بالعامية المصرية · تقدر تسمعه قبل القراءة أو بعدها</small>
      </div>
    </div>
    <div class="row">
      <button class="pbtn" id="playBtn" aria-label="تشغيل">▶</button>
      <div class="pbody">
        <div class="bars" id="bars"></div>
        <input type="range" id="seek" min="0" max="100" value="0" step="0.1" aria-label="موضع التشغيل">
        <div class="ptime"><span id="cur">0:00</span><span id="dur">--:--</span></div>
      </div>
      <button class="speed" id="speed">1×</button>
    </div>
    <audio id="audio" src="%(audio)s" preload="metadata"></audio>
  </section>
"""

SOON_PLAYER = """  <section class="player soon">
    <div class="top">
      <span class="ic"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h2.5a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1zM20 14h-2.5a1 1 0 0 0-1 1v4a1 1 0 0 0 1 1H19a1 1 0 0 0 1-1z"/></svg></span>
      <div>
        <b>الشرح الصوتي</b>
        <small>الدرس ده الصوت بتاعه بيتسجّل دلوقتي، وهيتضاف هنا قريبًا. الشرح المكتوب كامل تحت.</small>
      </div>
    </div>
  </section>
"""

QUIZ = """  <section class="quiz" id="quiz">
    <div class="quiz-head">
      <h2>اختبر نفسك</h2>
      <span class="cnt" id="cnt">0 / 5</span>
    </div>
    <p class="quiz-sub">٥ أسئلة اختيار من متعدد · التصحيح فوري مع تفسير لكل إجابة</p>
    <div id="qlist"></div>
    <div class="result" id="result">
      <div class="ring" id="ring"><b id="score">0/5</b></div>
      <h3 id="rTitle">خلصت الأسئلة</h3>
      <p id="rText"></p>
      <div class="actions">
        <button class="btn primary" id="again">أعد المحاولة</button>
        <button class="btn ghost" id="review">راجع الدرس</button>
      </div>
    </div>
  </section>
"""

def build_index(lessons_by_key):
    cards = []
    cards2 = []
    for s in SUBJECTS:
        ls = lessons_by_key.get(s['key'], [])
        avail = bool(ls)
        badge = ('<span class="badge ok">متاح</span>' if avail else '<span class="badge soon">قريبًا</span>')
        href = '%s.html' % s['key']
        el = '<a class="card available" href="%s">' % href if avail else '<div class="card">'
        tag = '</a>' if avail else '</div>'
        info = ('%d درس · %s' % (len(ls), s['note'])) if avail else s['note']
        (cards2 if s.get('grade') == 2 else cards).append(
            el + badge +
            '<span class="ico" style="color:%s">%s</span>' % (s['color'], svg(s['icon'])) +
            '<strong>%s</strong><small>%s</small>' % (s['name'], info) + tag)
    total = sum(len(v) for v in lessons_by_key.values())
    sec2 = ''
    if cards2:
        sec2 = ('  <section style="margin-top:22px">\n'
                '    <h2 class="sec-title">الصف الثاني الثانوي</h2>\n'
                '    <div class="grid">\n      %s\n    </div>\n  </section>' % ('\n      '.join(cards2)))
    body = """<header class="appbar">
  <div class="brand">
    <span class="logo">أ</span>
    <div>
      <strong>مناهج الأزهر</strong>
      <small>الصف الأول الثانوي · البكالوريا الأزهرية 2026 / 2027</small>
    </div>
  </div>
</header>

<main class="container">
  <section class="hero">
    <h1>شرح مناهج أولى ثانوي أزهر<br><span>مكتوب، بصوت، وأسئلة</span></h1>
    <p>المواد الشرعية والعربية بنظام البكالوريا الأزهرية ٢٠٢٦ / ٢٠٢٧ — شرح مبني على الكتب الرسمية المقررة من قطاع المعاهد الأزهرية، بالعامية المصرية، مع صوت لكل درس و٥ أسئلة بتصحيح فوري.</p>
  </section>

  <section>
    <h2 class="sec-title">الصف الأول الثانوي</h2>
    <div class="grid">
      %s
    </div>
  </section>
  %s

  <section class="trust" style="margin-top:18px">
    <b>الموقع مفتوح مجانًا</b>
    <p>كل الدروس والأسئلة مفتوحة للقراءة والسماع من غير تسجيل ولا دفع. الشرح مكتوب بأسلوبنا، ومحتواه من الكتب الرسمية المقررة على الصف الأول الثانوي الأزهري (نظام البكالوريا الأزهرية) ٢٠٢٦ / ٢٠٢٧.</p>
  </section>

  <p class="note">الترتيب: المواد الشرعية الأول (الفقه، التفسير، الحديث، التوحيد والمنطق)، وبعدها العربي (النحو، الصرف، البلاغة، الأدب وفنون الكتابة). المواد اللي مكتوب عليها «قريبًا» لسه بتتجهز.</p>
  <p class="note">عدد الدروس المتاحة دلوقتي: %d درس.</p>

  %s
</main>
</body>
</html>
""" % ('\n      '.join(cards), sec2, total, FOOT)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(
        HEAD % dict(title='مناهج الأزهر — أولى ثانوي بكالوريا أزهرية 2026/2027') + body)

def build_subject(s, lessons):
    units = []
    for l in lessons:
        u = l.get('unit') or ''
        if not units or units[-1][0] != u:
            units.append((u, []))
        units[-1][1].append(l)
    parts = []
    for unit, ls in units:
        if unit:
            parts.append('<h3 class="ch"><span>%s</span></h3>' % html.escape(unit))
        parts.append('<div class="lessons">')
        for l in ls:
            parts.append("""    <a class="lesson now" href="%(file)s">
      <span class="num">%(n)d</span>
      <span class="body">
        <b>%(title)s</b>
        <span>%(sub)s</span>
      </span>
      <span class="go">ابدأ</span>
    </a>""" % dict(file=l['file'], n=l['n'], title=html.escape(l['title']), sub=html.escape(l.get('sub', '٥ أسئلة'))))
        parts.append('</div>')
    body = """<header class="appbar">
  <a class="back" href="index.html" aria-label="رجوع">›</a>
  <span class="ttl">أولى ثانوي · بكالوريا أزهرية</span>
</header>

<main class="container">
  <section class="subj-hero">
    <div class="subj-top">
      <span class="bigico" style="color:%(color)s">%(icon)s</span>
      <div>
        <h1>%(name)s</h1>
        <div class="cls">الصف الأول الثانوي · البكالوريا الأزهرية</div>
      </div>
    </div>
    <div class="meta">
      <span class="pill">منهج 2026 / 2027</span>
      <span class="pill">%(count)d درس</span>
      <span class="pill">صوت + ٥ أسئلة</span>
    </div>
  </section>

  <p class="note" style="margin-bottom:4px">الكتاب الرسمي المقرر: %(book)s — قطاع المعاهد الأزهرية، ١٤٤٨هـ / ٢٠٢٦-٢٠٢٧م.</p>

  %(lessons)s

  <p class="foot">الشرح من تأليفنا، مبني على الكتاب الرسمي المقرر من قطاع المعاهد الأزهرية للصف الأول الثانوي (نظام البكالوريا الأزهرية) ٢٠٢٦ / ٢٠٢٧.<br>الموقع مش بينشر ملفات الأزهر ولا بينقل نصوصها حرفيًا.</p>

  %(foot)s
</main>
</body>
</html>
""" % dict(color=s['color'], icon=svg(s['icon'], 28), name=s['name'], count=len(lessons),
           book=s['book'], lessons='\n\n  '.join(parts), foot=FOOT)
    if s.get('grade') == 2:
        body = body.replace('الصف الأول الثانوي', s['grade_label']).replace('أولى ثانوي', s['grade_short'])
    open(os.path.join(ROOT, '%s.html' % s['key']), 'w', encoding='utf-8').write(
        HEAD % dict(title='%s — أولى ثانوي أزهر | مناهج الأزهر' % s['name']) + body)

def build_lesson(s, l, prev_l, next_l):
    quiz_js = json.dumps(l.get('quiz', []), ensure_ascii=False, indent=1)
    nav = []
    if prev_l:
        nav.append('<a class="btn ghost" href="%s">› الدرس السابق: %s</a>' % (prev_l['file'], html.escape(prev_l['title'])))
    if next_l:
        nav.append('<a class="btn primary" href="%s">الدرس التالي: %s ‹</a>' % (next_l['file'], html.escape(next_l['title'])))
    navhtml = ('  <div class="actions" style="margin-top:18px">%s</div>\n' % ''.join(nav)) if nav else ''
    body = """<header class="appbar">
  <a class="back" href="%(key)s.html" aria-label="رجوع">›</a>
  <span class="ttl">%(sname)s · أولى ثانوي أزهر</span>
  <div class="crumbs">%(sname)s / %(unit)s / <b>الدرس %(n)d</b></div>
</header>

<main class="container">
  <h1>%(title)s</h1>
  <article>
%(body)s
  </article>

%(player)s
%(nav)s
%(quiz)s
  <p class="foot">
    <b>شرح من تأليفنا</b> مبني على الكتاب الرسمي المقرر من قطاع المعاهد الأزهرية — %(book)s — الصف الأول الثانوي، نظام البكالوريا الأزهرية ٢٠٢٦ / ٢٠٢٧.<br>
    الآيات القرآنية مكتوبة بضبط المصحف، والأحاديث معزوة لكتبها.
  </p>

  %(foot)s
</main>
<script>window.QUIZ = %(quizjson)s;</script>
<script src="player.js"></script>
<script src="quiz.js"></script>
</body>
</html>
""" % dict(key=s['key'], sname=s['name'], unit=html.escape(l.get('unit', '')), n=l['n'],
           title=html.escape(l['title']), body=l['body'], player=(PLAYER % dict(audio=l['audio'])) if l.get('has_audio') else SOON_PLAYER,
           nav=navhtml, quiz=QUIZ, quizjson=quiz_js, book=s['book'], foot=FOOT)
    if s.get('grade') == 2:
        body = body.replace('الصف الأول الثانوي', s['grade_label']).replace('أولى ثانوي', s['grade_short'])
    open(os.path.join(ROOT, l['file']), 'w', encoding='utf-8').write(
        HEAD % dict(title='%s | %s — أولى ثانوي أزهر' % (l['title'], s['name'])) + body)

def main():
    lessons_by_key = {}
    for s in SUBJECTS:
        ls = load_lessons(s['key'])
        lessons_by_key[s['key']] = ls
        if ls:
            build_subject(s, ls)
            for i, l in enumerate(ls):
                build_lesson(s, l, ls[i-1] if i else None, ls[i+1] if i+1 < len(ls) else None)
    build_index(lessons_by_key)
    for s in SUBJECTS:
        print(s['key'], len(lessons_by_key[s['key']]))

if __name__ == '__main__':
    main()
