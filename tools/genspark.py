# -*- coding: utf-8 -*-
"""Genspark 요청 꾸러미 만들기.

  python3 genspark.py            # docs/genspark/ 에 요청문 8개 + README 생성
  python3 genspark.py --zip OUT  # 참고 그림(캐릭터 4장 + 그림체 기준)까지 넣은 zip

캐릭터 팩 위치는 환경변수 CHAR_PACK(기본 ../../chars/images)로 바꿀 수 있다.
"""
import os, sys, zipfile
import images as IM

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(REPO, 'docs', 'genspark')
PACK = os.environ.get('CHAR_PACK', os.path.join(REPO, '..', 'chars', 'images'))
REFS = [('ref_1_doctor.png', 'doctor/E13_neutral.png'), ('ref_2_haru.png', 'haru/E13_neutral.png'),
        ('ref_3_fruitfly.png', 'fruitfly/E13_neutral.png'), ('ref_4_jupanbot.png', 'jupanbot/E13_neutral.png')]
STYLE_REF = ('ref_5_style_cover05.webp', os.path.join(REPO, 'assets', 'cover_05.webp'))
ORDER = ['doc', 'asst', 'fly', 'robo']

# 요청 묶음: (파일, 제목, 비율, 키 목록)
SCENE_KEYS = [IM.scene_key(s[0], s[1]) for s in IM.SCENES]
REQS = [
    ('REQ_1_cover_index', '목차 표지 (그림체 기준 잡기)', '16:9', ['cover_index']),
    ('REQ_2_covers_01_04', '표지 1~4장', '16:9', ['cover_01', 'cover_02', 'cover_03', 'cover_04']),
    ('REQ_3_covers_06_09', '표지 6~9장', '16:9', ['cover_06', 'cover_07', 'cover_08', 'cover_09']),
    ('REQ_4_scenes_01_02', '장면 1·2장', '3:2', SCENE_KEYS[0:4]),
    ('REQ_5_scenes_03_04', '장면 3·4장', '3:2', SCENE_KEYS[4:8]),
    ('REQ_6_scenes_05_06', '장면 5·6장', '3:2', SCENE_KEYS[8:12]),
    ('REQ_7_scenes_07_08', '장면 7·8장', '3:2', SCENE_KEYS[12:16]),
    ('REQ_8_scenes_09', '장면 9장', '3:2', SCENE_KEYS[16:18]),
]


def cover_prompt(c):
    key, title, ko, en, poses, alt = c
    lines = ['Website top cover illustration, wide 16:9.', IM.STYLE_EN,
             'Match the character designs of the attached reference images exactly (same faces, hair, outfits, colors).',
             f'Scene: {en}.', 'All four characters together:']
    for k in ORDER:
        lines.append(f'  {IM.CHARS_EN[k]}, {poses[k][1]};')
    lines += ['Composition: keep every face and hand inside the central safe area (12% margin left and right, 10% top, 18% bottom); keep the bottom-left corner dark and simple for a title chip.',
              IM.BAN_EN]
    return '\n'.join(lines)


def scene_prompt(s):
    num, tail, after, ko, en, poses, alt, cap = s
    lines = ['Story scene illustration for a web article, 3:2 landscape.', IM.STYLE_EN,
             'Match the character designs of the attached reference images exactly (same faces, hair, outfits, colors).',
             f'Scene: {en}.', 'Characters:']
    for k in ORDER:
        lines.append(f'  {IM.CHARS_EN[k]}, {poses[k][1]};')
    lines += ['Composition: faces and hands away from the edges, clear readable action, soft vignette.', IM.BAN_EN]
    return '\n'.join(lines)


def ko_block(key, kind, ko, poses, alt, extra=''):
    t = [f'### `{key}` {extra}', '', f'- 장면: {ko}']
    t += [f'- {IM.CHARS_KO[k]}: {poses[k][0]}' for k in ORDER]
    t += [f'- alt: {alt}', '']
    return t


