#!/usr/bin/env python3
"""생성형 AI 활용 전략 · 연구실 해설 페이지 빌더 (흰 배경판)
사용: python3 build.py 01 02 ...   (인자 없으면 전부)
"""
import json, html, os, sys, re, importlib.util, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
_P = os.path.dirname(HERE)
REPO = _P if os.path.exists(os.path.join(_P, 'index.html')) and os.path.basename(HERE) == 'tools' else os.path.join(_P, 'repo')
SITE = 'https://adminmrobo.github.io/generative-ai-prompt-strategy/'
AUTHOR = '안상선'
AUTHOR_FULL = '안상선 ((주)M-Robo 대표)'
AUTHOR_URL = 'https://adminmrobo.github.io/who_am_i/who_am_i.html'
SERIES = '생성형 AI 활용 전략 · AI 연구실 해설'
SKILL = 'ai-lab-explainer-plain 1.6'
TODAY = '2026-12-01'

CSS = open(os.path.join(HERE, 'shell.css'), encoding='utf-8').read()
JS = open(os.path.join(HERE, 'shell.js'), encoding='utf-8').read()
SPRITE = json.load(open(os.path.join(HERE, 'sprite.json'), encoding='utf-8'))
ALIAS = {"doc_front": "doc_e08", "doc_think": "doc_e09", "doc_magic": "doc_e16", "doc_judge": "doc_e10", "doc_board": "doc_e07", "doc_calm": "doc_e13",
         "asst_smile": "asst_e13", "asst_ledger": "asst_e07", "asst_spark": "asst_e01", "asst_shock": "asst_e24", "asst_report": "asst_e07",
         "fly_point": "fly_e08", "fly_clip": "fly_e10", "fly_cry": "fly_e21", "fly_magnify": "fly_e07", "fly_type": "fly_e09", "fly_arms": "fly_e16", "fly_calm": "fly_e13",
         "robo_coin": "robo_e16", "robo_smile": "robo_e13", "robo_happy": "robo_e12", "robo_chart": "robo_e07", "robo_wow": "robo_e04", "robo_calc": "robo_e09"}
NAMES = {'doc': '박사', 'asst': '조수(하루)', 'fly': '초파리 연구원', 'robo': '주판봇'}
DEFMOOD = {'doc': 'doc_think', 'asst': 'asst_smile', 'fly': 'fly_point', 'robo': 'robo_coin'}

# 금지어 목록(검사용, 글자 그대로 쓰지 않으려고 16진수로 저장)
FORBID = [bytes.fromhex(h).decode() for h in ['ec82aceb8ba4eba6ac', 'eab480ed86b5', 'ecb9b8', 'ec8898ed8facec9e90', 'ed86b5ed8facec9e90', 'ec8898ed9599ec9d8420ed8faceab8b0', 'ec8898ed959920ed8faceab8b0', '7375706f6a61']]


def e(s):
    return html.escape(str(s), quote=True)


def say(who, mood, text, edu=False):
    mood = mood or DEFMOOD[who]
    return (f'<div class="say{" edu" if edu else ""}" data-who="{who}"><img class="who" data-img="{mood}" alt="" aria-hidden="true">'
            f'<div><b class="name">{NAMES[who]}</b><p>{text}</p></div></div>')


def dialog(lines, edu_first=False):
    out = []
    for i, ln in enumerate(lines):
        who, mood, text = ln[0], ln[1], ln[2]
        out.append(say(who, mood, text, edu=(who == 'doc' and len(ln) > 3 and ln[3] == 'edu')))
    return '<div class="dialog">' + ''.join(out) + '</div>'


def table(head, rows, cls='tb'):
    h = '<div class="tw"><table class="' + cls + '"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in head) + '</tr></thead><tbody>'
    for r in rows:
        h += '<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return h + '</tbody></table></div>'


def widget(w):
    cfg = dict(w)
    t = cfg.pop('type'); title = cfg.pop('title', ''); hint = cfg.pop('hint', '')
    js = json.dumps(cfg, ensure_ascii=False).replace('</', '<\\/')
    return (f'<section class="panel" data-w="{t}"><h3>{title}</h3>' + (f'<p class="hint">{hint}</p>' if hint else '') +
            f'<script type="application/json" class="wcfg">{js}</script></section>')


