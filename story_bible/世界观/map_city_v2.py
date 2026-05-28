import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

OUT = "C:\\Users\\zlovewt\\Desktop\\map_city_v2.png"
# Due to OSError: [Errno 22] with project dir, saves to Desktop then copies.
# To copy: Remove-Item F:\Program\novel-writer\story_bible\map_city_v2.png -Force; Copy-Item $OUT F:\Program\novel-writer\story_bible\

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(1, 1, figsize=(18, 20))
ax.set_facecolor("#1a1a2e")
ax.set_xlim(-1, 17)
ax.set_ylim(-1.5, 19)
ax.set_aspect("equal")
ax.axis("off")

def zone(pts, color, label, sub="", fs=15, sfs=9, ec=None):
    poly = mpatches.Polygon(pts, closed=True,
        facecolor=color, edgecolor=ec or color, linewidth=1.5,
        alpha=0.8, zorder=2)
    ax.add_patch(poly)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    ax.text(cx, cy+0.3, label, ha="center", va="center", fontsize=fs,
            fontweight="bold", color="white", zorder=3)
    if sub:
        ax.text(cx, cy-0.6, sub, ha="center", va="center", fontsize=sfs,
                color="#cccccc", zorder=3)

def lbl(x, y, text, fs=9, color="#aaaaaa", ha="center", va="center", rot=0):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va,
            rotation=rot, zorder=5)

# ═══════════════ 七区（不规则多边形）═══════════════

# 厂区 - 西北角，扩大填补空位
zone([(0.2, 18.2), (5.5, 18.5), (6.5, 16.5), (6.0, 14.5), (4.0, 13.5), (0.2, 13.5)],
     "#1e8449", "厂区", "赦免者制造业集群")

# 星港 - 北边
zone([(5.5, 18.5), (13.0, 18.0), (13.5, 16.0), (12.0, 14.5), (7.0, 14.0), (5.5, 15.5)],
     "#1a5276", "星港", "北部工业区")

# 后街 - 工业走廊
zone([(5.5, 14.5), (12.0, 14.2), (11.5, 10.5), (8.5, 9.5), (5.5, 11.0)],
     "#6c3483", "后街", "拆船工业带·工人住宅")

# 老矿区 - 西侧大面积，向下延伸
zone([(0.2, 13.5), (5.0, 13.0), (5.5, 10.5), (5.0, 5.8), (4.0, 3.0), (0.5, 3.5)],
     "#935116", "老矿区", "四区嵌套·帮派地盘")

# 窄桥 - 老矿区与市政区之间的缓冲地带
zone([(5.0, 11.0), (6.8, 10.8), (7.0, 7.0), (6.0, 6.5), (5.0, 7.0)],
     "#b7950b", "窄桥", "露天市场·灰色地带")

# 市政区 - 最小的区，仅十字街区核心
zone([(7.0, 9.0), (9.2, 8.8), (9.5, 6.2), (7.0, 6.0), (6.3, 7.0)],
     "#7d3c98", "市政区", "十字街区·警察局")

# 郊区 - 机构区
zone([(5.0, 5.5), (10.5, 5.5), (10.2, 1.2), (4.8, 1.5)],
     "#2c3e50", "郊区", "科考站·兵营·军械库")

# 农业带 - 底部宽阔
zone([(0.2, 1.2), (13.5, 1.2), (14.0, -0.8), (0, -0.5)],
     "#196f3d", "农业带", "合成蛋白厂·酒厂·卫星村")

# ═══════════════ 子区标注 ═══════════════

# 十字街区 - 市政区核心
lbl(8.0, 8.5, "十字街区", fs=8, color="white")
lbl(8.0, 8.0, "东街·西街·南街·北街", fs=7, color="#cccccc")
lbl(8.0, 7.5, "←广场→", fs=7, color="#cccccc")
lbl(9.0, 7.0, "联盟区", fs=7, color="#cccccc")
lbl(8.0, 6.5, "窄街(过渡带)", fs=7, color="#888888")

# 后街片区
lbl(8.5, 12.5, "南巷·熔炼区", fs=7, color="#cccccc")
lbl(9.5, 11.8, "北巷·电子拆解", fs=7, color="#cccccc")
lbl(7.5, 11.8, "中段·引擎大修", fs=7, color="#cccccc")
lbl(10.0, 10.5, "东口·零件经纪", fs=7, color="#cccccc")
lbl(8.5, 13.2, "默瑟船厂", fs=8, color="white")

