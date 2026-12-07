# -*- coding: utf-8 -*-
"""
绘制实验二“第 18 组共享材料”的概念 ER 图与表间关系图（可读版）。
画布逻辑尺寸约 900×710，插入 Word 后文字约 6–10 pt。
依赖：Python 3 + Pillow；Windows 下运行 `python draw_diagrams.py` 可重新生成两张 PNG。
表名与字段沿用小组订单链路提交版本（sql/01～03）：user_account、book_listing、reservation_order。
标题与说明改为组级口径，供《互评交换材料_第18组.docx》使用。
"""
from __future__ import annotations

import math
import os
from PIL import Image, ImageDraw, ImageFont

SCALE = 2
FONT_DIR = r"C:\Windows\Fonts"
FONT_CN = os.path.join(FONT_DIR, "msyh.ttc")
FONT_CN_B = os.path.join(FONT_DIR, "msyhbd.ttc")
FONT_MONO = os.path.join(FONT_DIR, "consola.ttf")
FONT_MONO_B = os.path.join(FONT_DIR, "consolab.ttf")

COL_TEXT = "#1F1F1F"
COL_MUTED = "#595959"
COL_LINE = "#404040"
COL_USER_FILL, COL_USER_LINE = "#E2F0D9", "#548235"
COL_BOOK_FILL, COL_BOOK_LINE = "#DEEBF7", "#2F5597"
COL_ORDER_FILL, COL_ORDER_LINE = "#FFF2CC", "#BF9000"
COL_REL_FILL, COL_REL_LINE = "#FCE4D6", "#C55A11"
COL_ATTR_FILL, COL_ATTR_LINE = "#FFFFFF", "#7F7F7F"
COL_HEADER = "#2F5597"
COL_ROW_ALT = "#F2F5FA"
COL_PK = "#BF9000"
COL_FK = "#2F5597"
COL_UK = "#548235"


def F(path, size):
    return ImageFont.truetype(path, int(size * SCALE), index=0)


def canvas(w, h):
    img = Image.new("RGB", (w * SCALE, h * SCALE), "white")
    return img, ImageDraw.Draw(img)


def S(v):
    return v * SCALE


def line(draw, xy, fill=COL_LINE, width=1.6):
    draw.line([(S(x), S(y)) for x, y in xy], fill=fill, width=max(1, int(width * SCALE)))


def dashed_line(draw, xy, fill=COL_LINE, width=1.2, dash=6, gap=4):
    (x1, y1), (x2, y2) = xy
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        line(draw, [(x1 + ux * pos, y1 + uy * pos), (x1 + ux * end, y1 + uy * end)],
             fill=fill, width=width)
        pos = end + gap


def dashed_rect(draw, box, fill="white", outline=COL_ATTR_LINE, width=1.2):
    x1, y1, x2, y2 = box
    draw.rectangle([S(x1), S(y1), S(x2), S(y2)], fill=fill)
    dashed_line(draw, [(x1, y1), (x2, y1)], outline, width)
    dashed_line(draw, [(x2, y1), (x2, y2)], outline, width)
    dashed_line(draw, [(x2, y2), (x1, y2)], outline, width)
    dashed_line(draw, [(x1, y2), (x1, y1)], outline, width)


def text_center(draw, box, text, fnt, fill=COL_TEXT, spacing=2):
    x1, y1, x2, y2 = box
    draw.multiline_text(((x1 + x2) / 2 * SCALE, (y1 + y2) / 2 * SCALE), text,
                        font=fnt, fill=fill, anchor="mm", align="center",
                        spacing=spacing * SCALE)


def text_left(draw, x, y, text, fnt, fill=COL_TEXT):
    draw.text((S(x), S(y)), text, font=fnt, fill=fill, anchor="lm")


def text_right(draw, x, y, text, fnt, fill=COL_TEXT):
    draw.text((S(x), S(y)), text, font=fnt, fill=fill, anchor="rm")


def rounded_box(draw, box, fill, outline, width=1.8, radius=6):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle([S(x1), S(y1), S(x2), S(y2)], radius=S(radius), fill=fill,
                           outline=outline, width=max(1, int(width * SCALE)))


def diamond(draw, cx, cy, w, h, fill, outline, width=1.6):
    pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
    draw.polygon([(S(x), S(y)) for x, y in pts], fill=fill, outline=outline,
                 width=max(1, int(width * SCALE)))


def ellipse(draw, cx, cy, w, h, fill, outline, width=1.2):
    draw.ellipse([S(cx - w / 2), S(cy - h / 2), S(cx + w / 2), S(cy + h / 2)],
                 fill=fill, outline=outline, width=max(1, int(width * SCALE)))