def quiz(qs):
    js = json.dumps(qs, ensure_ascii=False).replace('</', '<\\/')
    return f'<div class="quiz"><h4>확인 퀴즈</h4><script type="application/json">{js}</script></div>'


def why_box(w):
    return ('<div class="box why"><h4>💡 왜 이 방법을 쓰나</h4><ol>'
            f'<li><b>문제 상황</b> — {w["problem"]}</li><li><b>앞 방법의 한계</b> — {w["limit"]}</li><li><b>해법</b> — {w["solve"]}</li></ol>'
            f'<div class="easy"><b>쉽게 말하면</b> {w["easy"]}</div></div>')


def math_box(m):
    h = '<div class="box math"><h4>🧮 수학 수식을 어려워하는 조수가 대신 물어봅니다</h4>'
    h += f'<div class="mq"><img data-img="asst_shock" alt="" aria-hidden="true"><p><b>조수(하루)</b> {m["q"]}</p></div>'
    h += f'<p><b>학교 수학으로 보면</b> {m["school"]}</p>'
    if m.get('formula'):
        h += f'<div class="formula">{m["formula"]}</div>'
    h += '<table class="parts">' + ''.join(f'<tr><td>{a}</td><td><b>{b}</b> — {c}</td></tr>' for a, b, c in m['parts']) + '</table>'
    h += '<div class="calc"><b>숫자로 한 번 해 보기</b>' + ''.join(f'<div>{x}</div>' for x in m['calc']) + '</div>'
    h += f'<div class="mq"><img data-img="asst_spark" alt="" aria-hidden="true"><p><b>조수(하루)</b> {m["comment"]}</p></div></div>'
    return h


def review_box(r):
    return f'<div class="box review"><h4>⏱ 30초 복습 — {r["t"]}</h4><p>{r["p"]}</p></div>'


def aicheck_box(a):
    h = f'<div class="box aicheck"><h4>🔎 AI 판단 코너 — {a["t"]}</h4><p>{a["situation"]}</p>'
    if a.get('ai'):
        h += f'<div class="out"><h5>AI가 내놓은 답(설명용 예시)</h5>{a["ai"]}</div>'
    h += '<p><b>이상한 곳을 찾아보세요.</b> 생각해 본 뒤 펼쳐 보세요.</p><details><summary>박사의 확인 질문 보기</summary><ol>' + ''.join(f'<li>{x}</li>' for x in a['checks']) + '</ol>'
    h += f'<p class="interp">{a["lesson"]}</p></details></div>'
    return h


def scene_fig(num, tail, after=None):
    """assets/sc_NN_tail.webp 가 있을 때만 장면 그림을 넣는다."""
    import images as IM
    for (cn, t, aft, _ko, _en, _p, alt, cap) in IM.SCENES:
        if cn == num and t == tail and (after is None or aft == after):
            key = IM.scene_key(num, tail)
            if os.path.exists(os.path.join(REPO, 'assets', key + '.webp')):
                return (f'<figure class="scene"><img class="px" src="assets/{key}.webp" width="1200" height="800" '
                        f'alt="{e(alt)}" loading="lazy" decoding="async"><figcaption>{cap}</figcaption></figure>')
    return ''


