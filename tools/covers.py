"""장 표지(1600x900) 합성: 픽셀 연구실 배경 + 장별 칠판 소품 + 캐릭터 팩(motions) 전신 그림.
임시 표지다. 최종 표지는 docs/chNN/COVER_*.md 지시문으로 Genspark에서 받아 교체한다."""
import sys, os, random
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.environ.get('CHAR_PACK', os.path.join(HERE, '..', '..', 'fruitfly-lab-expressions', 'images', 'motions'))  # 캐릭터 팩 motions 폴더
OUT = os.path.join(HERE, '..', 'assets')
W, H = 1600, 900
G = 8  # 픽셀 격자

FONT = {  # 3x5 숫자 글꼴
 '0':['111','101','101','101','111'],'1':['010','110','010','010','111'],'2':['111','001','111','100','111'],'3':['111','001','111','001','111'],
 '4':['101','101','111','001','001'],'5':['111','100','111','001','111'],'6':['111','100','111','101','111'],'7':['111','001','010','010','010'],
 '8':['111','101','111','101','111'],'9':['111','101','111','001','111'],',':['000','000','000','010','100'],'[':['11','10','10','10','11'],']':['11','01','01','01','11'],
 '%':['101','001','010','100','101'],'>':['100','010','001','010','100'],'+':['000','010','111','010','000']}

def px(d, x, y, w, h, c):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)

def text(d, s, x, y, s_=6, c=(240, 232, 210)):
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            x += 3 * s_; continue
        for j, row in enumerate(g):
            for i, b in enumerate(row):
                if b == '1': px(d, x + i * s_, y + j * s_, s_, s_, c)
        x += (len(g[0]) + 1) * s_

def base():
    im = Image.new('RGB', (W, H), (27, 24, 48))
    d = ImageDraw.Draw(im)
    for y in range(0, H, G):  # 세로 그라데이션 띠
        t = y / H
        c = (int(27 + 14 * t), int(24 + 8 * t), int(48 + 10 * t))
        px(d, 0, y, W, G, c)
    for x in range(1180, W, G):  # 오른쪽 위 보랏빛
        for y in range(0, 360, G):
            if random.random() < 0.10: px(d, x, y, G, G, (52, 36, 78))
    # 창문
    px(d, 64, 120, 304, 232, (52, 46, 96)); px(d, 72, 128, 288, 216, (30, 27, 56))
    px(d, 212, 128, 8, 216, (52, 46, 96)); px(d, 72, 232, 288, 8, (52, 46, 96)); px(d, 320, 144, 16, 16, (241, 200, 74))
    # 선반과 시약 막대
    cols = [(87, 196, 120), (176, 92, 190), (96, 140, 220)]
    for row, yy in enumerate((110, 250)):
        px(d, 1240, yy + 72, 320, 8, (46, 42, 80))
        for k in range(7):
            h = random.choice((48, 56, 64, 72))
            px(d, 1256 + k * 44, yy + 72 - h, 16, h, cols[k % 3])
    # 바닥
    px(d, 0, 770, W, 130, (24, 21, 42));
    for x in range(0, W, 48): px(d, x, 770, 24, 4, (44, 40, 76))
    return im, d

def board(d, x0=440, y0=60, w=720, h=380):
    px(d, x0, y0, w, h, (110, 78, 46)); px(d, x0 + 16, y0 + 16, w - 32, h - 32, (24, 40, 36))
    return x0 + 16, y0 + 16, w - 32, h - 32

