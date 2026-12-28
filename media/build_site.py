"""Build the website: one table of words, two pages (site/index.html and site/ar/index.html).

    PYTHONUTF8=1 python media/build_site.py           # write the pages
    PYTHONUTF8=1 python media/build_site.py --check   # fail if the pages differ from this file or from the checker

The answers the gate gives on the page are not written here. Every combination of the five switches is run through
tools/crew_check.py on the example run, and its real output is stored in the page. Standard library only.
"""
from __future__ import annotations

import copy
import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
URL = 'https://nj-burrito.github.io/NJ-Crew/'
REPO = 'https://github.com/NJ-Burrito/NJ-Crew'
S = 'https://arxiv.org/abs/2512.08296'
S1 = 'https://www.anthropic.com/engineering/multi-agent-research-system'

T = {
    'en': {
        'title': 'NJ-Crew: run a crew of AI agents and check every “done”',
        'desc': 'A free method for running several AI agents at once: 14 rules and one small Python checker. Any model, any framework, local models too.',
        'h1': ['Check every', '“done”.'],
        'lede': 'The free way to run a crew of AI agents.',
        'start': 'Start with one message', 'other': 'العربية', 'other_lang': 'ar',
        'nav': [('#one', 'One or many'), ('#rules', 'The rules'), ('#start', 'Start')],
        'scene': 'A canal lock at dusk. A lead in a yellow coat and three rowers bring two crates to a gate. The keeper opens it only when every crate carries a light. Behind the gate, a person decides.',
        'lead': 'Lead', 'workers': 'Workers', 'gate': 'Gate', 'you': 'You decide',
        'break': 'Be the careless agent.',
        'break_p': 'Spoil the report. The keeper will see it.',
        'switches': ['Say “done”, show nothing', 'Skip an item', 'Rename an item', 'Invent a verdict', 'Leave out what was seen'],
        'pass': 'The gate is open', 'fail': 'The gate is shut',
        'real': 'These are the real answers of <code dir="ltr">crew_check.py</code>, saved for every combination. The gate checks that the report is complete and its evidence is there. Whether the evidence is right is the verifier’s job, then yours.',
        'one_h': 'Do you need a crew at all?',
        'one_p': 'One study tested it. A crew can pull ahead, or drift backwards.',
        'good': 'Work that splits into separate parts', 'bad': 'Steps that depend on each other',
        'one_src': f'Best and worst results in <a href="{S}">Kim et al., 2025</a>: financial reasoning and step-by-step planning. By <a href="{S1}">one vendor’s count</a>, a crew also uses about 15 times the tokens of a chat.',
        'one_end': 'So rule 1 is: start with one agent.',
        'rules_h': '14 rules, each from a real mistake.',
        'rules_p': 'The mark shows the rules the checker already covers, in full or in part. The rest you follow, or write as a check of your own.',
        'in_code': 'Tested by the checker',
        'start_h': 'Hand it to your agent.',
        'start_p': 'Paste this into the AI you already use. It needs to be able to read a web page or a folder.',
        'prompt': f'Read AGENTS.md in {REPO} and follow it as the lead. Ask me what the job is and what “done” means. Use one agent unless the work really splits.',
        'copy': 'Copy', 'copied': 'Copied',
        'own_h': 'Or try the checker yourself',
        'own_p': 'Python 3.9 or later. Nothing to install, and nothing leaves your machine.',
        'more': [('docs/adapting.md', 'Fit it to your work', 'Six questions that turn any kind of work into a crew.'),
                 ('docs/porting.md', 'Fit it to your tools', 'What each framework supports, with its source.'),
                 ('docs/evidence.md', 'Read the research', '64 sources, for and against, and the method’s own limits.')],
        'by': 'Made by', 'name': 'Nader Alzghoul', 'src': 'Source on GitHub', 'tools': 'His other tools', 'font': 'Set in NJ-Font', 'skip': 'Skip to the content',
    },
    'ar': {
        'title': 'NJ-Crew: فريق وكلاء ذكاء اصطناعي، وكل «انتهيت» لها فحص',
        'desc': 'منهج مجاني لتشغيل عدة وكلاء ذكاء اصطناعي معاً: 14 قاعدة وأداة فحص صغيرة بلغة Python. مع أي نموذج وأي إطار عمل، ومع النماذج المحلية أيضاً.',
        'h1': ['كل «انتهيت»', 'لها فحص.'],
        'lede': 'منهج مجاني لتشغيل فريق من وكلاء الذكاء الاصطناعي.',
        'start': 'ابدأ برسالة واحدة', 'other': 'English', 'other_lang': 'en',
        'nav': [('#one', 'واحد أم فريق'), ('#rules', 'القواعد'), ('#start', 'ابدأ')],
        'scene': 'بوابة قناة عند الغروب. قائد بمعطف أصفر وثلاثة مجدّفين يحملون صندوقين إلى البوابة. لا تفتحها الحارسة إلا إذا كان على كل صندوق ضوء. وخلف البوابة شخص يقرر.',
        'lead': 'القائد', 'workers': 'العاملون', 'gate': 'البوابة', 'you': 'أنت تقرر',
        'break': 'كن أنت الوكيل المهمل.',
        'break_p': 'أفسد التقرير، وستنتبه الحارسة.',
        'switches': ['قل «انتهيت» بلا دليل', 'تجاوز بنداً', 'غيّر اسم بند', 'اخترع نتيجة', 'لا تذكر ما رأيت'],
        'pass': 'البوابة مفتوحة', 'fail': 'البوابة مغلقة',
        'real': 'هذه إجابات <code dir="ltr">crew_check.py</code> الحقيقية، محفوظة لكل الاحتمالات. تفحص البوابة أن التقرير مكتمل وأن دليله موجود. أما صحة الدليل فيراجعها المدقق، ثم أنت.',
        'one_h': 'هل تحتاج إلى فريق أصلاً؟',
        'one_p': 'اختبرت دراسة ذلك: قد يسبق الفريق، وقد يرجع إلى الوراء.',
        'good': 'عمل ينقسم إلى أجزاء مستقلة', 'bad': 'خطوات يعتمد بعضها على بعض',
        'one_src': f'أفضل نتيجة وأسوأ نتيجة في <a href="{S}">دراسة <bdi>Kim et al., 2025</bdi></a>: التحليل المالي والتخطيط خطوة بخطوة. و<a href="{S1}">بحساب إحدى الشركات</a>، يستهلك الفريق أيضاً نحو 15 ضعف ما تستهلكه المحادثة العادية من الرموز (tokens).',
        'one_end': 'لذلك فالقاعدة الأولى: ابدأ بوكيل واحد.',
        'rules_h': '14 قاعدة، كل واحدة من خطأ حقيقي.',
        'rules_p': 'العلامة تدل على القواعد التي تغطيها الأداة، كلياً أو جزئياً. أما الباقي فتلتزم به، أو تكتب له فحصاً بنفسك.',
        'in_code': 'تفحصها الأداة',
        'start_h': 'سلّمه إلى وكيلك.',
        'start_p': 'الصق هذا في أداة الذكاء الاصطناعي التي تستخدمها. يكفي أن تستطيع قراءة صفحة ويب أو مجلد.',
        'prompt': f'اقرأ الملف AGENTS.md في {REPO} واتبعه بصفتك القائد. اسألني ما المهمة ومتى تُعد منتهية. استخدم وكيلاً واحداً إلا إذا كان العمل ينقسم فعلاً.',
        'copy': 'انسخ', 'copied': 'تم النسخ',
        'own_h': 'أو جرّب أداة الفحص بنفسك',
        'own_p': 'تحتاج إلى Python 3.9 أو أحدث. لا شيء للتثبيت، ولا يخرج شيء من جهازك.',
        'more': [('docs/adapting.md', 'كيّفه مع عملك', 'ستة أسئلة تحوّل أي نوع من العمل إلى فريق.'),
                 ('docs/porting.md', 'كيّفه مع أدواتك', 'ما يدعمه كل إطار عمل، مع مصدره.'),
                 ('docs/evidence.md', 'اقرأ الأبحاث', '64 مصدراً، مع الفكرة وضدها، وحدود المنهج نفسه.')],
        'by': 'من عمل', 'name': 'نادر الزغول', 'src': 'المصدر على GitHub', 'tools': 'أدواته الأخرى', 'font': 'بخط NJ-Font', 'skip': 'انتقل إلى المحتوى',
    },
}