def level(L, i):
    h = f'<section class="level" id="lv{i}"><div class="wrap">'
    h += f'<div class="lvhead"><span class="lvnum">단계 {i}</span><div class="tags">' + ''.join(f'<span class="tag">{t}</span>' for t in L.get('tags', [])) + '</div></div>'
    h += f'<h2>{L["title"]}</h2>'
    if L.get('where'):
        h += f'<p class="where">🗺 {L["where"]}</p>'
    if L.get('open'):
        h += dialog([('doc', L['open'][0], L['open'][1], 'edu')])
    for p in L.get('intro', []):
        h += f'<p>{p}</p>'
    if L.get('review'):
        h += review_box(L['review'])
    if L.get('why') or L.get('math'):
        boxes = (why_box(L['why']) if L.get('why') else '') + (math_box(L['math']) if L.get('math') else '')
        h += f'<div class="twobox">{boxes}</div>' if (L.get('why') and L.get('math')) else boxes
    if L.get('table'):
        h += table(*L['table'])
    if L.get('daily'):
        d = L['daily']
        h += f'<div class="daily"><div><b>🏠 일상으로 치면</b>{d[0]}</div><div><b>🏢 {d[1]}</b>{d[2]}</div></div>'
    if L.get('talk'):
        h += dialog(L['talk'])
    for w in L.get('widgets', []):
        h += widget(w)
    if L.get('solve'):
        h += '<div class="solve"><b>풀이 — 화면에서 본 것을 정리하면</b><ol>' + ''.join(f'<li>{x}</li>' for x in L['solve']) + '</ol></div>'
    if L.get('interp'):
        h += dialog([('doc', 'doc_judge', L['interp'], 'edu')])
    if L.get('limit'):
        h += f'<p class="limit"><b>이 단계의 한계</b> — {L["limit"]}</p>'
    if L.get('aicheck'):
        h += aicheck_box(L['aicheck'])
    if L.get('code'):
        h += '<details class="code"><summary>교안의 코드로 보면 (몰라도 됩니다)</summary>' + ''.join(f'<pre>{e(c)}</pre><p>{m}</p>' for c, m in L['code']) + '</details>'
    if L.get('quiz'):
        h += quiz(L['quiz'])
    return h + '</div></section>'


def kg_json(C):
    slug = C['slug']
    nodes = [{"id": f"lab:concept/{slug}/{k}", "type": "Concept", "label": {"ko": t}, "definition": {"ko": d}, "anchor": f"#{a}"} for k, (t, d, a) in enumerate(C['kg']['terms'])]
    edges = []
    for a, b in zip(C['kg']['path'], C['kg']['path'][1:]):
        edges.append({"from": a, "to": b, "type": "precedes"})
    return {"version": "1.1", "page": slug, "series": SERIES, "chapter": C['num'], "nodes": nodes, "path": C['kg']['path'], "edges": edges,
            "questions": C['kg']['questions'], "skill": SKILL}


def jsonld(C):
    url = SITE + C['file']
    return {"@context": "https://schema.org", "@type": "LearningResource", "name": C['title_full'], "description": C['desc'], "url": url,
            "inLanguage": "ko", "author": {"@type": "Person", "name": AUTHOR, "url": AUTHOR_URL, "affiliation": "(주)M-Robo"},
            "isPartOf": {"@type": "Course", "name": "생성형 AI 활용 전략", "url": SITE}, "position": C['num'], "datePublished": TODAY,
            "learningResourceType": "interactive explainer", "educationalLevel": "입문",
            "teaches": [t for t, _, _ in C['kg']['terms']],
            "hasPart": {"@type": "DefinedTermSet", "name": C['title'] + ' 낱말 모음',
                        "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": d} for t, d, _ in C['kg']['terms']]},
            "isBasedOn": {"@type": "Book", "name": f"생성형 AI 활용 전략 교안 제{C['num']}장 — {C['src_title']}", "author": AUTHOR}}


def csl(C):
    return [{"id": f"ahn2026genai{C['num']:02d}", "type": "webpage", "title": C['title_full'], "author": [{"family": "안", "given": "상선"}],
             "issued": {"date-parts": [[2026, 12, 1]]}, "URL": SITE + C['file'], "container-title": SERIES, "language": "ko"},
            {"id": f"ahn2026textbook{C['num']:02d}", "type": "chapter", "title": C['src_title'], "author": [{"family": "안", "given": "상선"}],
             "container-title": "생성형 AI 활용 전략 (교안)", "issued": {"date-parts": [[2026]]}, "language": "ko"}]


