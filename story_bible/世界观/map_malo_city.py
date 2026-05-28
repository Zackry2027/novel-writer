import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
import matplotlib.font_manager as fm

# Force SimHei as primary font
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# Also register explicitly as fallback
fm.fontManager.addfont("C:/Windows/Fonts/simhei.ttf")

fig, ax = plt.subplots(1, 1, figsize=(26, 18))
ax.set_facecolor("#1a1a2e")

FZ = dict(z=5, lw=1.5)
FZB = dict(z=5, fc="white", fs=12, fw="bold")

def zone(xy, w, h, color, label, alpha=0.85, edgecolor="#0f3460", ls="-", lw=1.2, fs=14):
    rect = mpatches.FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.08",
        facecolor=color, edgecolor=edgecolor, linewidth=lw, linestyle=ls,
        alpha=alpha, zorder=2)
    ax.add_patch(rect)
    cx, cy = xy[0] + w/2, xy[1] + h/2
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs,
            fontweight="bold", color="white", zorder=3)

def box(xy, w, h, color, label, fs=9):
    rect = mpatches.FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.05",
        facecolor=color, edgecolor="white", linewidth=0.6, alpha=0.9, zorder=4)
    ax.add_patch(rect)
    cx, cy = xy[0] + w/2, xy[1] + h/2
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs,
            fontweight="bold", color="white", zorder=5)

def lbl(x, y, text, fs=9, color="#cccccc", ha="center", va="center"):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va,
            style="italic", zorder=6)

# city outline
outline = mpatches.Polygon(
    [[0.5, 0.5], [4, 0.3], [8, 0.3], [13, 0.5], [17, 0.3], [19.5, 1.5],
     [20.5, 4], [20.5, 6], [20, 8.5], [18.5, 10.5], [15, 11.5], [11.5, 11.5],
     [7.5, 11], [4, 10.5], [1.5, 9.5], [0, 7.5], [0, 4.5], [0.2, 2]],
    closed=True, facecolor="#16213e", edgecolor="#0f3460", linewidth=1.5, zorder=1
)
ax.add_patch(outline)

# ═══════════════ 东：星港区 ═══════════════
zone([16, 4], 4.5, 4.5, "#1a5276", "星港区\nStarport District", fs=15)
box([16.2, 4.2], 1.5, 0.7, "#2980b9", "主航站楼\n(港务长克劳斯)", fs=8)
box([19.5, 7.0], 0.8, 0.6, "#2980b9", "塔台\n(调度长邓肯)", fs=8)
box([16.2, 7.5], 1.8, 0.6, "#2980b9", "海关大楼", fs=8)
box([18.5, 7.5], 1.8, 0.6, "#2980b9", "港务大楼", fs=8)

# 起降坪 area
apron = mpatches.FancyBboxPatch((16.2, 5.0), 4.0, 1.8,
    boxstyle="round,pad=0.05",
    facecolor="#1a5276", edgecolor="#5dade2", linewidth=0.8,
    alpha=0.4, zorder=3)
ax.add_patch(apron)
lbl(18.2, 5.9, "起降坪 12泊位\n重型×4 中型×4 小型×4", fs=9, color="#85c1e9")

# 燃料站
box([16.2, 4.2], 1.5, 0.6, "#922b21", "燃料加注站", fs=8)
lbl(16.2, 3.5, "零售价比核心星系贵40-60%", fs=8, color="#f1948a")

# 仓库区
wh = mpatches.FancyBboxPatch((20.0, 4.5), 0.4, 3.2,
    boxstyle="round,pad=0.05",
    facecolor="#1b4f72", edgecolor="#5dade2", linewidth=0.6, alpha=0.7, zorder=3)
ax.add_patch(wh)
ax.text(20.2, 6.1, "A/B/C\n仓库", fontsize=8, color="#85c1e9", ha="center", va="center", zorder=4)