def draw_attr(draw, cx, cy, w, h, name, key=False):
    ellipse(draw, cx, cy, w, h, COL_ATTR_FILL, COL_ATTR_LINE, width=1.3)
    fnt = F(FONT_CN_B if key else FONT_CN, 14.0)
    draw.text((S(cx), S(cy)), name, font=fnt, fill=COL_TEXT, anchor="mm")
    if key:
        bbox = draw.textbbox((0, 0), name, font=fnt)
        tw = (bbox[2] - bbox[0]) / SCALE
        line(draw, [(cx - tw / 2, cy + 9), (cx + tw / 2, cy + 9)], fill=COL_TEXT, width=1.1)


# ---------------------------------------------------------------------------
# 图 1：概念 ER 图（第 18 组共享三实体模型）
# ---------------------------------------------------------------------------
def concept_er(path):
    W, H = 900, 710
    img, draw = canvas(W, H)

    text_center(draw, (0, 10, W, 34), "第 18 组 · 概念 ER 图", F(FONT_CN_B, 20))
    text_center(draw, (0, 36, W, 52), "Chen 表示法（关键属性；完整属性见数据字典）", F(FONT_CN, 11), COL_MUTED)

    # ---- 连接线：发布（USER—BOOK_LISTING，水平） ----
    line(draw, [(230, 175), (275, 175)])
    line(draw, [(335, 175), (380, 175)])
    # ---- 连接线：预留（USER—RESERVATION_ORDER，竖直，经左侧） ----
    line(draw, [(145, 220), (145, 315)])
    line(draw, [(145, 375), (145, 470)])
    # ---- 连接线：对应（BOOK_LISTING—RESERVATION_ORDER，竖直，经右侧） ----
    line(draw, [(510, 225), (510, 315)])
    line(draw, [(510, 375), (510, 470)])

    # ---- 属性连接线 ----
    links = [
        ((75, 95), (110, 130)), ((215, 95), (180, 130)),          # USER 属性
        ((420, 98), (455, 120)), ((545, 98), (530, 120)),         # 书籍属性
        ((700, 196), (630, 172)),                                  # 书籍 status 属性
        ((330, 615), (350, 580)), ((445, 615), (440, 580)),
        ((585, 615), (545, 580)),                                  # 订单属性
    ]
    for a, b in links:
        line(draw, [a, b], fill="#A6A6A6", width=1.0)

    # ---- 实体：USER ----
    rounded_box(draw, (60, 130, 230, 220), COL_USER_FILL, COL_USER_LINE)
    draw.text((S(145), S(160)), "USER 用户", font=F(FONT_CN_B, 17), fill=COL_TEXT, anchor="mm")
    draw.text((S(145), S(192)), "买家 / 卖家", font=F(FONT_CN, 11), fill=COL_MUTED, anchor="mm")

    # ---- 实体：BOOK_LISTING ----
    rounded_box(draw, (380, 120, 630, 225), COL_BOOK_FILL, COL_BOOK_LINE)
    draw.text((S(505), S(153)), "BOOK_LISTING", font=F(FONT_CN_B, 16), fill=COL_TEXT, anchor="mm")
    draw.text((S(505), S(180)), "书籍发布记录（书）", font=F(FONT_CN, 12), fill=COL_TEXT, anchor="mm")
    draw.text((S(505), S(203)), "一条记录 = 一本实体书", font=F(FONT_CN, 10.5), fill=COL_MUTED, anchor="mm")

    # ---- 实体：RESERVATION_ORDER ----
    rounded_box(draw, (300, 470, 600, 580), COL_ORDER_FILL, COL_ORDER_LINE)
    draw.text((S(450), S(503)), "RESERVATION_ORDER", font=F(FONT_CN_B, 16), fill=COL_TEXT, anchor="mm")
    draw.text((S(450), S(530)), "预留订单", font=F(FONT_CN, 12), fill=COL_TEXT, anchor="mm")
    draw.text((S(450), S(553)), "取消后历史保留，不删除记录", font=F(FONT_CN, 10.5), fill=COL_MUTED, anchor="mm")

    # ---- 联系：发布 ----
    diamond(draw, 305, 175, 60, 42, COL_REL_FILL, COL_REL_LINE)
    text_center(draw, (275, 154, 335, 196), "发布", F(FONT_CN_B, 15))
    # ---- 联系：预留 ----
    diamond(draw, 145, 345, 60, 42, COL_REL_FILL, COL_REL_LINE)
    text_center(draw, (115, 324, 175, 366), "预留", F(FONT_CN_B, 14))
    # ---- 联系：对应 ----
    diamond(draw, 510, 345, 60, 42, COL_REL_FILL, COL_REL_LINE)
    text_center(draw, (480, 324, 540, 366), "对应", F(FONT_CN_B, 14))

    # ---- 属性：USER ----
    draw_attr(draw, 75, 75, 100, 40, "user_id", key=True)
    draw_attr(draw, 215, 75, 115, 40, "username")
    # ---- 属性：BOOK_LISTING ----
    draw_attr(draw, 420, 78, 100, 40, "book_id", key=True)
    draw_attr(draw, 545, 78, 85, 40, "title")
    draw_attr(draw, 700, 175, 105, 42, "status（书）")
    # ---- 属性：RESERVATION_ORDER ----
    draw_attr(draw, 330, 635, 100, 40, "order_id", key=True)
    draw_attr(draw, 445, 635, 95, 40, "status")
    draw_attr(draw, 585, 635, 120, 40, "cancelled_at")

    # ---- 基数与可选性标注 ----
    text_left(draw, 236, 152, "1", F(FONT_CN_B, 15))
    text_left(draw, 342, 152, "N", F(FONT_CN_B, 15))
    text_left(draw, 238, 200, "1 位发布者", F(FONT_CN, 10.5), COL_MUTED)
    text_left(draw, 340, 200, "0..N 本书", F(FONT_CN, 10.5), COL_MUTED)

    text_left(draw, 152, 240, "1", F(FONT_CN_B, 15))
    text_left(draw, 152, 448, "N", F(FONT_CN_B, 15))
    text_left(draw, 158, 262, "0..N 单（买家发起）", F(FONT_CN, 10.5), COL_MUTED)
    text_left(draw, 158, 428, "1 位买家", F(FONT_CN, 10.5), COL_MUTED)

    text_left(draw, 517, 240, "1", F(FONT_CN_B, 15))
    text_left(draw, 517, 448, "N", F(FONT_CN_B, 15))
    text_left(draw, 528, 258, "一本书可有多条历史订单", F(FONT_CN, 10.5), COL_MUTED)
    text_left(draw, 528, 425, "同一时刻最多 1 条 ACTIVE", F(FONT_CN, 10.5), COL_MUTED)

    # ---- 底部图例与说明 ----
    text_left(draw, 40, 663,
              "图例：矩形 = 实体　椭圆 = 属性　菱形 = 联系　下划线 = 标识　1:N = 一对多",
              F(FONT_CN, 10), COL_MUTED)
    text_left(draw, 40, 688,
              "状态联动：下单 → 订单 ACTIVE + 书籍 RESERVED；取消 → 订单 CANCELLED（写 cancelled_at）+ 书籍 AVAILABLE；同一本书最多 1 条 ACTIVE，历史订单保留。",
              F(FONT_CN, 10.5), COL_TEXT)

    img = img.resize((W * SCALE, H * SCALE), Image.LANCZOS)
    img.save(path, dpi=(300, 300))
    print("saved", path, img.size)