def bibtex(C):
    return (f"@misc{{ahn2026genai{C['num']:02d},\n  author = {{안상선}},\n  title = {{{C['title_full']}}},\n  howpublished = {{{SERIES}}},\n"
            f"  year = {{2026}},\n  url = {{{SITE + C['file']}}},\n  note = {{생성형 AI 활용 전략 교안 제{C['num']}장 해설}}\n}}\n")


def page(C, chapters):
    n = C['num']
    prev_c = next((c for c in chapters if c['num'] == n - 1), None)
    next_c = next((c for c in chapters if c['num'] == n + 1), None)
    url = SITE + C['file']
    og = f'assets/og_{n:02d}.webp'
    H = ['<!DOCTYPE html>\n<html lang="ko"><head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">']
    H.append(f'<title>{e(C["title_full"])} — AI 연구실 해설</title>')
    H.append(f'<meta name="description" content="{e(C["desc"])}">')
    H.append(f'<meta name="author" content="{AUTHOR_FULL}">')
    H.append(f'<meta name="ahnboat:skill" content="{SKILL}">')
    H.append(f'<link rel="canonical" href="{url}">')
    for k, v in [('og:type', 'article'), ('og:title', C['title_full'] + ' — AI 연구실 해설'), ('og:description', C['desc']), ('og:image', og), ('og:url', url)]:
        H.append(f'<meta property="{k}" content="{e(v)}">')
    H.append('<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">')
    for k, v in [('citation_title', C['title_full']), ('citation_author', AUTHOR), ('citation_publication_date', '2026/12/01'), ('dc.title', C['title_full']), ('dc.creator', AUTHOR), ('dc.language', 'ko'), ('dc.date', TODAY), ('dcterms.isPartOf', SERIES)]:
        H.append(f'<meta name="{k}" content="{e(v)}">')
    H.append(f'<style>{CSS}</style>\n<script type="application/ld+json" id="kg-ld">{json.dumps(jsonld(C), ensure_ascii=False, indent=1)}</script>\n</head><body>')
    H.append('<div id="prog" aria-hidden="true"></div>')
    links = ''.join(f'<a href="#{a}">{t}</a>' for a, t in ([('plain', '3줄'), ('why', '왜'), ('map', '큰 그림')] + [(f'lv{i+1}', L['nav']) for i, L in enumerate(C['levels'])] + [('duel', '대결'), ('summary', '정리'), ('kg', '지식 색인'), ('export', '꾸러미')]))
    H.append(f'<nav class="top" aria-label="섹션 바로가기"><a class="logo" href="index.html" title="시리즈 목차로"><b>←</b> 목차 · <b>{n}장</b></a><div class="links">{links}</div></nav>')
    H.append('<main>')
    H.append(f'<header class="cover" id="cover"><img class="px" src="assets/cover_{n:02d}.webp" width="1600" height="900" alt="{e(C["cover_alt"])}" fetchpriority="high" decoding="async"><span class="cover-chip">생성형 AI 활용 전략 · {n}장</span></header>')
    # hero
    h = '<header class="hero" id="top"><div class="wrap"><div class="hero-text">'
    h += f'<div class="eyebrow">생성형 AI 활용 전략 · 제{n}장 · {C["eyebrow"]}</div><h1>{C["title"]}<br><span style="color:var(--stain);font-size:.62em">{C["subtitle"]}</span></h1>'
    h += f'<p class="q">{C["question"]}</p>' + ''.join(f'<p>{p}</p>' for p in C['lead'])
    h += f'<p class="byline">글 · {AUTHOR} (<a href="{AUTHOR_URL}">소개</a>) · (주)M-Robo 대표 · 교안 「{C["src_title"]}」을 처음 오신 분을 위해 다시 썼습니다.</p>'
    nav = '<a href="index.html">📚 전체 목차</a>'
    if prev_c: nav += f'<a href="{prev_c["file"]}">← {prev_c["num"]}장 {e(prev_c["title"])}</a>'
    if next_c: nav += f'<a href="{next_c["file"]}">{next_c["num"]}장 {e(next_c["title"])} →</a>'
    h += f'<div class="chapnav">{nav}</div></div>'
    h += '<section class="kpis" aria-label="숫자로 보는 이 페이지">' + ''.join(f'<div class="kpi {c}"><b>{b}</b><span>{s}</span></div>' for b, s, c in C['kpis']) + '</section>'
    h += dialog(C['hero_talk'])
    pdf = '<div class="pdfbox" aria-label="교안 자료">'
    for lab, path in C.get('pdfs', []):
        pdf += f'<a href="{path}" download>📄 {lab}</a>'
    if not C.get('pdfs'):
        pdf += '<span>📄 이 장의 교안 PDF는 준비 중입니다</span>'
    pdf += '</div>'
    h += pdf + '</div></header>'
    H.append(h)
    # plain
    P = C['plain']
    h = '<section id="plain" class="level" aria-labelledby="plain-h"><div class="wrap"><div class="plain"><h2 id="plain-h">처음 오신 분께 — 이 페이지를 3줄로</h2><ol class="p3">'
    h += f'<li><b>무엇을</b><span>{P["what"]}</span></li><li><b>왜 중요한가</b><span>{P["why"]}</span></li><li><b>업무에서는</b><span>{P["work"]}</span></li></ol>'
    h += f'<p class="p3note">{P.get("note", "코드·수식을 몰라도 됩니다. 버튼과 슬라이더만 움직여 보세요.")}</p>'
    if C.get('abbr'):
        h += f'<details class="abbr"><summary>영어 글자·약어 풀이 ({len(C["abbr"])}개)</summary><ul>' + ''.join(f'<li><b>{a}</b> {b}</li>' for a, b in C['abbr']) + '</ul></details>'
    h += '</div></div></section>'
    H.append(h)
    # cast
    H.append('''<section class="level" id="cast"><div class="wrap"><h2>등장인물과 이 페이지 사용법</h2><div class="cast">
<div><img data-img="doc_front" alt="" aria-hidden="true"><b style="color:var(--c-doc)">박사</b><span class="role">연구실 책임자이자 친절한 선생님. 상황 질문으로 문을 열고, 숫자의 뜻을 풀어 줍니다.</span></div>
<div><img data-img="asst_smile" alt="" aria-hidden="true"><b style="color:var(--c-asst)">조수(하루)</b><span class="role">실험 진행과 숫자 발표. 수식이 어려우면 대신 물어봅니다.</span></div>
<div><img data-img="fly_clip" alt="" aria-hidden="true"><b style="color:var(--c-fly)">초파리 연구원</b><span class="role">의심하는 쪽. "그거 확인했어?"를 입에 달고 삽니다.</span></div>
<div><img data-img="robo_smile" alt="" aria-hidden="true"><b style="color:var(--c-robo)">주판봇</b><span class="role">성급하게 확신하는 쪽. AI가 낸 결과를 그대로 믿을 때가 많습니다.</span></div>
</div><div class="steps" style="margin-top:16px">
<div><span class="n">?</span><h4>밑줄을 눌러 보세요</h4><p>노란 점선 밑줄 낱말은 누르거나 마우스를 올리면 뜻이 나옵니다.</p></div>
<div><span class="n">▶</span><h4>직접 움직여 보기</h4><p>실험은 모두 설명용 모형입니다. 실제 AI를 부르지 않고, 교안의 예시와 정해진 규칙으로 화면이 바뀝니다.</p></div>
<div><span class="n">✓</span><h4>단계마다 확인 퀴즈</h4><p>점수는 저장되지 않습니다. 지금까지 맞힌 수: <span class="qscore qtotal">0 / 0</span></p></div>
</div></div></section>''')
    # why
    W = C['why']
    h = f'<section class="level" id="why"><div class="wrap"><h2>{W["title"]}</h2><p class="sub">{W["sub"]}</p>' + dialog(W.get('talk', [])) if W.get('talk') else f'<section class="level" id="why"><div class="wrap"><h2>{W["title"]}</h2><p class="sub">{W["sub"]}</p>'
    h += '<div class="steps">' + ''.join(f'<div><span class="n">{i+1}</span><h4>{t}</h4><p>{p}</p></div>' for i, (t, p) in enumerate(W['steps'])) + '</div></div></section>'
    H.append(h)
    # map
    M = C['map']
    h = f'<section class="level" id="map"><div class="wrap"><h2>{M["title"]}</h2><p class="sub">{M["sub"]}</p>'
    h += '<div class="bones">' + ''.join(f'<div class="bone {g}"><div class="L">{L}</div><div class="k">{k}</div><div class="e">{x}</div></div>' for L, k, x, g in M['bones']) + '</div>'
    h += table(['단계', '더하는 것', '새로 생기는 능력', '이 단계의 한계 → 다음 단계의 이유'], M['rows'])
    if M.get('review'):
        h += review_box(M['review'])
    h += '</div></section>'
    H.append(h)
    for i, L in enumerate(C['levels']):
        lv = level(L, i + 1)
        sc = scene_fig(n, 'mid', i + 1)
        H.append(lv[:-len('</div></section>')] + sc + '</div></section>' if sc else lv)
    # duel
    D = C['duel']
    h = f'<section class="level" id="duel"><div class="wrap"><h2>대결 — {D["title"]}</h2><p class="sub">{D["sub"]}</p>'
    h += f'<div class="duel"><div class="side a">{say("robo", "robo_chart", D["a"])}</div><div class="vs">VS</div><div class="side b">{say("fly", "fly_magnify", D["b"])}</div></div>'
    h += '<div class="scorebd">' + '<div class="row"><b>확인 항목</b><b style="color:var(--c-robo)">주판봇 주장</b><b style="color:var(--c-fly)">초파리 주장</b></div>' + ''.join(f'<div class="row"><span>{a}</span><span>{b}</span><span>{c}</span></div>' for a, b, c in D['rows']) + '</div>'
    h += dialog([('doc', 'doc_judge', D['verdict'], 'edu')] + D.get('after', [])) + '</div></section>'
    H.append(h)
    # summary
    S = C['summary']
    h = '<section class="level" id="summary"><div class="wrap"><h2>정리 — 한 장으로</h2><div class="sumgrid">' + ''.join(f'<div><b>{t}</b>{p}</div>' for t, p in S['cards']) + '</div>'
    if S.get('table'):
        h += table(*S['table'])
    h += '</div></section>'
    H.append(h)
    # outro
    O = C['outro']
    H.append(f'<section class="level" id="outro"><div class="wrap"><h2>{O["title"]}</h2>' + scene_fig(n, 'outro') + dialog(O['talk']) + (f'<p class="interp">{O["next"]}</p>' if O.get('next') else '') + '</div></section>')
    # kg
    K = C['kg']
    h = '<section class="level" id="kg"><div class="wrap"><h2>지식 색인 — 이 페이지에서 찾아보기</h2><p class="sub">낱말을 누르면 그 낱말을 다룬 자리로 갑니다.</p><div class="kgterms">'
    h += ''.join(f'<a href="#{a}"><b>{t}</b><span>{d}</span></a>' for t, d, a in K['terms']) + '</div>'
    h += '<h3>개념이 이어지는 순서</h3><div class="kgpath">' + '<i>→</i>'.join(f'<span>{x}</span>' for x in K['path']) + '</div>'
    h += '<h3>열린 질문</h3><ul>' + ''.join(f'<li>{q}</li>' for q in K['questions']) + '</ul></div></section>'
    H.append(h)
    # export
    cite = f'{AUTHOR} (2026). 「{C["title_full"]}」. {SERIES}. {url}'
    h = '<section class="level" id="export"><div class="wrap"><h2>온톨로지·서지 꾸러미 — 이 페이지의 지식을 가져가기</h2>'
    h += f'<h3>이 페이지 인용하기</h3><p class="cite" id="cite-txt">{e(cite)}</p><div class="dl"><button class="btn ghost" type="button" data-copy="cite-txt">인용문 복사</button></div>'
    h += '<h3>참고문헌</h3><ol>' + ''.join(f'<li id="ref{i+1}">{r}</li>' for i, r in enumerate(C['refs'])) + '</ol>'
    h += '<h3>내려받기</h3><div class="dl">'
    h += '<button class="btn" type="button" data-dl="kg-raw" data-name="' + C['slug'] + '.kg.json">지식 색인 JSON</button>'
    h += '<button class="btn" type="button" data-dl="kg-ld" data-name="' + C['slug'] + '.jsonld" data-type="application/ld+json">JSON-LD</button>'
    h += '<button class="btn" type="button" data-dl="refs-csl" data-name="' + C['slug'] + '.csl.json">CSL JSON</button>'
    h += '<button class="btn" type="button" data-dl="refs-bib" data-name="' + C['slug'] + '.bib" data-type="text/plain">BibTeX</button></div>'
    h += '<h3>예시값·설명용 모형인 것</h3><ul>' + ''.join(f'<li>{x}</li>' for x in C['caveats']) + '</ul>'
    h += f'<script type="application/json" id="kg-raw">{json.dumps(kg_json(C), ensure_ascii=False)}</script>'
    h += f'<script type="application/json" id="refs-csl">{json.dumps(csl(C), ensure_ascii=False)}</script>'
    h += f'<script type="text/plain" id="refs-bib">{e(bibtex(C))}</script>'
    h += '</div></section>'
    H.append(h)
    H.append('</main>')
    np = '<div class="nextprev">' + (f'<a href="{prev_c["file"]}">← {prev_c["num"]}장 {e(prev_c["title"])}</a>' if prev_c else '<a href="index.html">← 목차</a>') + (f'<a href="{next_c["file"]}">{next_c["num"]}장 {e(next_c["title"])} →</a>' if next_c else '<a href="practice/index.html">마지막 장 · 실전 연습장 →</a>') + '</div>'
    H.append(f'<footer class="foot"><div class="wrap">{np}<p>글 · {AUTHOR} (<a href="{AUTHOR_URL}">{AUTHOR_URL}</a>) · (주)M-Robo 대표</p><p>원자료: 「생성형 AI 활용 전략」 교안 제{n}장 「{e(C["src_title"])}」. 실험 화면의 숫자는 설명용 예시이며 실제 AI 호출 결과가 아닙니다. 캐릭터: <a href="https://github.com/adminmrobo/fruitfly-lab-expressions">fruitfly-lab-expressions</a></p></div></footer>')
    H.append('<script>window.GLOSSARY=' + json.dumps(C.get('glossary', {}), ensure_ascii=False) + ';var SPRITE=' + json.dumps(SPRITE) + ';var SPRITE_ALIAS=' + json.dumps(ALIAS) + ';</script>')
    H.append(f'<script>{JS}</script>\n</body></html>\n')
    return '\n'.join(H)