def prop(n, d):
    bx, by, bw, bh = board(d)
    C = [(96, 140, 236), (226, 104, 170), (95, 205, 140), (241, 182, 70), (180, 120, 240), (240, 96, 80)]
    if n == 1:  # 토큰 블록 → 숫자
        widths = [88, 48, 72, 48, 96, 48]; x = bx + 40
        for i, wd in enumerate(widths):
            px(d, x, by + 50, wd, 72, C[i]); px(d, x + 8, by + 58, wd - 16, 8, (255, 255, 255)); x += wd + 16
        for k in range(3): px(d, bx + 320 + k * 8, by + 150 + k * 8, 24 - k * 8 + 8, 8, (240, 232, 210))
        text(d, '[452,12,899,34,1023,5]', bx + 50, by + 220, 7)
        text(d, '>1023', bx + 470, by + 290, 7, (95, 205, 140))
    elif n == 2:  # 무대: 막 + 네 장의 카드
        px(d, bx, by, 96, bh, (160, 40, 52)); px(d, bx + bw - 96, by, 96, bh, (160, 40, 52))
        for k in range(0, bh, 32): px(d, bx + 40, by + k, 8, 16, (120, 28, 40)); px(d, bx + bw - 56, by + k, 8, 16, (120, 28, 40))
        px(d, bx, by, bw, 32, (190, 52, 64))
        for i in range(4):
            x = bx + 140 + i * 110; px(d, x, by + 110, 88, 120, (250, 240, 220)); px(d, x + 8, by + 118, 72, 104, C[i]); px(d, x + 20, by + 140, 48, 8, (255, 255, 255)); px(d, x + 20, by + 160, 32, 8, (255, 255, 255))
        px(d, bx + 120, by + bh - 40, bw - 240, 24, (90, 60, 36))
    elif n == 3:  # 도구 카드: 점 0·1·3·5개 + 사슬
        for i, dots in enumerate((0, 1, 3, 5)):
            x = bx + 40 + i * 150; px(d, x, by + 40, 120, 150, (250, 240, 220)); px(d, x + 8, by + 48, 104, 16, C[i])
            for k in range(dots): px(d, x + 16 + (k % 3) * 32, by + 88 + (k // 3) * 32, 16, 16, C[i])
        for k in range(5):
            x = bx + 70 + k * 110; px(d, x, by + 250, 72, 48, C[k % 6]); px(d, x + 8, by + 258, 56, 32, (24, 40, 36))
            if k < 4: px(d, x + 72, by + 270, 38, 8, (240, 232, 210))
    elif n == 4:  # 강의실: 점검표 + 책 더미 + 학사모
        for i in range(5):
            y = by + 40 + i * 56; px(d, bx + 50, y, 32, 32, (240, 232, 210)); px(d, bx + 56, y + 6, 20, 20, (24, 40, 36))
            if i < 4: px(d, bx + 60, y + 12, 8, 8, (95, 205, 140)); px(d, bx + 68, y + 4, 8, 8, (95, 205, 140))
            px(d, bx + 100, y + 10, 200 + (i * 37) % 120, 12, (200, 210, 200))
        for i, c in enumerate(C[:4]): px(d, bx + 440 - i * 6, by + 260 - i * 40, 200, 32, c)
        px(d, bx + 470, by + 50, 140, 24, (30, 30, 34)); px(d, bx + 510, by + 74, 60, 40, (30, 30, 34)); px(d, bx + 600, by + 66, 8, 60, (241, 200, 74))
    elif n == 5 or n == 6 or n == 7:
        pass
    elif n == 8:  # 산점도 + 경계선 + 물고기
        px(d, bx + 60, by + 30, 8, 280, (200, 210, 200)); px(d, bx + 60, by + 302, 560, 8, (200, 210, 200))
        rnd = random.Random(8)
        for k in range(18):
            px(d, bx + 110 + rnd.randint(0, 200), by + 170 + rnd.randint(0, 110), 16, 16, C[0])
            px(d, bx + 360 + rnd.randint(0, 220), by + 50 + rnd.randint(0, 120), 16, 16, C[1])
        for k in range(0, 34):
            px(d, bx + 90 + k * 16, by + 290 - k * 8, 8, 8, (241, 182, 70))
        fx, fy = bx + 520, by + 250
        px(d, fx, fy, 64, 32, (120, 180, 230)); px(d, fx + 64, fy - 8, 24, 48, (120, 180, 230)); px(d, fx + 12, fy + 8, 8, 8, (20, 20, 20))
    elif n == 9:  # 드론과 관문
        for i in range(4):
            x = bx + 70 + i * 150; y = by + 200 - (i % 2) * 70
            px(d, x, y, 96, 12, C[i]); px(d, x, y + 108, 96, 12, C[i]); px(d, x, y, 12, 120, C[i]); px(d, x + 84, y, 12, 120, C[i])
        for k in range(0, 60):
            x = bx + 40 + k * 10; y = by + 260 - int(60 * abs(((k % 30) - 15) / 15))
            if k % 2 == 0: px(d, x, y, 6, 6, (240, 232, 210))
        dx, dy = bx + 560, by + 60
        px(d, dx, dy + 16, 96, 24, (200, 205, 220)); px(d, dx - 16, dy, 40, 8, (240, 232, 210)); px(d, dx + 72, dy, 40, 8, (240, 232, 210))
        px(d, dx + 8, dy + 8, 8, 8, (120, 120, 130)); px(d, dx + 80, dy + 8, 8, 8, (120, 120, 130)); px(d, dx + 40, dy + 24, 16, 8, (95, 205, 140))

def char(im, path, x, base_y, h, flip=False):
    c = Image.open(path).convert('RGBA'); bb = c.getbbox(); c = c.crop(bb)
    r = h / c.height; c = c.resize((int(c.width * r), h), Image.LANCZOS)
    if flip: c = c.transpose(Image.FLIP_LEFT_RIGHT)
    sh = Image.new('RGBA', (int(c.width * 0.9), 22), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, 21], fill=(10, 8, 20, 150))
    im.paste(sh, (x + int(c.width * 0.05), base_y - 12), sh)
    im.paste(c, (x, base_y - h), c)
    return c.width

POSES = {1: ('F2', 'D4', 'A1', 'R1'), 2: ('F3', 'D8', 'A4', 'R3'), 3: ('F2', 'D1', 'A7', 'R4'), 4: ('F5', 'D4', 'A4', 'R5'), 8: ('F2', 'D8', 'A1', 'R3'), 9: ('F3', 'D1', 'A7', 'R5')}

def make(n):
    random.seed(n)
    im, d = base(); prop(n, d)
    f, dc, a, r = POSES[n]
    im = im.convert('RGBA')
    char(im, f'{CH}/fruitfly/{f}_f01.webp', 180, 790, 270)
    char(im, f'{CH}/doctor/{dc}_f01.webp', 480, 790, 340)
    char(im, f'{CH}/haru/{a}_f01.webp', 810, 790, 350, flip=True)
    char(im, f'{CH}/jupanbot/{r}_f01.webp', 1150, 790, 290)
    im = im.convert('RGB')
    im.save(f'{OUT}/cover_{n:02d}.webp', 'WEBP', quality=86, method=6)
    og = im.crop((0, 60, 1600, 900)).resize((1200, 630), Image.LANCZOS); og.save(f'{OUT}/og_{n:02d}.webp', 'WEBP', quality=82)
    th = im.resize((640, 360), Image.LANCZOS); th.save(f'{OUT}/thumb_{n:02d}.webp', 'WEBP', quality=82)
    print(n, os.path.getsize(f'{OUT}/cover_{n:02d}.webp'))

if __name__ == '__main__':
    for a in sys.argv[1:]: make(int(a))
