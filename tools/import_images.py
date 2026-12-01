# -*- coding: utf-8 -*-
"""Genspark에서 받은 그림을 저장소에 넣는다.

  python3 import_images.py <받은 그림 폴더> [--no-build]

파일 이름에 키(cover_index, cover_01, sc_03_mid …)가 들어 있으면 된다(png·jpg·webp).
표지 → cover 1600×900 / og 1200×630 / thumb 640×360, 장면 → 1200×800, 모두 WebP.
"""
import os, sys, re, io, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
A = os.path.join(REPO, 'assets')
KEY = re.compile(r'(cover_index|cover_0[1-9]|sc_0[1-9]_(?:mid|outro))')


def fit(im, w, h):
    """가운데를 기준으로 w:h로 자른 뒤 LANCZOS로 줄인다."""
    W, H = im.size
    r = w / h
    if W / H > r:
        nw = round(H * r); im = im.crop(((W - nw) // 2, 0, (W - nw) // 2 + nw, H))
    else:
        nh = round(W / r); top = max(0, int((H - nh) * 0.4)); im = im.crop((0, top, W, top + nh))
    return im.resize((w, h), Image.LANCZOS)


def save(im, path, limit_kb):
    for q in (90, 86, 82, 78, 74, 70, 65, 60):
        b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6)
        if b.tell() <= limit_kb * 1024:
            break
    open(path, 'wb').write(b.getvalue())
    return b.tell() // 1024, q


def main(src, build=True):
    done = []
    for f in sorted(os.listdir(src)):
        m = KEY.search(f)
        if not m or not f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            continue
        key = m.group(1)
        im = Image.open(os.path.join(src, f)).convert('RGB')
        if im.width < 1200:
            print(f'  ! {f}: 가로 {im.width}px — 해상도가 낮습니다. 다시 받는 것을 권합니다.')
        if key.startswith('cover'):
            tag = 'index' if key == 'cover_index' else key[-2:]
            kb, q = save(fit(im, 1600, 900), os.path.join(A, f'cover_{tag}.webp'), 220)
            save(fit(im, 1200, 630), os.path.join(A, f'og_{tag}.webp'), 160)
            if tag != 'index':
                save(fit(im, 640, 360), os.path.join(A, f'thumb_{tag}.webp'), 60)
            else:
                save(fit(im, 960, 540), os.path.join(A, 'cover_index_960.webp'), 120)
        else:
            kb, q = save(fit(im, 1200, 800), os.path.join(A, key + '.webp'), 180)
        done.append(key); print(f'  ✓ {key:16s} ← {f} ({kb} KB, q{q})')
    print(len(done), '장 반영')
    if build and done:
        subprocess.run([sys.executable, 'build.py'], cwd=HERE, check=True)
        subprocess.run([sys.executable, 'build_extra.py'], cwd=HERE, check=True)
    return done


if __name__ == '__main__':
    main(sys.argv[1], '--no-build' not in sys.argv)