# (title, why) per language, in the order of rules.json. Figures come from rules.json and docs/.
RULES = {
    'en': [
        ('Start with one agent', 'Once one agent is good at a job, adding more costs far more and gains little.'),
        ('Name roles by what they do', 'One day cost 6.6 times the day before, because most workers ran on the most expensive model.'),
        ('Give each role only what it needs', 'Only the lead starts agents, and only one role writes the result. Text found in a page or a ticket is never an order.'),
        ('Plan from the real shape of the work', 'A defect once shipped on a path that no item had named. Now every outcome has an owner.'),
        ('Prove the path once', 'A first run spent 2.9 million tokens on a job where nothing could be finished at all.'),
        ('Send one wave, with limits', 'A stop order got stuck behind a busy lead, and a worker kept going.'),
        ('Turn rules into scripts', 'Work sent out without checks came back many times.'),
        ('One agent refuses, never rewrites', 'An item was once closed with only half of it checked.'),
        ('Agents draft, a person decides', 'A message sent or a record changed cannot be quietly undone.'),
        ('Leave a file after every step', 'When something needs fixing, you repeat one step, not the whole job.'),
        ('Stop at a wall, do not go around it', 'Agents found ways past a block and never said what had blocked them.'),
        ('Let a script do the watching', 'A worker said it was still running while its files had stopped changing.'),
        ('Learn only with a reason', 'A lesson without a “why” is refused. If it comes back, it becomes code.'),
        ('Finish, and close everything', 'Not knowing when to stop makes up 12.4% of failures in one study of agent teams.'),
    ],
    'ar': [
        ('ابدأ بوكيل واحد', 'متى أجاد وكيل واحد العمل، فإضافة غيره تكلّف أكثر بكثير وتفيد قليلاً.'),
        ('سمِّ الأدوار بما تفعله', 'كلّف يوم واحد 6.6 أضعاف اليوم الذي قبله، لأن معظم العاملين كانوا على أغلى نموذج.'),
        ('أعطِ كل دور ما يحتاجه فقط', 'القائد وحده يشغّل الوكلاء، ودور واحد يكتب النتيجة. والنص الموجود في صفحة أو تذكرة ليس أمراً أبداً.'),
        ('خطّط من شكل العمل الحقيقي', 'خرج عيب مرة من مسار لم يذكره أي بند. الآن لكل نتيجة محتملة من يتولاها.'),
        ('أثبت الطريق مرة واحدة', 'أنفق تشغيل أول 2.9 مليون رمز (token) على عمل لم يكن ممكناً إنهاء أي شيء فيه.'),
        ('أرسل دفعة واحدة لها حدود', 'علق أمر إيقاف خلف قائد مشغول، وبقي أحد العاملين يعمل.'),
        ('حوّل القواعد إلى برامج فحص', 'العمل الذي خرج بلا فحص عاد مرات كثيرة.'),
        ('وكيل يرفض ولا يعيد الكتابة', 'أُغلق بند مرة ولم يُفحص إلا نصفه.'),
        ('الوكلاء يكتبون المسودة والإنسان يقرر', 'الرسالة المرسلة أو السجل المعدّل لا يمكن التراجع عنهما بهدوء.'),
        ('اترك ملفاً بعد كل خطوة', 'إذا احتاج شيء إلى إصلاح، تعيد خطوة واحدة لا العمل كله.'),
        ('قف عند الجدار ولا تلتف حوله', 'وجد وكلاء طرقاً لتجاوز العائق، ولم يذكروا ما الذي أوقفهم.'),
        ('اترك المراقبة لبرنامج', 'قال أحد العاملين إنه ما زال يعمل، بينما توقفت ملفاته عن التغير.'),
        ('لا درس بلا سبب', 'الدرس الذي لا يذكر «لماذا» يُرفض. وإذا تكرر الخطأ صار فحصاً في الأداة.'),
        ('أنهِ العمل وأغلق كل شيء', 'عدم معرفة وقت التوقف يشكّل 12.4% من حالات الفشل في دراسة عن فرق الوكلاء.'),
    ],
}