def build_docs():
    os.makedirs(OUT, exist_ok=True)
    cov = {c[0]: c for c in IM.COVERS}
    sc = {IM.scene_key(s[0], s[1]): s for s in IM.SCENES}
    for fn, title, ratio, keys in REQS:
        t = [f'# {fn[:5]} — {title} ({ratio}, {len(keys)}장)', '',
             '**새 대화 하나에서** 아래 순서대로 보냅니다. 참고 그림은 첫 메시지에 한 번 올립니다.', '',
             '**첨부:** `ref_1_doctor.png` `ref_2_haru.png` `ref_3_fruitfly.png` `ref_4_jupanbot.png` + 그림체 기준 '
             + ('`ref_5_style_cover05.webp`' if fn.startswith('REQ_1') else '받아 둔 `cover_index` (없으면 `ref_5_style_cover05.webp`)'), '',
             '**첫 메시지에 붙여 넣기 ↓**', '```',
             f'이 대화에서 웹페이지용 그림 {len(keys)}장을 차례로 만들 거야. 첨부한 네 캐릭터(박사, 조수, 초파리 연구원, 주판봇)의 얼굴·머리·옷·색을 그대로 지키고, 마지막 첨부 그림의 그림체를 따라 줘.',
             f'공통: 비율 {ratio}, {IM.STYLE_KO}. 그림 안에 글자·숫자·로고 금지. 한 번에 한 장씩, 내가 보내는 영어 지시문대로 그려 줘.',
             '```', '']
        for i, k in enumerate(keys, 1):
            if k in cov:
                c = cov[k]
                t += ko_block(k, 'cover', c[2], c[4], c[5], f'— {c[1]}')
                p = cover_prompt(c)
            else:
                s = sc[k]
                where = f'{s[2]}단계 뒤' if s[2] else '아웃트로'
                t += ko_block(k, 'scene', s[3], s[5], s[6], f'— {s[0]}장 {where}')
                p = scene_prompt(s)
            t += [f'**{i}번째로 보내기 ↓** (받으면 `{k}.png`로 저장)', '```', p, '```', '']
        t += ['**고칠 때 (같은 대화에서):** `Same four characters, same art style and composition. Change only: {고칠 점}. Still no text.`', '']
        open(os.path.join(OUT, fn + '.md'), 'w').write('\n'.join(t))

    # README
    allkeys = [k for _, _, _, ks in REQS for k in ks]
    R = ['# Genspark 그림 요청 꾸러미 — 생성형 AI 활용 전략', '',
         f'필요한 그림은 모두 **{len(allkeys)}장**입니다. 표지 {len(IM.COVERS)}장(16:9)과 장면 {len(IM.SCENES)}장(3:2)입니다. 5장 표지는 이미 받은 그림을 그대로 씁니다.', '',
         '## 순서', '',
         '1. **REQ_1 목차 표지를 먼저** 받습니다. 그림체(픽셀 크기·색·캐릭터 비율)가 마음에 드는지 확인합니다.',
         '2. 마음에 들면 그 그림을 `cover_index.png`로 저장하고, REQ_2부터는 **그 그림을 그림체 기준으로** 함께 올립니다.',
         '3. 요청문 하나 = Genspark 대화 하나입니다. 같은 비율끼리 묶었습니다(표지 16:9, 장면 3:2).',
         '4. 받은 그림은 아래 체크리스트의 **키 이름 그대로** 저장합니다(png·jpg·webp 모두 됩니다).',
         '5. 모은 그림을 저에게 올리시거나 저장소에서 `python3 tools/import_images.py <폴더>`를 실행하면, 크기 맞추기·og·썸네일·페이지 다시 만들기까지 한 번에 됩니다.', '',
         '## 첨부할 참고 그림 (zip 안 `refs/`)', '',
         '| 파일 | 내용 |', '|---|---|',
         '| ref_1_doctor.png | 박사 기본 표정 (캐릭터 팩 fruitfly-lab-expressions) |',
         '| ref_2_haru.png | 조수(하루) 기본 표정 |',
         '| ref_3_fruitfly.png | 초파리 연구원 기본 표정 |',
         '| ref_4_jupanbot.png | 주판봇 기본 표정 |',
         '| ref_5_style_cover05.webp | 그림체 기준 — 이미 받은 5장 표지. 목차 표지를 받은 뒤에는 그것으로 바꿔 올립니다 |', '',
         '## 저장 이름 체크리스트', '',
         '| ☐ | 키 | 비율 | 요청문 | 들어가는 곳 |', '|---|---|---|---|---|']
    for fn, title, ratio, ks in REQS:
        for k in ks:
            if k.startswith('cover'):
                where = '목차 맨 위' if k == 'cover_index' else f'{int(k[-2:])}장 맨 위 + 목차 카드 + 공유 미리보기'
            else:
                s = sc[k]
                where = f'{s[0]}장 ' + (f'{s[2]}단계 뒤' if s[2] else '아웃트로')
            R.append(f'| ☐ | `{k}` | {ratio} | {fn} | {where} |')
    R += ['', '## 공통 규칙', '',
          f'- 그림체: {IM.STYLE_KO}. "작은 격자로 그린 뒤 확대"한 큰 네모 블록 그림은 다시 요청합니다.',
          '- 네 캐릭터 외형은 참고 그림 그대로입니다. 로봇은 **주판봇**(베이지 상자형 CRT, 초록 화면 얼굴, 주판)입니다.',
          '- 그림 안에 글자·숫자·로고·실제 상표는 넣지 않습니다.',
          '- 아웃트로 장면의 표정은 그 장 대결 판정과 맞춥니다(요청문에 판정을 적어 두었습니다). 틀리면 같은 대화에서 “표정만 편집”으로 고칩니다.',
          '- 표지는 왼쪽 아래 구석을 비워 둡니다(제목 칩 자리).', '',
          '## 받은 뒤 처리 (import_images.py가 하는 일)', '',
          '- 표지: LANCZOS 1600×900 WebP(220 KB 이하) → `assets/cover_NN.webp`, 1200×630 잘라 `og_NN.webp`, 640×360 `thumb_NN.webp`',
          '- 장면: 1200×800 WebP(180 KB 이하) → `assets/sc_NN_mid.webp`, `sc_NN_outro.webp`',
          '- 장면 그림은 파일이 있을 때만 페이지에 들어갑니다. 없으면 지금 페이지 그대로입니다.', '']
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(R))
    return allkeys


def build_zip(path):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(OUT)):
            z.write(os.path.join(OUT, f), f'genspark_request/{f}')
        for name, rel in REFS:
            z.write(os.path.join(PACK, rel), f'genspark_request/refs/{name}')
        z.write(STYLE_REF[1], f'genspark_request/refs/{STYLE_REF[0]}')


if __name__ == '__main__':
    keys = build_docs()
    print(len(keys), 'images')
    if '--zip' in sys.argv:
        build_zip(sys.argv[sys.argv.index('--zip') + 1])