# 默瑟船厂
zone([17, 8.5], 3.0, 2.0, "#2471a3", "默瑟船厂\nMercier Shipyard", fs=12)
box([17.2, 8.7], 0.9, 0.5, "#3498db", "干船坞", fs=8)
box([18.5, 8.7], 0.9, 0.5, "#3498db", "龙门吊区", fs=8)

# 星港维修栈
box([16.2, 8.5], 1.0, 0.6, "#3498db", "维修栈", fs=8)

# ═══════════════ 东南：聚变电站 ═══════════════
zone([18, 0.5], 2.5, 2.0, "#b03a2e", "聚变电站\nFusion Plant", fs=11)
ax.text(19.25, 1.5, "[电]", fontsize=14, ha="center", va="center", color="#f1948a", zorder=5)
lbl(18, 0.3, "给全城供电 | 两个老技术员在管", fs=8, color="#f1948a")

# ═══════════════ 主街（三段）═══════════════
# 主街整体背景
main_bg = mpatches.FancyBboxPatch((8.5, 6.0), 7.5, 1.5,
    boxstyle="round,pad=0.08",
    facecolor="#7d3c98", edgecolor="#0f3460", linewidth=1.5,
    alpha=0.7, zorder=2)
ax.add_patch(main_bg)
ax.text(12.25, 6.75, "主 街 Main Street", fontsize=16, fontweight="bold",
        color="#d7bde2", ha="center", va="center", zorder=5,
        bbox=dict(facecolor="#7d3c98", alpha=0.9, edgecolor="none", pad=3))

# 东段补给商
seg_e = mpatches.FancyBboxPatch((13.5, 6.0), 2.5, 1.5,
    boxstyle="round,pad=0.08",
    facecolor="#8e44ad", edgecolor="none", linewidth=1,
    alpha=0.4, zorder=3)
ax.add_patch(seg_e)
lbl(14.75, 6.4, "东段·补给商一条街\n卡斯运输(玛莎柜台)", fs=8, color="#d7bde2")

# 中段消费
seg_m = mpatches.FancyBboxPatch((10.5, 6.0), 3.0, 1.5,
    boxstyle="round,pad=0.08",
    facecolor="#8e44ad", edgecolor="none", linewidth=1,
    alpha=0.4, zorder=3)
ax.add_patch(seg_m)
lbl(12.0, 6.4, "中段·消费核心\n幻星酒吧(安娜) 赌档群(强尼)", fs=8, color="#d7bde2")

# 西段过渡
seg_w = mpatches.FancyBboxPatch((8.5, 6.0), 2.0, 1.5,
    boxstyle="round,pad=0.08",
    facecolor="#8e44ad", edgecolor="none", linewidth=1,
    alpha=0.4, zorder=3)
ax.add_patch(seg_w)
lbl(9.5, 6.4, "西段·过渡", fs=9, color="#d7bde2")

# 窄桥
ax.plot([8.0, 8.5], [6.75, 6.75], color="#f39c12", linewidth=3, zorder=6)
ax.text(8.25, 7.1, "窄桥", fontsize=9, fontweight="bold", color="#f39c12", ha="center", zorder=7)

# ═══════════════ 后街（北/南）═══════════════
# 后街北
zone([9.5, 7.5], 5.0, 2.0, "#5b2c6f", "后街（北）\nBack Streets North\n~12,000人", fs=10, alpha=0.6)

# 后街南
zone([9.5, 4.8], 5.0, 1.2, "#5b2c6f", "后街（南）\nBack Streets South\n~10,000人", fs=10, alpha=0.6)
# ═══════════════ 窄街 ═══════════════

zone([7.0, 5.5], 1.5, 1.8, "#a04000", "窄街\nNarrow St\n过渡带", fs=10, alpha=0.7)
lbl(7.0, 5.2, "欧文小吃", fs=8, color="#f0b27a")
lbl(7.0, 5.0, "德米特里杂货", fs=8, color="#f0b27a")
lbl(7.8, 6.0, "艾琳药店", fs=8, color="#f0b27a")