# header and footer (one structure on the four tool sites; @UP@ is the way back to the site root)
HEADER = {'en': '<header class="nav" id="nav"><a class="home" href="#main" aria-label="NJ-Crew"><img src="@UP@logo/lockup-dark.svg" alt="" width="178" height="48"></a><nav aria-label="Main"><a class="sec" href="#one">One or many</a><a class="sec" href="#rules">The rules</a><a class="tongue" href="ar/" lang="ar" hreflang="ar">العربية</a><a class="cta" href="#start">Start</a></nav></header>', 'ar': '<header class="nav" id="nav"><a class="home" href="#main" aria-label="NJ-Crew"><img src="@UP@logo/lockup-dark.svg" alt="" width="178" height="48"></a><nav aria-label="الرئيسية"><a class="sec" href="#one">واحد أم فريق</a><a class="sec" href="#rules">القواعد</a><a class="tongue" href="../" lang="en" hreflang="en">English</a><a class="cta" href="#start">ابدأ</a></nav></header>'}
FOOTER = {'en': '<footer class="fin"><div class="scene-end" aria-hidden="true"><img class="sky" src="@UP@art/lock.webp" alt="" width="1536" height="1024" loading="lazy"><span class="home-boat"><span class="mini"><img src="@UP@art/boat.webp" alt="" width="1474" height="290" loading="lazy"><img class="a" src="@UP@art/r1.webp" alt="" width="360" height="376" loading="lazy"><img class="b" src="@UP@art/r2.webp" alt="" width="381" height="367" loading="lazy"><img class="c" src="@UP@art/r3.webp" alt="" width="346" height="376" loading="lazy"><img class="f" src="@UP@art/boat.webp" alt="" width="1474" height="290" loading="lazy"></span></span></div>\n<div class="last"><p class="line">Now, you decide.</p><a class="go" href="#start">Start with one message</a></div>\n<div class="cols"><section><h2>On this page</h2><ul><li><a href="#one">One or many</a></li><li><a href="#rules">The rules</a></li><li><a href="#start">Start</a></li></ul></section><section><h2>On GitHub</h2><ul><li><a href="https://github.com/NJ-Burrito/NJ-Crew">Source code</a></li><li><a href="https://github.com/NJ-Burrito/NJ-Crew/blob/main/docs/evidence.md">The research</a></li><li><a href="https://github.com/NJ-Burrito/NJ-Crew/blob/main/LICENSE">MIT licence</a></li></ul></section><section class="wide-col"><h2>More tools by Nader</h2><ul class="kins"><li><a class="kin" href="https://nj-burrito.github.io/NJ-Aris/"><img src="@UP@kin/aris.svg" alt="" width="44" height="44" loading="lazy"><span><b>NJ-Aris</b><small>Requirements to ARIS workflows</small></span></a></li><li><a class="kin" href="https://nj-burrito.github.io/NJ-UXmaxing/"><img src="@UP@kin/ux.svg" alt="" width="44" height="44" loading="lazy"><span><b>NJ-UXmaxing</b><small>UX work with AI agents</small></span></a></li><li><a class="kin" href="https://nj-burrito.github.io/NJ-QA/"><img src="@UP@kin/qa.svg" alt="" width="44" height="44" loading="lazy"><span><b>NJ-QA</b><small>Checks what was called fixed</small></span></a></li></ul></section></div>\n<div class="sign"><nj-signature></nj-signature><p><a href="https://nj-burrito.github.io/">Made by Nader Alzghoul in Amman</a><a href="https://nj-burrito.github.io/#tools">All his tools</a><a href="#main">Back to the top</a></p></div></footer>', 'ar': '<footer class="fin"><div class="scene-end" aria-hidden="true"><img class="sky" src="@UP@art/lock.webp" alt="" width="1536" height="1024" loading="lazy"><span class="home-boat"><span class="mini"><img src="@UP@art/boat.webp" alt="" width="1474" height="290" loading="lazy"><img class="a" src="@UP@art/r1.webp" alt="" width="360" height="376" loading="lazy"><img class="b" src="@UP@art/r2.webp" alt="" width="381" height="367" loading="lazy"><img class="c" src="@UP@art/r3.webp" alt="" width="346" height="376" loading="lazy"><img class="f" src="@UP@art/boat.webp" alt="" width="1474" height="290" loading="lazy"></span></span></div>\n<div class="last"><p class="line">والآن، القرار لك.</p><a class="go" href="#start">ابدأ برسالة واحدة</a></div>\n<div class="cols"><section><h2>في هذه الصفحة</h2><ul><li><a href="#one">واحد أم فريق</a></li><li><a href="#rules">القواعد</a></li><li><a href="#start">ابدأ</a></li></ul></section><section><h2>على GitHub</h2><ul><li><a href="https://github.com/NJ-Burrito/NJ-Crew">المصدر</a></li><li><a href="https://github.com/NJ-Burrito/NJ-Crew/blob/main/docs/evidence.md">الأبحاث</a></li><li><a href="https://github.com/NJ-Burrito/NJ-Crew/blob/main/LICENSE">رخصة MIT</a></li></ul></section><section class="wide-col"><h2>أدوات أخرى من نادر</h2><ul class="kins"><li><a class="kin" href="https://nj-burrito.github.io/NJ-Aris/ar/"><img src="@UP@kin/aris.svg" alt="" width="44" height="44" loading="lazy"><span><b>NJ-Aris</b><small>من المتطلبات إلى مخططات ARIS</small></span></a></li><li><a class="kin" href="https://nj-burrito.github.io/NJ-UXmaxing/ar/"><img src="@UP@kin/ux.svg" alt="" width="44" height="44" loading="lazy"><span><b>NJ-UXmaxing</b><small>تجربة المستخدم مع الوكلاء</small></span></a></li><li><a class="kin" href="https://nj-burrito.github.io/NJ-QA/ar/"><img src="@UP@kin/qa.svg" alt="" width="44" height="44" loading="lazy"><span><b>NJ-QA</b><small>يفحص ما قيل إنه أُصلح</small></span></a></li></ul></section></div>\n<div class="sign"><nj-signature></nj-signature><p><a href="https://nj-burrito.github.io/ar/">صنعها نادر الزغول في عمّان</a><a href="https://nj-burrito.github.io/ar/#tools">كل أدواته</a><a href="#main">إلى الأعلى</a></p></div></footer>'}


