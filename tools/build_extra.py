#!/usr/bin/env python3
"""목차(index.html)·실전 연습장(practice/index.html)·README 빌더"""
import json, os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

REPO = B.REPO
chapters = [B.load(n) for n in range(1, 10)]
e = B.e

EXTRA_CSS = """
.idx-hero{padding:48px 0 24px}
.idx-hero .kicker{color:var(--gfp);font-weight:700;letter-spacing:.04em;font-size:13.5px}
.status{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.status span{background:var(--panel);border:1px solid var(--rule);border-radius:999px;padding:4px 12px;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin:16px 0 32px}
a.card{display:flex;flex-direction:column;text-decoration:none;color:var(--text);background:#fff;border:1px solid var(--rule);border-radius:18px;overflow:hidden;transition:box-shadow .2s,transform .2s}
a.card:hover{box-shadow:0 8px 24px rgba(30,30,60,.1);transform:translateY(-2px)}
a.card img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:#1b1830}
a.card .body{padding:14px 16px 16px}
a.card .chap{font-size:13px;color:var(--stain);font-weight:700}
a.card h3{margin:.3em 0 .4em;font-size:18px;line-height:1.4}
a.card p{font-size:14.5px;color:var(--muted);margin:0 0 8px}
.tags{display:flex;flex-wrap:wrap;gap:6px}
.tags span{font-size:12.5px;border:1px solid var(--rule);border-radius:999px;padding:1px 9px;color:var(--muted)}
.tags span.on{border-color:var(--gfp);color:var(--gfp)}
a.card.final{border:2px solid var(--amber)}
a.card.final .ph{aspect-ratio:16/9;display:grid;place-items:center;background:linear-gradient(135deg,#fff4dc,#f3f7ff);font-size:44px}
h2.part small{font-size:15px;color:var(--muted);font-weight:400;margin-left:8px}
.pdftable td,.pdftable th{font-size:14.5px}
/* practice */
.story{background:var(--panel);border:1px solid var(--rule);border-radius:14px;padding:14px 16px;margin:12px 0}
.ctlgrid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:12px 0}
@media (max-width:860px){.ctlgrid{grid-template-columns:1fr}}
.ctlbox{border-radius:14px;padding:12px 16px;border:2px solid}
.ctlbox.env{border-color:#93d1b2;background:#f1fbf6}.ctlbox.dec{border-color:#9db7ee;background:#f3f7ff}
.ctlbox h4{margin:0 0 6px}
.graphs{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:12px 0}
@media (max-width:860px){.graphs{grid-template-columns:1fr}}
.gbox{margin:0;border:1px solid var(--rule);border-radius:14px;padding:8px;background:#fff}
.gbox figcaption{font-size:14px;font-weight:700;margin:4px 6px 6px}
.gbox svg{width:100%;display:block}
.missions{border:2px dashed var(--amber);border-radius:14px;padding:12px 16px;margin:12px 0;background:#fffdf5}
.missions h4{margin:0 0 6px}.missions ul{list-style:none;padding-left:4px}.missions li{margin:6px 0}.missions li.ok{color:var(--ok);font-weight:700}
.learn{font-size:14.5px;margin:10px 0}
.wrapup{background:var(--panel);border:1px solid var(--rule);border-radius:16px;padding:16px 20px;margin:24px 0}
"""

def head(title, desc, og, canon, depth=''):
    return (f'<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            f'<title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="author" content="{B.AUTHOR_FULL}">'
            f'<meta name="ahnboat:skill" content="{B.SKILL}"><link rel="canonical" href="{canon}">'
            f'<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{depth}assets/{og}">'
            f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
            f'<style>{B.CSS}{EXTRA_CSS}</style>')