# 老矿区四区
lbl(3.5, 11.5, "老矿工区", fs=8, color="white")
lbl(4.5, 10.8, "黑金酒吧", fs=7, color="#cccccc")
lbl(3.5, 9.5, "塌陷区", fs=7, color="#cccccc")
lbl(3.0, 8.5, "清道夫·沙蛇·血手帮", fs=6, color="#888888")
lbl(2.0, 7.5, "旧井区", fs=7, color="#cccccc")
lbl(1.5, 6.0, "断镐藏身处", fs=6, color="#888888")
lbl(1.0, 4.0, "矿渣堆", fs=7, color="#cccccc")

# 厂区
lbl(2.5, 16.5, "马洛生物制药", fs=7, color="white")
lbl(2.0, 15.5, "老柯布料·绿湖工坊", fs=7, color="#cccccc")
lbl(3.5, 15.0, "老孟零件·荒漠粮仓", fs=7, color="#cccccc")
lbl(1.0, 14.5, "沈的电子工坊", fs=7, color="#cccccc")
lbl(4.5, 14.0, "荒漠铁骑厂", fs=7, color="#cccccc")

# 郊区
lbl(7.5, 4.0, "科洛尼亚科考站", fs=7, color="white")
lbl(8.5, 2.8, "殖民地军械库", fs=7, color="#cccccc")

# 窄桥
lbl(6.0, 8.5, "露天市场·二手工具", fs=7, color="#cccccc")
lbl(6.0, 8.0, "廉价食棚·临时住所", fs=7, color="#888888")

# 农业带
lbl(3.0, 0.5, "马洛生物蛋白厂", fs=7, color="white")
lbl(6.0, 0.2, "水培农场·屠宰场", fs=7, color="#cccccc")
lbl(9.5, 0.0, "巴雷特酒厂", fs=7, color="#cccccc")
lbl(12.0, -0.3, "锈叶加工棚", fs=7, color="#cccccc")

# ═══════════════ 道路 ═══════════════

# 南北主干道
xs = np.linspace(7.5, 7.8, 10)
ys = np.linspace(14.2, 0.5, 10)
ax.plot(xs, ys, color="#f39c12", linewidth=2.5, linestyle="--", alpha=0.5, zorder=1)

# 后街↔窄桥↔老矿区
ax.plot([5.5, 5.5], [12.5, 11.5], color="#f39c12", linewidth=2, linestyle="--", alpha=0.4, zorder=1)

# 窄桥↔市政区↔老矿区
ax.plot([7.0, 6.8], [8.0, 8.5], color="#f39c12", linewidth=2, linestyle="--", alpha=0.4, zorder=1)
ax.plot([5.5, 5.0], [8.5, 9.0], color="#f39c12", linewidth=2, linestyle="--", alpha=0.4, zorder=1)

# 星港↔厂区
ax.plot([5.5, 5.8], [17.0, 16.5], color="#f39c12", linewidth=2, linestyle="--", alpha=0.4, zorder=1)

# 市政区↔后街
ax.plot([7.5, 7.5], [9.0, 11.0], color="#f39c12", linewidth=1.5, linestyle=":", alpha=0.3, zorder=1)

# 厂区↔后街
ax.plot([6.0, 5.5], [14.5, 14.5], color="#f39c12", linewidth=1.5, linestyle=":", alpha=0.3, zorder=1)

# ═══════════════ 标注 ═══════════════
lbl(8.0, 18.8, "北 ↑", fs=16, color="white")
lbl(7.5, -1.2, "城外荒漠 → 边疆", fs=11, color="#555555")

# ═══════════════ 图例 ═══════════════
legend_elements = [
    mpatches.Patch(facecolor="#1e8449", label="厂区"),
    mpatches.Patch(facecolor="#1a5276", label="星港"),
    mpatches.Patch(facecolor="#935116", label="老矿区"),
    mpatches.Patch(facecolor="#b7950b", label="窄桥"),
    mpatches.Patch(facecolor="#6c3483", label="后街"),
    mpatches.Patch(facecolor="#7d3c98", label="市政区"),
    mpatches.Patch(facecolor="#2c3e50", label="郊区"),
    mpatches.Patch(facecolor="#196f3d", label="农业带"),
]
ax.legend(handles=legend_elements, loc="upper left", fontsize=10,
          framealpha=0.9, facecolor="#16213e", edgecolor="#0f3460",
          labelcolor="white", ncol=1)

plt.tight_layout()
plt.savefig(OUT, dpi=300, bbox_inches="tight", facecolor="#1a1a2e")
plt.close()
print("done: " + OUT)
os.startfile(OUT)