# ═══════════════ 南：企业园区 ═══════════════
ep_bg = mpatches.FancyBboxPatch((4.5, 1.0), 11.5, 4.0,
    boxstyle="round,pad=0.08",
    facecolor="#1e8449", edgecolor="#0f3460", linewidth=1.2,
    alpha=0.2, zorder=2, hatch="...")
ax.add_patch(ep_bg)
ax.text(10.25, 2.8, "企业园区 Enterprise Park（大面积荒废）\n~22,000人",
        ha="center", va="center", fontsize=12, fontweight="bold",
        color="#82e0aa", style="italic", zorder=3)

# 聚集区（紧邻星港）
agg = mpatches.FancyBboxPatch((14.5, 1.5), 3.0, 2.5,
    boxstyle="round,pad=0.08",
    facecolor="#1e8449", edgecolor="#27ae60", linewidth=1.0,
    alpha=0.55, zorder=3)
ax.add_patch(agg)
ax.text(16.0, 2.75, "聚集区\n（紧邻星港）\n赦免者聚居", ha="center", va="center",
        fontsize=10, fontweight="bold", color="white", zorder=4)

# 工坊群（企业园区东侧靠近星港）
ws = mpatches.FancyBboxPatch((12.5, 3.5), 2.0, 1.2,
    boxstyle="round,pad=0.05",
    facecolor="#27ae60", edgecolor="white", linewidth=0.8,
    alpha=0.6, zorder=4)
ax.add_patch(ws)
ax.text(13.5, 4.3, "工坊群(近星港)", ha="center", va="center",
        fontsize=9, fontweight="bold", color="white", zorder=5)

box([12.6, 3.6], 0.7, 0.4, "#2ecc71", "电子工坊\n(沈)", fs=7)
box([13.5, 3.6], 0.7, 0.4, "#2ecc71", "铁砧工坊", fs=7)
box([12.6, 4.2], 0.55, 0.35, "#2ecc71", "荒漠\n铁骑厂", fs=7)
box([13.5, 4.2], 0.55, 0.35, "#2ecc71", "修车棚\n(阿莱克斯)", fs=7)

# 露天零件市场
box([13.5, 3.0], 1.0, 0.5, "#2ecc71", "露天\n零件市场", fs=8)

# ═══════════════ 西南：老矿区 ═══════════════
# 老矿区整体背景
om_bg = mpatches.FancyBboxPatch((0, 0.3), 7.0, 5.5,
    boxstyle="round,pad=0.08",
    facecolor="#6e2c00", edgecolor="#935116", linewidth=1.5,
    linestyle="--", alpha=0.35, zorder=2)
ax.add_patch(om_bg)
ax.text(3.5, 6.0, "老矿区 Old Mining District\n~45,000人",
        ha="center", va="center", fontsize=13, fontweight="bold",
        color="#e59866", zorder=3)

# 老矿工区
zone([4.0, 3.0], 3.0, 2.5, "#a04000", "老矿工区\nOld Miners' Quarter\n寇姐掌控", fs=10, alpha=0.6)
box([4.2, 3.2], 1.0, 0.5, "#d35400", "黑金酒吧\n(寇姐)", fs=8)
lbl(4.2, 2.7, "老孟住处", fs=8, color="#f0b27a")

# 塌陷区
zone([2.0, 3.0], 2.0, 2.5, "#a04000", "塌陷区\nThe Sink", fs=10, alpha=0.5, ls=":")
lbl(3.0, 3.8, "最鱼龙混杂", fs=8, color="#f0b27a")

# 旧井区
zone([0.5, 3.0], 1.5, 2.5, "#a04000", "旧井区\nOld Shafts", fs=10, alpha=0.5, ls=":")
lbl(1.25, 3.8, "废弃矿井入口\n约翰·地鼠采矿组", fs=8, color="#f0b27a")

# 矿渣堆
zone([0, 0.3], 2.5, 2.5, "#a04000", "矿渣堆\nThe Slag Heap", fs=10, alpha=0.5, ls=":")
lbl(1.25, 1.2, "荒漠边缘\n最底层的人", fs=8, color="#f0b27a")