BLURB = {
 1:('원리 편','문장이 토큰과 숫자가 되고, 의미가 좌표가 되고, 다음 낱말을 확률로 고르는 과정을 직접 눌러 봅니다. 온도, 어텐션까지.',['토큰 단계 넘기기','낱말 지도','다음 낱말 뽑기','어텐션 색칠']),
 2:('개념 편','목적·맥락·형식으로 대본을 쓰고, 코드와 다른 점, 예시로 가르치기, 다섯 규칙, 고쳐 쓰기 루프, 보내기 전 점검표까지.',['대본 조립기','규칙 위반 찾기','개선 루프','점검표']),
 3:('기법 편','제로샷·원샷·퓨샷, 사고 사슬, RAFT·RAKTPF, 체이닝, 자기 평가, 샘플링과 투표, 평가 지표를 상황별 도구로.',['정확도 막대','챗봇 조립기','가중 투표','채점표']),
 4:('활용 편 ①','개념 공부, 시험 계획, 과제와 발표, 교수님 메일, 자기소개서·면접, SMART 목표, 그리고 제출 전 윤리 점검.',['구조화 조립기','발표 시간 계산','SMART 독서','윤리 점검']),
 5:('활용 편 ②','RTP-ASK-FC로 패션몰과 카페의 퍼널·손익·손익분기점을 계산합니다. 교안 숫자의 계산식 두 곳을 바로잡았습니다.',['8요소 주문서','패션몰 손익','카페 손익분기','SMART KPI']),
 6:('활용 편 ③','R·T·P·A·S·K·F·C 여덟 요소로 카페·쇼핑몰 창업 과정 전체를 설계하고, 고급 기법과 법적 점검까지.',['메뉴 주문서','목표 쪼개기','목표 역산','가격·이름 투표']),
 7:('활용 편 ④','캐릭터 프롬프트 6요소, 앵글과 샷, 표정 강도와 마스코트, Stickman 동작, 사양서와 파일 규칙, 피팅 검수.',['설계도 조립기','샷 고르기','R-T-S-C','피팅 검수']),
 8:('활용 편 ⑤','분류와 회귀를 프롬프트로 설계합니다. Fish 보류 규칙, Iris 계층 분류, 무게 회귀, 혼동행렬, 과적합까지.',['Iris 분류기','직선 맞추기','혼동행렬','개선 체크리스트']),
 9:('고급 편','프롬프트 바깥에 자료 범위·형식·관문·기록을 세우는 하네스 프롬프팅. 4계층, 관문 설계, 실패 5종, 12주 계획.',['계층 진단','하네스 조립기','실패 유형','단계 진단']),
}
PDFS = {1:[('교안','docs/pdf/ch01_lecture.pdf'),('12컷 만화','docs/pdf/ch01_comic.pdf')],2:[('교안','docs/pdf/ch02_lecture.pdf'),('12컷 만화','docs/pdf/ch02_comic.pdf')],4:[('교안','docs/pdf/ch04_lecture.pdf'),('12컷 만화','docs/pdf/ch04_comic.pdf')],5:[('교안','docs/pdf/ch05_lecture.pdf')],6:[('교안','docs/pdf/ch06_lecture.pdf')],7:[('교안','docs/pdf/ch07_lecture.pdf')]}

