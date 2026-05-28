"""生成马洛城示意图（PNG）— 基于2026年最新世界观"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, random

W, H = 2800, 4000
BG = (30, 28, 26)
LINE = (200, 180, 150)
TEXT = (240, 230, 210)
TITLE_C = (255, 200, 80)
SUBTITLE = (180, 170, 150)

ZONE_COLORS = {
    "星港区":    (60,  80,  100, 200),
    "后街":      (90,  70,  60,  200),
    "市政区":    (70,  90,  75,  200),
    "科尔布鲁克": (85,  65,  70,  200),
    "窄街":      (75,  60,  50,  200),
    "老矿区":    (80,  60,  40,  200),
    "温斯洛":    (55,  85,  95,  200),
    "农业带":    (50,  75,  55,  200),
}

def load_font(size):
    candidates = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/yahei.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size, encoding="unic")
            except:
                continue
    return ImageFont.load_default()

FONT_TITLE = load_font(48)
FONT_ZONE = load_font(34)
FONT_SUB = load_font(22)
FONT_TINY = load_font(16)
FONT_LM = load_font(18)
FONT_SM = load_font(14)

def tw(draw, text, font):
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0]

def zone_box(draw, x, y, w, h, label, sub, color_rgba, landmarks=None, fs=None):
    r, g, b, a = color_rgba
    draw.rectangle([x, y, x + w, y + h], fill=(r, g, b, min(a, 180)), outline=None)
    draw.rectangle([x, y, x + w, y + h], outline=(r+40, g+40, b+40), width=2)
    zf = fs or FONT_ZONE
    t = tw(draw, label, zf)
    draw.text((x + w//2 - t//2, y + 6), label, fill=TEXT, font=zf)
    if sub:
        t = tw(draw, sub, FONT_SUB)
        draw.text((x + w//2 - t//2, y + 48), sub, fill=SUBTITLE, font=FONT_SUB)
    if landmarks:
        lx = x + 14
        ly = y + 80
        for lm in landmarks:
            t = tw(draw, lm, FONT_LM)
            if lx + t > x + w - 14:
                lx = x + 14
                ly += 24
            draw.text((lx, ly), lm, fill=SUBTITLE, font=FONT_LM)
            lx += t + 18

def arrow(draw, x, y, direction="down", color=LINE, len=24):
    d = 8
    if direction == "down":
        draw.line([(x, y), (x, y + len)], fill=color, width=2)
        draw.polygon([(x - d//2, y + len + 2), (x + d//2, y + len + 2), (x, y + len + d)], fill=color)

def main():
    img = Image.new("RGBA", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # ── Title ──
    title = "马 洛 城 示 意 图"
    t = tw(draw, title, FONT_TITLE)
    draw.text((W//2 - t//2, 18), title, fill=TITLE_C, font=FONT_TITLE)
    sub = "Marow City  —  《幻星》世界观总览"
    t = tw(draw, sub, FONT_SUB)
    draw.text((W//2 - t//2, 70), sub, fill=SUBTITLE, font=FONT_SUB)

    # ── Layout ──
    LM = 120
    RM = 120
    CW = W - LM - RM
    LW = int(CW * 0.30)
    MW = int(CW * 0.42)
    RW = CW - LW - MW
    GAP = 18

    XL = LM
    XM = XL + LW + GAP
    XR = XM + MW + GAP

    Y0 = 115

    # ─────── 星港区 (left + middle merged) ───────
    y = Y0
    sh = 220
    sw = LW + MW + GAP
    zone_box(draw, XL, y, sw, sh, "星港区", "北部门户 · ~1万人",
             ZONE_COLORS["星港区"],
             ["起降坪12泊位", "航站楼+塔台", "默瑟船厂(800人)",
              "维修栈", "港前区·报关行一条街",
              "蛇蝎/星尘/西部之门三旅馆"])
    draw.rectangle([XR, y, XR + RW, y + sh], fill=(40, 38, 36), outline=(56, 54, 52), width=1)
    t = tw(draw, "预留用地", FONT_SUB)
    draw.text((XR + RW//2 - t//2, y + sh//2 - 12), "预留用地", fill=SUBTITLE, font=FONT_SUB)
    cx = XL + sw // 2
    arrow(draw, cx, y + sh)

    # ─────── 后街 (left + middle merged) ───────
    y = y + sh + 30
    bh = 260
    zone_box(draw, XL, y, sw, bh, "后街", "拆船工业带 · ~2.5万人",
             ZONE_COLORS["后街"],
             ["南巷·熔炼(老戈登)", "北巷·电子(小午)",
              "中段·引擎(马歇尔)", "东口·零件(铁三角)",
              "码头工人宿舍(4-8人间)", "码头工会(哈伦·维加)"])
    draw.rectangle([XR, y, XR + RW, y + bh], fill=(40, 38, 36), outline=(56, 54, 52), width=1)
    t = tw(draw, "预留用地", FONT_SUB)
    draw.text((XR + RW//2 - t//2, y + bh//2 - 12), "预留用地", fill=SUBTITLE, font=FONT_SUB)
    arrow(draw, cx, y + bh)

    # ─────── Split: 科尔布鲁克(L) | 市政区(M) | 预留(R) ───────
    y = y + bh + 30
    mh = 520
    # 科尔布鲁克 (left)
    zone_box(draw, XL, y, LW, mh, "科尔布鲁克", "旧厂区 · ~2万人",
             ZONE_COLORS["科尔布鲁克"],
             ["东侧:自由市场",
              "中部:四大作坊散落",
              "  老柯(翻砂)  酸姐(化工)",
              "  老顾(木工)  沈(电子)",
              "  铁砧定制/荒漠铁骑",
              "西侧:马洛生物(药品/锈树)",
              "北沿:赦免者聚集区"])

    # 市政区 (middle) — with road topology
    zone_box(draw, XM, y, MW, mh, "市政区", "十字街区 · ~1.2万人",
             ZONE_COLORS["市政区"],
             [], fs=FONT_ZONE)

    # Draw cross street inside 市政区
    cx0, cy0 = XM + MW//2, y + mh//2
    plaza_r = 30
    draw.rounded_rectangle([cx0 - plaza_r, cy0 - plaza_r, cx0 + plaza_r, cy0 + plaza_r],
                           radius=6, fill=(200, 170, 80, 60), outline=(220, 190, 90), width=2)
    t = tw(draw, "广场", FONT_TINY)
    draw.text((cx0 - t//2, cy0 - 8), "广场", fill=(240, 210, 100), font=FONT_TINY)

    # Four streets
    str_w = 10
    str_col = (180, 160, 100, 120)
    # 北街 (up)
    nx = XM + (MW - str_w) // 2
    draw.rectangle([nx, y, nx + str_w, cy0 - plaza_r], fill=str_col)
    draw.text((nx + str_w + 4, y + 6), "北街(联盟区) 300m", fill=SUBTITLE, font=FONT_SM)
    # 东街 (right)
    draw.rectangle([cx0 + plaza_r, cy0 - str_w//2, XM + MW, cy0 + str_w//2], fill=str_col)
    draw.text((cx0 + plaza_r + 4, cy0 - 20), "东街(星港路) 600m", fill=SUBTITLE, font=FONT_SM)
    # 南街 (down)
    draw.rectangle([nx, cy0 + plaza_r, nx + str_w, y + mh], fill=str_col)
    draw.text((nx + str_w + 4, cy0 + plaza_r + 4), "南街(赦免者道) 500m", fill=SUBTITLE, font=FONT_SM)
    # 西街 (left)
    draw.rectangle([XM, cy0 - str_w//2, cx0 - plaza_r, cy0 + str_w//2], fill=str_col)
    draw.text((XM + 4, cy0 + 10), "西街(远征路) 800m", fill=SUBTITLE, font=FONT_SM)

    # 四街地标 (in corners of municipal zone)
    nw = nx + str_w + 4
    # NE corner: 东街 shops
    ex = cx0 + plaza_r + 4
    ey = y + 6
    shops_east = ["Terminal/幻星/星港旅店/远星补给", "铁脊装备/星河/边星诊所",
                   "万事屋杂货/橡木桶酒吧", "荒漠武装武器店/边疆航务", "星币赌场"]
    for i, s in enumerate(shops_east):
        draw.text((ex + 6, ey + i * 20), s, fill=(180, 210, 180), font=FONT_SM)

    # 西街 shops
    wx = XM + 6
    wy = cy0 + 32
    shops_west = ["二手船经纪/克莱恩星图", "枪械改装/沈电子工坊支柜",
                   "断绳酒吧/末班车站赌场", "荒漠铁骑展厅/沙丘租车(马库斯)"]
    for i, s in enumerate(shops_west):
        draw.text((wx, wy + i * 20), s, fill=(180, 180, 160), font=FONT_SM)

    # 南街 shops
    sy = cy0 + plaza_r + 6
    shops_south = ["三四家食堂/老孟零件窗", "荒漠粮仓直销/药房",
                    "服装店/裁缝铺/理发店", "杂货铺/家常菜餐厅",
                    "老邻居酒吧/万能铺维修店"]
    for i, s in enumerate(shops_south):
        draw.text((nx + str_w + 8, sy + i * 20), s, fill=(180, 200, 180), font=FONT_SM)

    # 北街 shops
    ny2 = y + 6
    shops_north = ["联盟区大楼", "信贷所", "邮政站", "旧法庭", "安保驻地"]
    for i, s in enumerate(shops_north):
        draw.text((nx + str_w + 8, ny2 + i * 22), s, fill=(180, 180, 200), font=FONT_SM)

    # 窄街 (过渡带)
    uy = y + mh - 80
    draw.text((nx + str_w + 8, uy), "─ 窄街 ─", fill=(160, 140, 120), font=FONT_SM)
    under_shops = ["欧文小吃", "德米特里杂货", "艾琳药店", "无名酒吧"]
    for i, s in enumerate(under_shops):
        draw.text((nx + str_w + 8, uy + 18 + i * 18), s, fill=(160, 140, 120), font=FONT_SM)

    # 预留用地 (right)
    draw.rectangle([XR, y, XR + RW, y + mh], fill=(40, 38, 36), outline=(56, 54, 52), width=1)
    t = tw(draw, "预留用地", FONT_SUB)
    draw.text((XR + RW//2 - t//2, y + mh//2 - 12), "预留用地", fill=SUBTITLE, font=FONT_SUB)
    t = tw(draw, "（未开发）", FONT_SM)
    draw.text((XR + RW//2 - t//2, y + mh//2 + 20), "（未开发）", fill=(100, 100, 100), font=FONT_SM)

    # Arrow: 市政区 → 温斯洛
    arrow(draw, XM + MW//2, y + mh)

    # ─────── 窄街 (L) | 温斯洛 (M) ───────
    ny = y + mh + 30
    nh = 340
    # 窄街 (left)
    zone_box(draw, XL, ny, LW, nh, "窄街", "灰色地带 · ~5000人",
             ZONE_COLORS["窄街"],
             ["西街末端→路面裂口开始",
              "↓",
              "露天市场(二手工具/廉价食棚)",
              "↓",
              "清道夫赌场+妓院(铁皮屋)",
              "↓",
              "末班车站赌场(现金上桌)",
              "↓",
              "阿莱克斯修车棚(不挂牌)",
              "↓",
              "老矿工区入口(黑金酒吧红灯)"],
             fs=FONT_ZONE)

    # 温斯洛 (middle) — east/west split
    wh = nh
    zone_box(draw, XM, ny, MW, wh, "温斯洛", "俗称富人区 · ~3000人",
             ZONE_COLORS["温斯洛"],
             [], fs=FONT_ZONE)

    # Split line inside 温斯洛
    split_x = XM + MW // 2
    draw.line([(split_x, ny + 2), (split_x, ny + wh - 2)], fill=(120, 150, 160), width=2)

    # West side (left of split)
    xw = XM + 12
    draw.text((xw, ny + 58), "西侧·机构+产业", fill=(180, 170, 160), font=FONT_SM)
    west_items = ["军营废墟/殖民地军械库(哈里斯)",
                   "科洛尼亚边疆科考站(维拉站长)",
                   "巴雷特酒厂(伊蒙·巴雷特)"]
    for i, s in enumerate(west_items):
        draw.text((xw, ny + 80 + i * 22), s, fill=(180, 170, 160), font=FONT_SM)

    # East side (right of split)
    ey2 = ny + 80
    draw.text((split_x + 12, ny + 58), "东侧·商业娱乐带+住宅", fill=(160, 210, 220), font=FONT_SM)
    east_items = ["银河娱乐场(伊沃·森克)", "绿洲餐厅(埃利亚斯)",
                   "天阶会所(洛伦佐)", "深泉浴场(索林·韦德)",
                   "铁砧定制(芬恩)", "殖民者俱乐部(老温)",
                   "远疆协会/星徽厅", "坡顶高档住宅区"]
    for i, s in enumerate(east_items):
        draw.text((split_x + 12, ey2 + i * 22), s, fill=(170, 200, 210), font=FONT_SM)

    # Arrow: 窄街 → 老矿区
    arrow(draw, XL + LW//2, ny + nh)
    # Arrow: 温斯洛 → 农业带
    arrow(draw, XM + MW//2, ny + wh)

    # ─────── 老矿区 (L) | 农业带 (M) ───────
    oy = ny + nh + 30
    oh = 480
    # 老矿区 (left)
    zone_box(draw, XL, oy, LW, oh, "老矿区", "西侧大片 · ~15km² · ~1.5万人",
             ZONE_COLORS["老矿区"],
             [], fs=FONT_ZONE)

    # 老矿区 sub-districts as nested boxes
    sub_margin = 10
    sub_w = LW - 2 * sub_margin
    sub_colors = [
        ("东·老矿工区", (160, 120, 60, 100), "寇姐/黑金酒吧 · 约翰/老孟/本在此长大"),
        ("南·塌陷区(占一半)", (130, 90, 50, 100), "清道夫(凯恩) | 沙蛇(骆明) | 血手帮(疤脸)"),
        ("西南·旧井区", (110, 80, 40, 100), "断镐藏身处 · 废弃井架 · 最小"),
        ("最南·矿渣堆", (100, 70, 35, 100), "灰婆独居 · 黑灰丘陵 · 寸草不生"),
    ]
    sub_h = (oh - 2 * sub_margin) // len(sub_colors) - 4
    for i, (name, col, desc) in enumerate(sub_colors):
        sx = XL + sub_margin
        sy = oy + sub_margin + i * (sub_h + 4)
        draw.rectangle([sx, sy, sx + sub_w, sy + sub_h],
                       fill=col, outline=(col[0]+40, col[1]+40, col[2]+40), width=1)
        t = tw(draw, name, FONT_SM)
        draw.text((sx + 8, sy + 4), name, fill=TEXT, font=FONT_SM)
        t = tw(draw, desc, FONT_TINY)
        draw.text((sx + 8, sy + sub_h - 20), desc, fill=(160, 150, 140), font=FONT_TINY)

    # 农业带 (middle)
    ay = oy
    ah = 220
    zone_box(draw, XM, ay, MW, ah, "农业带", "城外 · ~1.5万人",
             ZONE_COLORS["农业带"],
             ["水培农场/蛋白厂", "锈叶加工棚", "卫星村庄"])

    # ─────── 后街内部拓扑 (small inset at top of right column) ───────
    ins_x = XR
    ins_y = Y0 + sh + bh + 30 + 10
    ins_w = RW
    ins_h = 300
    draw.rectangle([ins_x, ins_y, ins_x + ins_w, ins_y + ins_h],
                   fill=(45, 42, 38), outline=(70, 65, 60), width=1)
    t = tw(draw, "后街内部拓扑", FONT_SUB)
    draw.text((ins_x + ins_w//2 - t//2, ins_y + 6), "后街内部拓扑", fill=(220, 200, 160), font=FONT_SUB)
    bs_items = [
        "北巷(电子拆解)·小午电子+作坊",
        "主巷(4-6m宽,略弯)·杂货裁缝理发",
        "中段(引擎大修棚)·马歇尔引擎",
        "南巷(熔炼区)·老戈登翻砂厂(两电炉)",
        "南支巷·码头工人宿舍(4-8人间)",
        "侧巷·码头工会(哈伦·维加)",
        "东口·铁三角零件行→十字街区南街",
    ]
    for i, s in enumerate(bs_items):
        draw.text((ins_x + 12, ins_y + 40 + i * 26), s, fill=(180, 170, 150), font=FONT_SM)

    # ─────── 窄街→老矿区 过渡 (inset below) ───────
    ins_y2 = ins_y + ins_h + 12
    ins_h2 = 130
    draw.rectangle([ins_x, ins_y2, ins_x + ins_w, ins_y2 + ins_h2],
                   fill=(45, 42, 38), outline=(70, 65, 60), width=1)
    t = tw(draw, "西街→窄街→老矿区 过渡", FONT_SUB)
    draw.text((ins_x + ins_w//2 - t//2, ins_y2 + 6), "西街→窄街→老矿区 过渡", fill=(220, 200, 160), font=FONT_SUB)
    trans = ["路面:混凝土→压实砂土→碎石→无灯",
             "露天市场(二手/廉价)→清道夫赌场",
             "→末班车站→阿莱克斯车棚→老矿工区"]
    for i, s in enumerate(trans):
        draw.text((ins_x + 12, ins_y2 + 40 + i * 24), s, fill=(180, 170, 150), font=FONT_SM)

    # ─────── 信息节点 panel (right column, below transition) ───────
    iy = ins_y2 + ins_h2 + 12
    ih = 340
    draw.rectangle([ins_x, iy, ins_x + ins_w, iy + ih],
                   fill=(40, 35, 45), outline=(80, 70, 90), width=1)
    t = tw(draw, "信息集散节点", FONT_SUB)
    draw.text((ins_x + ins_w//2 - t//2, iy + 6), "信息集散节点", fill=(200, 180, 240), font=FONT_SUB)

    info_nodes = [
        ("幻星酒吧(杰克)", "赏金终端·情报前哨·筛选给扎克"),
        ("寇姐(黑金酒吧)", "地下生意中枢·黑活派发现金"),
        ("玛莎柜台(卡斯运输)", "排期包裹打听·第二选择"),
        ("邓肯(塔台调度长)", "查记录150₡·删记录500₡"),
        ("德米特里(窄街杂货)", "窄街物流中枢·信息最灵通"),
        ("哈洛(海关关长)", "亲自定价保护费·灰色通道总闸"),
    ]
    for i, (name, desc) in enumerate(info_nodes):
        ypos = iy + 40 + i * 42
        draw.text((ins_x + 12, ypos), name, fill=(210, 200, 230), font=FONT_LM)
        draw.text((ins_x + 12, ypos + 20), desc, fill=(160, 150, 170), font=FONT_SM)

    # ─────── 经济流向 panel (right column, below info) ───────
    ey3 = iy + ih + 12
    eh = 380
    draw.rectangle([ins_x, ey3, ins_x + ins_w, ey3 + eh],
                   fill=(40, 40, 35), outline=(80, 80, 60), width=1)
    t = tw(draw, "全城经济流向", FONT_SUB)
    draw.text((ins_x + ins_w//2 - t//2, ey3 + 6), "全城经济流向", fill=(220, 220, 160), font=FONT_SUB)

    flow_lines = [
        ("核心星系", "→ 星港(进口/出口)"),
        ("星港", "→ 海关(保护费)"),
        ("星港", "→ 码头工会(哈伦·维加)"),
        ("凯隆矿业", "→ 锚链镇 → 星港出口"),
        ("后街工业", "→ 拆船/熔炼/零件 → 十字街区"),
        ("十字街区", "←→ 服务/消费"),
        ("科尔布鲁克", "→ 工坊制造 + 马洛生物(药品/锈树)"),
        ("沙蛇(南半球)", "→ 锈树原料 → 马洛生物"),
        ("温斯洛", "← 娱乐/酒厂消费"),
        ("农业带", "→ 食品/蛋白/锈叶加工 → 全城"),
    ]
    for i, (node, flow) in enumerate(flow_lines):
        ypos = ey3 + 36 + i * 28
        draw.text((ins_x + 12, ypos), node, fill=(210, 200, 160), font=FONT_LM)
        draw.text((ins_x + 12 + tw(draw, node, FONT_LM) + 10, ypos), flow, fill=(160, 160, 130), font=FONT_SM)

    # ─────── Decor: desert dots ───────
    for _ in range(300):
        dx = random.randint(0, W)
        dy = random.randint(0, H)
        c = 30 + random.randint(0, 12)
        draw.point((dx, dy), fill=(c, c-2, c-4))

    # ─────── Legend ───────
    ly = H - 130
    draw.text((LM, ly), "图例:", fill=TITLE_C, font=FONT_SUB)
    for i, (name, (r, g, b, a)) in enumerate(ZONE_COLORS.items()):
        lx = LM + 80 + i * 190
        draw.rectangle([lx, ly, lx + 28, ly + 18], fill=(r, g, b, a), outline=(r+40, g+40, b+40))
        draw.text((lx + 34, ly - 2), name, fill=TEXT, font=FONT_TINY)

    # ─────── North arrow ───────
    nax, nay = W - 160, 90
    draw.line([(nax, nay + 20), (nax, nay + 50)], fill=(240, 190, 40), width=3)
    draw.polygon([(nax - 7, nay + 44), (nax + 7, nay + 44), (nax, nay + 54)], fill=(240, 190, 40))
    t = tw(draw, "N", FONT_SUB)
    draw.text((nax - t//2, nay + 54), "N", fill=(240, 190, 40), font=FONT_SUB)
    draw.text((nax - 60, nay + 78), "北(荒漠/起降坪方向)", fill=SUBTITLE, font=FONT_SM)

    # ─────── Footer ───────
    footer = "《幻星》世界观 · 星球与城市 + 经济系统 + 马洛示意图 整合生成"
    t = tw(draw, footer, FONT_TINY)
    draw.text((W//2 - t//2, H - 40), footer, fill=(100, 100, 100), font=FONT_TINY)

    # ─────── Save ───────
    out_path = os.path.join(os.path.dirname(__file__), "马洛示意图.png")
    img.save(out_path, "PNG")
    print(f"地图已生成: {out_path}")

if __name__ == "__main__":
    main()