# 断镐（废弃矿坑藏身处）
ux, uy = 1.3, 0.6
under = mpatches.FancyBboxPatch((ux, uy), 0.8, 0.4, boxstyle="round,pad=0.06",
    facecolor="#2c2c2c", edgecolor="#777777", linewidth=1.0,
    linestyle=":", alpha=0.9, zorder=3)
ax.add_patch(under)
ax.text(ux+0.4, uy+0.2, "断镐\n(废弃矿坑)", ha="center", va="center",
        fontsize=8, color="#aaaaaa", zorder=4)

# 断镐到老矿区的虚线箭头
ax.annotate("", xy=(2.0, 2.5), xytext=(1.5, 1.0),
            arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8, linestyle="dotted"), zorder=2)

# ═══════════════ 北：联盟区（原军营位置）═══════════════
zone([7.5, 8.5], 3.5, 2.5, "#2c3e50", "联 盟 区\nAlliance Zone", fs=12)
box([7.7, 8.7], 0.9, 0.6, "#5d6d7e", "海关总部", fs=8)
box([9.1, 8.7], 0.9, 0.6, "#5d6d7e", "治安官\n办公室", fs=8)

# 科考站放到联盟区里面，西侧
obs = mpatches.FancyBboxPatch((7.7, 9.5), 1.2, 0.6,
    boxstyle="round,pad=0.08",
    facecolor="#1a5276", edgecolor="#2980b9", linewidth=0.8, alpha=0.8, zorder=3)
ax.add_patch(obs)
ax.text(8.3, 9.8, "科考观测站\n(维拉/莉娜/赛斯)", ha="center", va="center",
        fontsize=7, fontweight="bold", color="#85c1e9", zorder=4)

box([9.3, 9.5], 0.9, 0.6, "#5d6d7e", "区代表\n办公室", fs=8)

# 联盟银行放到联盟区最南边
box([7.7, 10.4], 2.4, 0.5, "#5d6d7e", "联盟银行", fs=8)

# 公务员住宅区
zone([7.5, 7.5], 2.0, 1.0, "#34495e", "公务员住宅区\n~80户", fs=9, alpha=0.6)

# ═══════════════ 东北：军营 + 军械库（原联盟区位置）═══════════════
zone([11, 8.5], 4.5, 2.5, "#935116", "殖民防卫军营\n+ 殖民地军械库\nBarracks & Armory", fs=10)
box([11.2, 8.7], 1.2, 0.6, "#b9770e", "兵营", fs=8)
box([12.8, 8.7], 1.2, 0.6, "#b9770e", "军械库\n(哈里斯)", fs=8)
box([14.2, 8.7], 1.2, 0.6, "#b9770e", "封存仓库", fs=8)
lbl(14.8, 9.3, "后门有货流出去", fs=8, color="#f0b27a")

# ═══════════════ 西北：巴雷特酒厂 ═══════════════
zone([0.5, 8.5], 4.5, 2.5, "#7d6608", "巴雷特酒厂农场\nBarrett Farmland", fs=10,
     alpha=0.5, edgecolor="#9a7d0a", ls=":", lw=1.5)
box([0.8, 8.7], 1.2, 0.6, "#b7950b", "发酵车间", fs=8)
box([2.5, 8.7], 1.2, 0.6, "#b7950b", "储酒库", fs=8)
box([1.5, 10.0], 2.0, 0.6, "#b7950b", "荒地麦芽\n农田", fs=8)

# ═══════════════ 城外：农业带 ═══════════════
agri = mpatches.FancyBboxPatch((-0.2, -0.5), 19.5, 0.8,
    boxstyle="round,pad=0.08",
    facecolor="#196f3d", edgecolor="#27ae60", linewidth=0.8,
    alpha=0.15, zorder=1)
ax.add_patch(agri)
lbl(9.5, -0.1, "城外农业带 ── 水培农场 · 蛋白反应器 · 食品加工 · 卫星村 (~10,000人)", fs=8, color="#82e0aa")