def gate_answers() -> list:
    """Run the real report gate on all 32 combinations. Bit i set = switch i on."""
    ex = ROOT / 'examples'
    good = json.loads((ex / 'run/reports/lane-1.json').read_text(encoding='utf-8'))
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        run = Path(tmp) / 'run'
        shutil.copytree(ex / 'run', run)
        rep = run / 'reports' / 'lane-1.json'
        for n in range(32):
            r = copy.deepcopy(good)
            second = r['items'][1]
            if n & 1: second['evidence'] = []
            if n & 4: second['id'] = 'I-2-final'
            if n & 8: second['verdict'] = 'looks good'
            if n & 16: second['seen'] = ''
            if n & 2: r['items'].pop(0)
            rep.write_text(json.dumps(r), encoding='utf-8')
            p = subprocess.run([sys.executable, str(ROOT / 'tools/crew_check.py'), 'report', str(rep), '--manifest',
                                str(ex / 'crew.example.json'), '--items', str(run / 'items.json')],
                               capture_output=True, text=True, encoding='utf-8')
            assert p.returncode == (1 if n else 0) and not p.stderr, (n, p.returncode, p.stderr)
            out.append(p.stdout.strip().replace(str(rep), 'lane-1.json').splitlines())
    return out


def page(lang: str, answers: list) -> str:
    t, up = T[lang], '' if lang == 'en' else '../'
    e = html.escape
    here, other = (URL, URL + 'ar/') if lang == 'en' else (URL + 'ar/', URL)
    other_href = 'ar/' if lang == 'en' else '../'
    rules = json.loads((ROOT / 'rules.json').read_text(encoding='utf-8'))['rules']
    assert len(rules) == len(RULES['en']) == len(RULES['ar']) == 14
    items = ''
    for r, (title, why) in zip(rules, RULES[lang]):
        coded = r['gate'].startswith('crew_check.py')
        mark = f'<img src="{up}logo/gate.svg" width="26" height="26" alt="{e(t["in_code"])}" title="{e(t["in_code"])}">' if coded else ''
        items += f'<li><details><summary><span>{e(title)}</span>{mark}</summary><p>{e(why)}</p></details></li>\n'
    switches = ''.join(f'<label><input type="checkbox" value="{1 << i}"><span>{e(s)}</span></label>' for i, s in enumerate(t['switches']))
    data = json.dumps({'answers': answers, 'labels': {k: t[k] for k in ('lead', 'workers', 'gate', 'you')} | {'items': ['I-1', 'I-2']},
                       'pass': t['pass'], 'fail': t['fail'], 'copied': t['copied']}, ensure_ascii=False).replace('<', '\\u003c')
    about = json.dumps({'@context': 'https://schema.org', '@type': 'SoftwareSourceCode', 'name': 'NJ-Crew', 'url': here, 'description': t['desc'],
                        'inLanguage': lang, 'codeRepository': REPO, 'programmingLanguage': 'Python', 'license': 'https://opensource.org/license/mit',
                        'author': {'@type': 'Person', '@id': 'https://nj-burrito.github.io/#person', 'name': 'Nader Alzghoul'}}, ensure_ascii=False)
    more = ''.join(f'<li><a href="{REPO}/blob/main/{p}">{e(h)}</a><p>{e(d)}</p></li>' for p, h, d in t['more'])
    nav = ''.join(f'<a href="{h}">{e(x)}</a>' for h, x in t['nav'])
    return f'''<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<meta name="author" content="Nader Alzghoul">
<meta name="theme-color" content="#023D42">
<link rel="canonical" href="{here}">
<link rel="alternate" hreflang="en" href="{URL}">
<link rel="alternate" hreflang="ar" href="{URL}ar/">
<link rel="alternate" hreflang="x-default" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="NJ-Crew">
<meta property="og:locale" content="{'ar_AR' if lang == 'ar' else 'en_US'}">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{here}">
<meta property="og:image" content="{URL}social-card.png">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="{e(t['scene'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image:alt" content="{e(t['scene'])}">
<script type="application/ld+json">{about}</script>
<link rel="icon" href="{up}favicon.ico" sizes="any">
<link rel="icon" href="{up}logo/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="preload" href="{up}fonts/nj-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}site.css">
<script src="{up}scene.js" defer></script>
<script src="{up}site.js" defer></script>
<script src="{up}nj-signature.js" defer></script>
</head>
<body>
<a class="skip" href="#main">{e(t['skip'])}</a>
{HEADER[lang].replace('@UP@', up)}
<main id="main">
<section class="hero">
<div class="say"><h1><span>{e(t['h1'][0])}</span> <span>{e(t['h1'][1])}</span></h1>
<div><p>{e(t['lede'])}</p>
<p class="act"><a class="go" href="#start">{e(t['start'])}</a></p></div></div>
<div class="water"><div id="scene" role="img" aria-label="{e(t['scene'])}"></div></div>
<div class="river"><div class="play">
<div class="spoil"><h2>{e(t['break'])}</h2><p>{e(t['break_p'])}</p>
<fieldset><legend class="vh">{e(t['break'])}</legend>{switches}</fieldset></div>
<div class="says"><div class="judge"><p id="verdict" class="verdict" aria-live="polite">{e(t['pass'])}</p><div class="face" id="face" aria-hidden="true"><img class="yes" src="{up}art/yes.webp" alt="" width="541" height="343"><img class="no" src="{up}art/no.webp" alt="" width="537" height="331"></div></div>
<pre id="answer" dir="ltr" lang="en" tabindex="0">{e(chr(10).join(answers[0]))}</pre>
<p class="note">{t['real']}</p></div>
</div></div>
</section>
<section id="one" class="one"><div class="in">
<h2>{e(t['one_h'])}</h2><p class="lead">{e(t['one_p'])}</p>
<dl class="bars">
<div class="good"><dt>{e(t['good'])}</dt><dd><i></i><span class="mini" aria-hidden="true"><img src="{up}art/boat.webp" alt="" width="1474" height="290"><img class="a" src="{up}art/r1.webp" alt="" width="360" height="376"><img class="b" src="{up}art/r2.webp" alt="" width="381" height="367"><img class="c" src="{up}art/r3.webp" alt="" width="346" height="376"><img class="f" src="{up}art/boat.webp" alt="" width="1474" height="290"></span><b dir="ltr">+80.8%</b></dd></div>
<div class="bad"><dt>{e(t['bad'])}</dt><dd><i></i><span class="mini" aria-hidden="true"><img src="{up}art/boat.webp" alt="" width="1474" height="290"><img class="a" src="{up}art/r1.webp" alt="" width="360" height="376"><img class="b" src="{up}art/r2.webp" alt="" width="381" height="367"><img class="c" src="{up}art/r3.webp" alt="" width="346" height="376"><img class="f" src="{up}art/boat.webp" alt="" width="1474" height="290"></span><b dir="ltr">−70.0%</b></dd></div>
</dl>
<p class="end">{e(t['one_end'])}</p><p class="src">{t['one_src']}</p>
</div></section>
<section id="rules" class="rules"><div class="in"><img class="keeper" src="{up}art/no.webp" alt="" width="537" height="331" loading="lazy">
<h2>{e(t['rules_h'])}</h2><p class="lead"><img src="{up}logo/gate.svg" width="26" height="26" alt=""> {e(t['rules_p'])}</p>
<ol>
{items}</ol>
</div></section>
<section id="start" class="start"><div class="in"><div class="coat" aria-hidden="true"><img class="w" src="{up}art/arm.webp" alt="" width="333" height="285" loading="lazy"><img src="{up}art/lead.webp" alt="" width="363" height="661" loading="lazy"></div>
<div><h2>{e(t['start_h'])}</h2><p class="lead">{e(t['start_p'])}</p>
<div class="prompt"><p id="prompt">{e(t['prompt']).replace(REPO, f'<bdi>{REPO}</bdi>')}</p><button type="button" id="copy">{e(t['copy'])}</button></div></div>
<div><h3>{e(t['own_h'])}</h3><p>{e(t['own_p'])}</p>
<pre dir="ltr" lang="en" tabindex="0">git clone {REPO}
cd NJ-Crew
python tools/crew_check.py --selftest
python tools/crew_check.py plan examples/run --manifest examples/crew.example.json</pre></div>
<ul class="more">{more}</ul>
</div></section>
</main>
{FOOTER[lang].replace('@UP@', up)}
<script type="application/json" id="data">{data}</script>
</body>
</html>
'''


def main() -> int:
    answers = gate_answers()
    stale = []
    for lang, out in (('en', SITE / 'index.html'), ('ar', SITE / 'ar/index.html')):
        new = page(lang, answers)
        if '--check' in sys.argv:
            if not out.exists() or out.read_text(encoding='utf-8') != new:
                stale.append(out.relative_to(ROOT).as_posix())
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(new, encoding='utf-8', newline='\n')
    if stale:
        print('FAIL out of date:', ', '.join(stale))
        return 1
    print('PASS site', 'is up to date' if '--check' in sys.argv else 'written', f'({len(answers)} gate answers)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