# ---------------------------------------------------------------------------
# 图 2：表间关系图（三张表，含状态联动说明）
# ---------------------------------------------------------------------------
def table_box(draw, x, y, w, title, rows):
    header_h = 34
    row_h = 21
    h = header_h + row_h * len(rows)
    draw.rectangle([S(x), S(y), S(x + w), S(y + h)], fill="white", outline="#8EA9DB",
                   width=max(1, int(1.3 * SCALE)))
    draw.rectangle([S(x), S(y), S(x + w), S(y + header_h)], fill=COL_HEADER)
    text_left(draw, x + 8, y + header_h / 2, title, F(FONT_CN_B, 14), "white")
    for i, (key, name, nullable) in enumerate(rows):
        ry = y + header_h + i * row_h
        if i % 2 == 1:
            draw.rectangle([S(x), S(ry), S(x + w), S(ry + row_h)], fill=COL_ROW_ALT)
        draw.line([S(x), S(ry), S(x + w), S(ry)], fill="#D9E2F3", width=max(1, int(0.5 * SCALE)))
        bx = x + 6
        if key in ("PK", "FK", "UK"):
            color = {"PK": COL_PK, "FK": COL_FK, "UK": COL_UK}[key]
            draw.rounded_rectangle([S(bx), S(ry + 4), S(bx + 24), S(ry + row_h - 4)],
                                   radius=S(2), fill=color)
            text_center(draw, (bx, ry + 3, bx + 24, ry + row_h - 3), key, F(FONT_MONO_B, 9), "white")
        nx = x + 34
        draw.text((S(nx), S(ry + row_h / 2)), name, font=F(FONT_MONO, 13), fill=COL_TEXT, anchor="lm")
        if nullable:
            draw.text((S(x + w - 6), S(ry + row_h / 2)), "NULL", font=F(FONT_MONO, 9),
                      fill="#A6A6A6", anchor="rm")
    return x, y, x + w, y + h