def index():
    H = [head('생성형 AI 활용 전략 — AI 연구실 해설 (목차)', '강의 「생성형 AI 활용 전략」 교안 9장을 처음 오신 분도 끝까지 읽을 수 있는 인터랙티브 해설 페이지로 옮긴 시리즈의 목차.', 'og_index.webp', B.SITE)]
    ld = {"@context": "https://schema.org", "@type": "Course", "name": "생성형 AI 활용 전략", "description": "생성형 AI의 원리부터 프롬프트 설계, 대학생·창업·캐릭터·데이터 분석 활용, 하네스 프롬프팅까지 9장 해설 시리즈", "url": B.SITE, "inLanguage": "ko",
          "author": {"@type": "Person", "name": B.AUTHOR, "url": B.AUTHOR_URL}, "hasPart": [{"@type": "LearningResource", "position": c['num'], "name": c['title_full'], "url": B.SITE + c['file']} for c in chapters]}
    H.append(f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>')
    H.append('<header class="cover"><img src="assets/cover_index.webp" width="1600" height="900" alt="밤의 연구실 책장에 여러 권의 장이 꽂혀 있고, 그 앞에 박사·조수·초파리 연구원·주판봇이 서 있는 표지" fetchpriority="high" decoding="async"><span class="cover-chip">생성형 AI 활용 전략 · 목차</span></header>')
    H.append(f'''<main><section class="idx-hero"><div class="wrap"><div class="kicker">AI 연구실 해설 · 강의 시리즈 · 목차</div><h1>생성형 AI 활용 전략</h1>
<p class="byline">글 · {B.AUTHOR} (<a href="{B.AUTHOR_URL}">소개</a>) · (주)M-Robo 대표</p>
<p>강의 교안 한 장을 해설 페이지 하나로 옮겼습니다. AI를 처음 접하는 분도 끝까지 읽을 수 있게, 장마다 “처음 오신 분께 — 3줄”로 시작하고, 버튼과 슬라이더를 직접 움직여 보며 배웁니다. 장을 고르면 해설 페이지로 이동하고, 각 페이지 맨 위 “← 목차”로 돌아옵니다.</p>
<div class="status"><span>본문 9장 · 모두 공개</span><span>마지막 장 · 실전 연습장</span><span>흰 배경 · 비전공자판</span></div>
<div class="dialog">{B.say('doc','doc_front','1장의 “AI는 글을 어떻게 읽나”에서 출발해, 9장의 “AI에게 일하는 틀 씌우기”까지 차례로 이어집니다. 앞 장의 한계가 다음 장의 이유가 되도록 엮었어요.', True)}{B.say('asst','asst_smile','장마다 수식이 나오면 제가 대신 물어볼게요. 코드·수식을 몰라도 됩니다.')}</div>
</div></section>
<section class="level" style="padding-top:24px"><div class="wrap"><h2 class="part">본문 <small>제1장 ~ 제9장</small></h2><div class="grid">''')
    for c in chapters:
        n = c['num']; ep, bl, tg = BLURB[n]
        H.append(f'<a class="card" href="{c["file"]}"><img src="assets/thumb_{n:02d}.webp" width="640" height="360" alt="{e(c["cover_alt"])}" loading="lazy" decoding="async"><div class="body"><span class="chap">제{n}장 · {ep}</span><h3>{e(c["title"])} — {e(c["subtitle"])}</h3><p>{bl}</p><div class="tags"><span class="on">공개</span>' + ''.join(f'<span>{t}</span>' for t in tg) + (f'<span>📄 PDF</span>' if n in PDFS else '') + '</div></div></a>')
    H.append('<a class="card final" href="practice/index.html"><div class="ph">🏪</div><div class="body"><span class="chap">마지막 장 · 실전 연습장</span><h3>가상의 사업장을 직접 운영해 보기</h3><p>카페 가격, 쇼핑몰 광고비, 메일 분류 기준선, AI 업무팀의 품질 관문 수를 정하고, 미션 3개씩을 풀며 배운 것을 써 봅니다.</p><div class="tags"><span class="on">공개</span><span>시뮬레이터 4장면</span><span>미션 12개</span></div></div></a>')
    H.append('</div>')
    rows = ''.join(f'<tr><td>제{n}장</td><td>{e(chapters[n-1]["src_title"])}</td><td>' + ' · '.join(f'<a href="{p}" download>{l} PDF</a>' for l, p in PDFS.get(n, [])) + ('' if n in PDFS else '<span class="mut">준비 중</span>') + '</td></tr>' for n in range(1, 10))
    H.append(f'<h2>교안 자료(PDF)</h2><p class="sub">교안 원본 PDF와 12컷 만화가 있는 장은 아래에서 내려받을 수 있습니다. 해설 페이지의 순서와 내용은 교안 원고(9장)를 따릅니다.</p><div class="tw"><table class="tb pdftable"><thead><tr><th>장</th><th>교안 제목</th><th>내려받기</th></tr></thead><tbody>{rows}</tbody></table></div>')
    H.append('''<h2>이렇게 읽어요</h2><div class="steps">
<div><span class="n">1</span><h4>3줄부터</h4><p>“처음 오신 분께” 상자에 무엇을 · 왜 · 업무에서는이 있습니다. 영어 약어도 그 상자에서 풀어 줍니다.</p></div>
<div><span class="n">2</span><h4>직접 움직여 보기</h4><p>단계마다 연구실 식구들이 “이걸 눌러 봐”라고 알려 줍니다. 실험은 모두 설명용 모형이며 실제 AI를 부르지 않습니다.</p></div>
<div><span class="n">3</span><h4>AI 판단 코너</h4><p>AI가 낸 결과에서 이상한 점을 찾는 코너가 장마다 있습니다. 결과를 그대로 믿지 않고 확인하는 연습입니다.</p></div></div>
<h2 style="margin-top:32px">등장인물</h2><div class="cast">
<div><img data-img="doc_front" alt="" aria-hidden="true"><b style="color:var(--c-doc)">박사</b><span class="role">연구실 책임자이자 친절한 선생님</span></div>
<div><img data-img="asst_smile" alt="" aria-hidden="true"><b style="color:var(--c-asst)">조수(하루)</b><span class="role">실험 진행 · 숫자 발표 · 수식 질문</span></div>
<div><img data-img="fly_clip" alt="" aria-hidden="true"><b style="color:var(--c-fly)">초파리 연구원</b><span class="role">의심하는 쪽 · “확인했어?”</span></div>
<div><img data-img="robo_smile" alt="" aria-hidden="true"><b style="color:var(--c-robo)">주판봇</b><span class="role">성급하게 확신하는 쪽</span></div></div>
</div></section></main>''')
    H.append(f'<footer class="foot"><div class="wrap"><p>글 · {B.AUTHOR} (<a href="{B.AUTHOR_URL}">{B.AUTHOR_URL}</a>) · (주)M-Robo 대표</p><p>원자료: 「생성형 AI 활용 전략」 교안 제1~9장. 캐릭터: <a href="https://github.com/adminmrobo/fruitfly-lab-expressions">fruitfly-lab-expressions</a> · 저장소: <a href="https://github.com/adminmrobo/generative-ai-prompt-strategy">adminmrobo/generative-ai-prompt-strategy</a></p></div></footer>')
    H.append('<script>window.GLOSSARY={};var SPRITE=' + json.dumps(B.SPRITE) + ';var SPRITE_ALIAS=' + json.dumps(B.ALIAS) + ';</script><script>' + B.JS + '</script></body></html>\n')
    return '\n'.join(H)

def practice():
    JSP = open(os.path.join(B.HERE, 'practice.js'), encoding='utf-8').read()
    H = [head('실전 연습장 — 생성형 AI 활용 전략', '카페 가격, 쇼핑몰 광고비, 메일 분류 기준선, AI 업무팀 품질 관문을 직접 정하며 1~9장에서 배운 것을 써 보는 시뮬레이터.', 'og_index.webp', B.SITE + 'practice/index.html', '../')]
    H.append('</head><body><div id="prog" aria-hidden="true"></div>')
    H.append('<nav class="top"><a class="logo" href="../index.html"><b>←</b> 목차 · <b>실전 연습장</b></a><div class="links"><a href="#cafe">카페</a><a href="#mall">쇼핑몰</a><a href="#sort">분류 센터</a><a href="#team">AI 업무팀</a><a href="#wrap">마무리</a></div></nav><main>')
    H.append(f'''<section class="idx-hero"><div class="wrap"><div class="kicker">생성형 AI 활용 전략 · 마지막 장</div><h1>실전 연습장<br><span style="color:var(--stain);font-size:.6em">가상의 사업장을 직접 운영해 보기</span></h1>
<p class="q" style="font-size:19px;border-left:4px solid var(--amber);padding-left:14px">AI가 정답을 알려 주지 않는 결정 — 가격, 광고비, 기준선, 관문 수 — 을 내가 직접 정하면 어떻게 될까?</p>
<p>장면마다 <b style="color:var(--gfp)">초록 상자</b>는 시장 환경(조건), <b style="color:var(--info)">파란 상자</b>는 내 결정입니다. 성적표와 두 그래프가 바로 바뀌고, 연구실 식구들이 상태에 따라 말을 겁니다. 미션 3개는 직접 조작해야만 통과 표시가 됩니다.</p>
<div class="dialog">{B.say('doc','doc_front','미션은 늘 세 가지입니다. ① 최적을 찾고, ② 그럴듯한 함정을 직접 확인하고, ③ 조건을 바꿔도 같은 방법으로 다시 찾을 수 있는지.', True)}</div>
<div class="ctl" id="tabs" role="tablist" aria-label="사업장 고르기"></div></div></section>
<section class="level" style="padding-top:8px"><div class="wrap" id="stage"></div></section>
<section class="level" id="wrap"><div class="wrap"><h2>마무리 — 네 장면이 함께 묻는 것</h2><div class="wrapup"><p>카페 가격의 꼭대기, 광고비의 꼭대기, 분류 기준선의 바닥, 관문 수의 바닥. 네 장면 모두 “더 많이·더 높이”가 답이 아니었습니다. 한쪽이 좋아지면 다른 쪽이 나빠지는 두 힘(남는 돈과 손님 수, 방문자와 광고비, 놓침과 막음, 오류와 확인 시간)이 만나는 자리에 답이 있었고, 그 자리는 조건이 바뀌면 함께 움직였습니다. AI에게 이런 결정을 물을 때도 마찬가지입니다. 무엇과 무엇이 맞서는지(목적·제약)를 프롬프트에 적고, AI가 낸 숫자가 그 꼭대기 근처인지 직접 확인하세요.</p>
<p class="limit"><b>모형의 한계</b> — 네 장면의 수요·방문·점수 분포·오류 감소 공식은 원리를 보이려고 단순하게 만든 교육용 예시입니다. 숫자는 실제 시장 자료가 아니며, 경영·투자 권고가 아닙니다.</p></div>
<p>배운 곳: <a href="../05_startup_prompt.html">5장</a> · <a href="../06_prompt_startup.html">6장</a> · <a href="../08_data_analysis.html">8장</a> · <a href="../09_harness_prompting.html">9장</a> · <a href="../index.html">전체 목차</a></p></div></section></main>''')
    H.append(f'<footer class="foot"><div class="wrap"><p>글 · {B.AUTHOR} (<a href="{B.AUTHOR_URL}">{B.AUTHOR_URL}</a>) · (주)M-Robo 대표</p></div></footer>')
    H.append('<script>window.GLOSSARY={};var SPRITE=' + json.dumps(B.SPRITE) + ';var SPRITE_ALIAS=' + json.dumps(B.ALIAS) + ';</script><script>' + B.JS + '</script><script>' + JSP + '</script></body></html>\n')
    return '\n'.join(H)

if __name__ == '__main__':
    out = index(); bad = B.check_forbidden('index', out); print('index forbidden', bad)
    open(os.path.join(REPO, 'index.html'), 'w', encoding='utf-8').write(out)
    os.makedirs(os.path.join(REPO, 'practice'), exist_ok=True)
    out = practice(); bad = B.check_forbidden('practice', out); print('practice forbidden', bad)
    open(os.path.join(REPO, 'practice', 'index.html'), 'w', encoding='utf-8').write(out)
    print('ok')