def check_forbidden(name, txt):
    vis = re.sub(r'<script[^>]*>var SPRITE=.*?</script>', '', txt, flags=re.S)
    vis = re.sub(r'data:image/[a-z]+;base64,[A-Za-z0-9+/=]+', '', vis)
    bad = []
    for w in FORBID:
        for m in re.finditer(re.escape(w), vis):
            ctx = vis[max(0, m.start() - 20):m.end() + 20].replace('\n', ' ')
            bad.append((w, ctx))
    return bad


def load(num):
    p = os.path.join(HERE, f'ch{num:02d}.py')
    spec = importlib.util.spec_from_file_location(f'ch{num:02d}', p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.CH


if __name__ == '__main__':
    nums = [int(a) for a in sys.argv[1:]] or list(range(1, 10))
    have = [n for n in range(1, 10) if os.path.exists(os.path.join(HERE, f'ch{n:02d}.py'))]
    chapters = [load(n) for n in have]
    ok = True
    for C in chapters:
        if C['num'] not in nums:
            continue
        out = page(C, chapters)
        bad = check_forbidden(C['file'], out)
        if bad:
            ok = False
            print('!! 금지어', C['file'], bad[:8])
        open(os.path.join(REPO, C['file']), 'w', encoding='utf-8').write(out)
        print('wrote', C['file'], len(out))
    sys.exit(0 if ok else 1)