# ═══════════════ 道路 ═══════════════
rd = dict(color="#5d6d7e", linewidth=0.8, alpha=0.4)
ax.plot([8.5, 16], [6.75, 6.75], **rd)           # 主街轴线
ax.plot([16, 16], [6.75, 8.5], **rd)            # 主街→星港
ax.plot([16, 16], [4, 6.0], **rd)               # 星港向南
ax.plot([11.5, 13.5], [7.5, 8.5], **rd)        # 联盟区下
ax.plot([14.5, 14.5], [6.0, 7.5], **rd)        # 主街→观测站
ax.plot([9.5, 9.5], [6.0, 7.5], **rd)          # 主街→后街北/联盟区
ax.plot([9.5, 9.5], [4.8, 6.0], **rd)          # 主街→后街南
ax.plot([11, 11], [4.8, 6.0], **rd)            # 后街南→主街
ax.plot([7, 8.5], [6.0, 6.0], **rd)            # 窄街→主街西段
ax.plot([8.0, 8.0], [5.5, 6.0], **rd)          # 窄街→西街
ax.plot([13.5, 13.5], [6.0, 8.5], **rd)        # 主街→军营
ax.plot([8.5, 8.5], [7.5, 8.5], **rd)          # 公务员住宅区→联盟区

# ═══════════════ 指南针 ═══════════════
ax.annotate("", xy=(19.5, 13.5), xytext=(19.5, 11.5),
            arrowprops=dict(arrowstyle="->", color="#f39c12", lw=3), zorder=10)
ax.text(19.5, 13.8, "N", fontsize=18, fontweight="bold", color="#f39c12",
        ha="center", va="bottom", zorder=10)

# ═══════════════ 图例 ═══════════════
legend_elements = [
    mpatches.Patch(facecolor="#1a5276", edgecolor="#0f3460", label="星港/工业"),
    mpatches.Patch(facecolor="#7d3c98", edgecolor="#0f3460", label="商业/消费"),
    mpatches.Patch(facecolor="#5b2c6f", edgecolor="#0f3460", label="居民区"),
    mpatches.Patch(facecolor="#a04000", edgecolor="#935116", label="窄街/过渡带"),
    mpatches.Patch(facecolor="#6e2c00", edgecolor="#935116", alpha=0.35, label="老矿区（贫民区）"),
    mpatches.Patch(facecolor="#1e8449", edgecolor="#0f3460", alpha=0.2, label="企业园区（赦免者区）"),
    mpatches.Patch(facecolor="#2c3e50", edgecolor="#0f3460", label="联盟行政"),
    mpatches.Patch(facecolor="#935116", edgecolor="#0f3460", label="军事设施"),
    mpatches.Patch(facecolor="#7d6608", edgecolor="#9a7d0a", label="农业/酒厂"),
    mpatches.Patch(facecolor="#2c2c2c", edgecolor="#777777", label="断镐（废弃矿坑）"),
    mpatches.Patch(facecolor="#196f3d", edgecolor="#27ae60", alpha=0.15, label="城外农业带"),
    mlines.Line2D([], [], color="#5d6d7e", linewidth=0.8, alpha=0.4, label="主通道"),
]
ax.legend(handles=legend_elements, loc="lower right", fontsize=9,
          framealpha=0.8, facecolor="#16213e", edgecolor="#0f3460",
          labelcolor="white", ncol=2)

ax.set_xlim(-1, 21.5)
ax.set_ylim(-1.2, 14.5)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("马洛城 · Marlowe City  （常驻人口约10-15万）", fontsize=22,
             fontweight="bold", color="white", pad=15, y=0.98)

# 比例尺
ax.plot([0.5, 2.0], [-0.8, -0.8], color="white", linewidth=2, zorder=8)
ax.text(1.25, -1.0, "≈500m", fontsize=10, color="white", ha="center", zorder=8)

plt.tight_layout()
plt.savefig("map_malo_city.png", dpi=300, bbox_inches="tight",
            facecolor="#1a1a2e")
plt.close()
print("地图已生成: map_malo_city.png")
