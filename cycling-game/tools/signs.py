"""Sign boards, shop names, neon figures and posters for the city houses -> assets/city/signs.webp (2048 x 1024, alpha = how strongly it shines by itself)
All names are invented. Top half: 16 upright boards of 128 x 512. Then 3 x 4 shop names of 680 x 85, then 12 pictures of 170 x 170."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/city/')
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'; LAT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; SER = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
W, H = 2048, 1024; im = Image.new('RGB', (W, H), (20, 20, 20)); al = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); a = ImageDraw.Draw(al)
R, G, B, Y, WH, K = (196, 30, 22), (18, 122, 62), (26, 74, 160), (246, 196, 36), (244, 240, 228), (28, 24, 22)
def text(x, y, t, f, col, w=0, glow=255): d.text((x, y), t, font=f, fill=col, anchor='mm', stroke_width=w, stroke_fill=col); a.text((x, y), t, font=f, fill=glow, anchor='mm', stroke_width=w, stroke_fill=glow)
# tea house, sea food, dim sum, medicine, bakery, roast meat, book shop, china ware, noodles, fruit, tailor, hot pot, jade, fresh flowers, clocks, tea
V = [('金蓮茶樓', G, Y), ('海鮮酒家', WH, R), ('手工點心', R, Y), ('草本藥材', WH, K), ('香甜餅店', Y, R), ('明爐燒臘', R, WH), ('山水書局', B, WH), ('青花瓷器', WH, B), ('手拉麵館', (232, 96, 28), WH), ('新鮮水果', G, WH), ('錦繡裁縫', (112, 28, 92), Y), ('四季火鍋', K, (255, 92, 40)), ('玉石首飾', (10, 104, 96), WH), ('百花花店', (222, 74, 120), WH), ('鐘錶修理', Y, K), ('雲霧茶莊', (70, 44, 26), Y)]
for i, (t, bg, fg) in enumerate(V):
    x = i * 128; d.rectangle((x, 0, x + 127, 511), fill=bg); a.rectangle((x, 0, x + 127, 511), fill=70); d.rectangle((x + 7, 7, x + 120, 504), outline=fg, width=4); a.rectangle((x + 7, 7, x + 120, 504), outline=190, width=4); f = ImageFont.truetype(CJK, 96)
    for k, c in enumerate(t): text(x + 64, 72 + k * 122, c, f, fg, 3)
F = [('金蓮茶樓', 'LOTUS TEA HOUSE', G, Y), ('海鮮酒家', 'BLUE CARP SEAFOOD', R, WH), ('手工點心', 'SEVEN STEPS DIM SUM', (226, 88, 30), WH), ('草本藥材', 'MOUNTAIN HERBS', K, Y), ('香甜餅店', 'SUGAR MOON BAKERY', (228, 92, 128), WH), ('明爐燒臘', 'IVORY LANE ROASTS', R, Y), ('山水書局', 'PAPER RIVER BOOKS', B, WH), ('青花瓷器', 'BLUE VASE CHINA', WH, B), ('手拉麵館', 'LONG NOODLE BAR', K, (255, 120, 50)), ('新鮮水果', 'GREEN CRATE FRUIT', G, WH), ('四季火鍋', 'FOUR SEASONS HOT POT', (120, 16, 16), Y), ('玉石首飾', 'STILLWATER JADE', (8, 92, 86), WH)]
for i, (c, t, bg, fg) in enumerate(F):
    x, y = i % 3 * 682, 512 + i // 3 * 85; d.rectangle((x, y, x + 681, y + 84), fill=bg); a.rectangle((x, y, x + 681, y + 84), fill=60); d.rectangle((x + 4, y + 4, x + 677, y + 80), outline=tuple(int(v * .7) for v in fg), width=2); text(x + 148, y + 42, c, ImageFont.truetype(CJK, 60), fg, 1); fs = 34
    while ImageDraw.Draw(im).textlength(t, font=ImageFont.truetype(SER, fs)) > 370: fs -= 1
    text(x + 480, y + 43, t, ImageFont.truetype(SER, fs), fg)
# neon figures on black: the shader adds them, so black is clear
y0 = 852; n = Image.new('RGB', (12 * 170, 170)); q = ImageDraw.Draw(n)
def box(i): return i * 170
def L(i, pts, c, w=7): q.line([(box(i) + x, y) for x, y in pts], fill=c, width=w, joint='curve')
def A(i, b, s, e, c, w=7): q.arc((box(i) + b[0], b[1], box(i) + b[2], b[3]), s, e, fill=c, width=w)
C1, C2, C3, C4, C5 = (40, 255, 150), (255, 60, 50), (60, 170, 255), (255, 190, 50), (255, 80, 190)
A(0, (25, 30, 145, 140), 0, 180, C1, 8); L(0, [(20, 85), (150, 85)], C1, 8); L(0, [(62, 142), (108, 142)], C1, 8); L(0, [(95, 80), (140, 20)], C4, 6); L(0, [(108, 80), (152, 30)], C4, 6); [A(0, (45 + k * 18, 35, 63 + k * 18, 70), 90, 270, C3, 5) for k in range(3)]
q.rounded_rectangle((box(1) + 8, 42, box(1) + 162, 128), 22, outline=C3, width=7); q.text((box(1) + 85, 85), 'OPEN', font=ImageFont.truetype(LAT, 46), fill=C2, anchor='mm')
A(2, (15, 40, 120, 125), 0, 360, C2, 8); L(2, [(112, 82), (155, 45), (148, 82), (155, 122), (112, 82)], C2, 8); q.ellipse((box(2) + 38, 70, box(2) + 50, 82), fill=C4); A(2, (45, 55, 90, 112), 280, 80, C4, 6)
A(3, (35, 55, 125, 145), 0, 360, C4, 8); A(3, (110, 70, 160, 120), 270, 90, C4, 7); L(3, [(40, 85), (14, 62)], C4, 9); L(3, [(60, 52), (100, 52)], C4, 8); [A(3, (55 + k * 20, 8, 72 + k * 20, 42), 90, 270, C3, 5) for k in range(2)]
q.text((box(4) + 85, 85), '茶', font=ImageFont.truetype(CJK, 140), fill=C1, anchor='mm'); q.text((box(5) + 85, 85), '麵', font=ImageFont.truetype(CJK, 140), fill=C2, anchor='mm'); q.text((box(6) + 85, 85), '福', font=ImageFont.truetype(CJK, 140), fill=C5, anchor='mm')
# printed sheets: menu, price list, lucky paper, photo menu, notice
for i, (bg, fg) in {7: (WH, R), 8: ((232, 60, 40), Y), 9: ((250, 236, 190), K), 10: (K, WH), 11: ((30, 110, 90), WH)}.items():
    x = box(i); q.rectangle((x + 8, 4, x + 162, 166), fill=bg)
    if i == 8: q.text((x + 85, 85), '福', font=ImageFont.truetype(CJK, 120), fill=fg, anchor='mm'); continue
    q.text((x + 85, 24), ['菜單', '', '特價', '今日', '歡迎'][i - 7], font=ImageFont.truetype(CJK, 30), fill=fg, anchor='mm')
    for r in range(6):
        yy = 52 + r * 19
        if i == 9: q.ellipse((x + 20 + r % 3 * 48, 50 + r // 3 * 55, x + 58 + r % 3 * 48, 88 + r // 3 * 55), fill=[(190, 80, 40), (90, 140, 50), (220, 170, 70)][r % 3])
        else: q.line((x + 22, yy, x + 90 + (r * 37) % 30, yy), fill=fg, width=5); q.line((x + 132, yy, x + 148, yy), fill=fg, width=5)
g = n.filter(ImageFilter.GaussianBlur(5)); from PIL import ImageChops
neon = ImageChops.lighter(n, g); neon.paste(n.crop((7 * 170, 0, 12 * 170, 170)), (7 * 170, 0)); im.paste(neon, (0, y0)); a.rectangle((0, y0, W, y0 + 170), fill=0)
o = im.convert('RGBA'); o.putalpha(al.point(lambda v: max(v, 1))); o.save(OUT + 'signs.webp', quality=88, method=6, exact=True); print(os.path.getsize(OUT + 'signs.webp'))