def crow_foot(draw, x, y, direction="right", size=8):
    """鸦脚（多端）：apex 在线上，三条短线张向 direction 方向。"""
    if direction == "right":
        apex = (x - 7, y)
        pts = [(x, y - size), (x, y), (x, y + size)]
    elif direction == "left":
        apex = (x + 7, y)
        pts = [(x, y - size), (x, y), (x, y + size)]
    elif direction == "down":
        apex = (x, y - 7)
        pts = [(x - size, y), (x, y), (x + size, y)]
    else:  # up
        apex = (x, y + 7)
        pts = [(x - size, y), (x, y), (x + size, y)]
    for p in pts:
        line(draw, [apex, p], fill=COL_LINE, width=1.4)


def one_bar(draw, x, y, direction="right", gap=4):
    """“1”端双竖线；direction 表示线延伸方向，横杠垂直于线。"""
    if direction in ("right", "left"):
        for dx in (0, gap):
            sx = x - dx if direction == "right" else x + dx
            line(draw, [(sx, y - 9), (sx, y + 9)], fill=COL_LINE, width=1.4)
    else:
        for dy in (0, gap):
            sy = y + dy if direction == "down" else y - dy
            line(draw, [(x - 9, sy), (x + 9, sy)], fill=COL_LINE, width=1.4)


def zero_circle(draw, x, y, direction="right", r=4):
    """可选端“0”圆圈，画在横杠外侧（沿 direction 回退）。"""
    off = 15
    if direction == "right":
        cx, cy = x - off, y
    elif direction == "left":
        cx, cy = x + off, y
    elif direction == "down":
        cx, cy = x, y - off
    else:
        cx, cy = x, y + off
    draw.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill="white", outline=COL_LINE,
                 width=max(1, int(1.2 * SCALE)))


def table_relationship(path):
    W, H = 900, 700
    img, draw = canvas(W, H)

    text_center(draw, (0, 10, W, 34), "第 18 组 · 表间关系图", F(FONT_CN_B, 20))
    text_center(draw, (0, 36, W, 52), "鸦脚表示法（Crow's Foot）：实际表名、关键字段与主外键", F(FONT_CN, 11), COL_MUTED)

    user_rows = [
        ("PK", "user_id", False),
        ("UK", "username", False),
        ("", "created_at", False),
    ]
    book_rows = [
        ("PK", "book_id", False),
        ("FK", "seller_id", False),
        ("", "title", False),
        ("", "author", False),
        ("", "category", False),
        ("", "book_condition", False),
        ("", "price", False),
        ("", "description", True),
        ("", "cover_url", True),
        ("", "status", False),
    ]
    order_rows = [
        ("PK", "order_id", False),
        ("FK", "buyer_id", False),
        ("FK", "book_id", False),
        ("", "status", False),
        ("", "created_at", False),
        ("", "cancelled_at", True),
        ("UK", "active_book_key", True),
    ]

    # 三角布局：用户居左，书籍居右上，订单居右下
    ub = table_box(draw, 40, 180, 210, "user_account（用户）", user_rows)
    bb = table_box(draw, 400, 70, 240, "book_listing（书籍发布）", book_rows)
    ob = table_box(draw, 400, 440, 240, "reservation_order（预留订单）", order_rows)

    # ---- user_account 1:N book_listing（发布，水平） ----
    y1 = 200
    line(draw, [(ub[2], y1), (bb[0], y1)], fill=COL_LINE, width=1.8)
    one_bar(draw, ub[2], y1, direction="right")
    zero_circle(draw, bb[0], y1, direction="right")
    crow_foot(draw, bb[0], y1, direction="right")
    text_left(draw, ub[2] + 8, y1 - 14, "1", F(FONT_CN_B, 13), COL_TEXT)
    text_left(draw, bb[0] - 42, y1 - 14, "0..N", F(FONT_CN_B, 13), COL_TEXT)
    text_center(draw, (ub[2] + 4, y1 + 2, bb[0] - 4, y1 + 20), "发布", F(FONT_CN, 11), COL_MUTED)

    # ---- user_account 1:N reservation_order（预留，折线） ----
    xu, yo = 140, 530
    line(draw, [(xu, ub[3]), (xu, yo)], fill=COL_LINE, width=1.8)
    line(draw, [(xu, yo), (ob[0], yo)], fill=COL_LINE, width=1.8)
    one_bar(draw, xu, ub[3], direction="down")
    zero_circle(draw, ob[0], yo, direction="right")
    crow_foot(draw, ob[0], yo, direction="right")
    text_left(draw, xu + 8, ub[3] + 16, "1", F(FONT_CN_B, 13), COL_TEXT)
    text_left(draw, ob[0] - 42, yo - 14, "0..N", F(FONT_CN_B, 13), COL_TEXT)
    text_left(draw, xu + 10, yo - 14, "预留（买家）", F(FONT_CN, 11), COL_MUTED)

    # ---- book_listing 1:N reservation_order（对应，竖直） ----
    x2 = 530
    line(draw, [(x2, bb[3]), (x2, ob[1])], fill=COL_LINE, width=1.8)
    one_bar(draw, x2, bb[3], direction="down")
    zero_circle(draw, x2, ob[1], direction="down")
    crow_foot(draw, x2, ob[1], direction="down")
    text_left(draw, x2 + 8, bb[3] + 16, "1", F(FONT_CN_B, 13), COL_TEXT)
    text_left(draw, x2 + 8, ob[1] - 26, "0..N", F(FONT_CN_B, 13), COL_TEXT)
    text_left(draw, x2 + 12, 366, "对应", F(FONT_CN, 11), COL_MUTED)
    text_left(draw, x2 + 12, 388, "同一时刻最多 1 条 ACTIVE", F(FONT_CN, 10.5), COL_MUTED)

    # ---- 图例（三行短行，整体避开 x=530 竖直连线与 x=140 折线） ----
    ly = 338
    text_left(draw, 170, ly, "图例：", F(FONT_CN_B, 12), COL_TEXT)
    one_bar(draw, 228, ly, direction="right", gap=4)
    text_left(draw, 240, ly, "1（仅一个）", F(FONT_CN, 11), COL_MUTED)
    zero_circle(draw, 325, ly, direction="right")
    crow_foot(draw, 325, ly, direction="right")
    text_left(draw, 339, ly, "0..N（零或多）", F(FONT_CN, 11), COL_MUTED)
    ly2 = 364
    draw.rounded_rectangle([S(190), S(ly2 - 7), S(210), S(ly2 + 7)], radius=S(2), fill=COL_PK)
    text_left(draw, 216, ly2, "PK 主键", F(FONT_CN, 11), COL_MUTED)
    draw.rounded_rectangle([S(286), S(ly2 - 7), S(306), S(ly2 + 7)], radius=S(2), fill=COL_FK)
    text_left(draw, 312, ly2, "FK 外键", F(FONT_CN, 11), COL_MUTED)
    ly3 = 390
    draw.rounded_rectangle([S(190), S(ly3 - 7), S(210), S(ly3 + 7)], radius=S(2), fill=COL_UK)
    text_left(draw, 216, ly3, "UK 唯一键", F(FONT_CN, 11), COL_MUTED)
    text_left(draw, 312, ly3, "NULL = 可空", F(FONT_CN, 11), COL_MUTED)

    # ---- 取消事务说明（虚线框） ----
    dashed_rect(draw, (40, 640, 860, 690), fill="#FFFDF5", outline=COL_ORDER_LINE, width=1.2)
    text_left(draw, 52, 656,
              "状态联动与有效订单约束：下单时创建 ACTIVE 订单并将 book_listing.status 置为 RESERVED；取消时改为 CANCELLED 并写入 cancelled_at，书籍恢复 AVAILABLE。",
              F(FONT_CN, 10.5), COL_TEXT)
    text_left(draw, 52, 676,
              "active_book_key 仅对 ACTIVE 订单取 book_id，唯一索引保证同一本书最多 1 条 ACTIVE；取消后置 NULL，历史订单保留并允许再次下单。",
              F(FONT_CN, 10.5), COL_TEXT)

    img = img.resize((W * SCALE, H * SCALE), Image.LANCZOS)
    img.save(path, dpi=(300, 300))
    print("saved", path, img.size)


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    concept_er(os.path.join(out, "group-concept-er.png"))
    table_relationship(os.path.join(out, "group-table-relationship.png"))
