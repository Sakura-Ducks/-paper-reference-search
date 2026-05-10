# -*- coding: utf-8 -*-
"""
论文参考文献 Skill 通用生图模板
将文献数据直接构建 HTML 渲染为 PNG（不经过 Markdown 转换）
支持：冷/暖双色行交替、语种文本色、文献类别色、评分红→绿渐变、底部图例
"""
from weasyprint import HTML
import fitz
from PIL import Image
import os

# ============================================================
# 配置区 —— 修改这三个变量
# ============================================================
OUTPUT_PNG = '输出.png'          # 输出 PNG 路径
TABLE_TITLE = '表1 标题'         # 显示在表格上方的标题
TABLE_TYPE = 'citation_map'      # 'citation_map'（引用位置图）或 'verification'（验证报告）
# ============================================================

# ---------- 配色常量 ----------
HEADER_BG = '#2D4169'
BODY_TEXT_CN = '#141E32'
BODY_TEXT_EN = '#007A73'
COOL_1 = '#EBF2FF'
COOL_2 = '#F5FBFF'
WARM_1 = '#FFFBF5'
WARM_2 = '#FFF5EB'
BORDER = '#D7DAE1'
CHECK_GREEN = '#00783C'
BOOK_BROWN = '#8B4513'
STD_PURPLE = '#643CB4'
SCORE_COLORS = {6: '#D32F2F', 7: '#E67E22', 8: '#F4B400', 9: '#7CB342', 10: '#2E7D32'}


def render(data, headers, output_png, title, col_widths=None):
    """
    data: list of dicts, each dict 对应一行
    headers: list of (列名, 宽度px, 是否左对齐)
    col_widths: 可选，覆盖 headers 中的宽度
    """
    PAGE_W = 1850
    CONTENT_W = 1770
    PAD = 40

    if col_widths:
        for i, w in enumerate(col_widths):
            headers[i] = (headers[i][0], w, headers[i][2] if len(headers[i]) > 2 else False)

    # ---- 构建 CSS ----
    css = f"""
@page {{ size: {PAGE_W}px 1800px; margin: 0; }}
html {{ background: white; }}
body {{
    margin: 0; padding: 0;
    font-family: "Microsoft YaHei", "SimHei", sans-serif;
    background: white;
}}
.table-wrapper {{
    width: {CONTENT_W}px; margin: 0 auto;
    padding: 20px {PAD}px 20px {PAD}px; background: white;
}}
.table-title {{
    text-align: center; font-size: 26px; font-weight: bold;
    color: {HEADER_BG}; margin-bottom: 12px;
}}
table {{ width: 100%; border-collapse: collapse; }}
th {{
    background-color: {HEADER_BG}; color: #FFFFFF;
    font-size: 24px; font-weight: bold; padding: 8px 6px;
    border: 1px solid {HEADER_BG}; text-align: center;
    vertical-align: middle;
}}
td {{
    color: {BODY_TEXT_CN}; font-size: 22px; padding: 6px 6px;
    border: 1px solid {BORDER}; text-align: center;
    vertical-align: middle; line-height: 1.4;
}}
tr.cool-even td {{ background-color: {COOL_1}; }}
tr.cool-odd  td {{ background-color: {COOL_2}; }}
tr.warm-even td {{ background-color: {WARM_1}; }}
tr.warm-odd  td {{ background-color: {WARM_2}; }}
td.col-left {{ text-align: left; }}
.check-green {{ color: {CHECK_GREEN}; font-weight: bold; }}
.lang-en {{ color: {BODY_TEXT_EN}; }}
.lang-cn {{ color: {BODY_TEXT_CN}; }}
.type-book {{ color: {BOOK_BROWN}; font-weight: bold; }}
.type-standard {{ color: {STD_PURPLE}; font-weight: bold; }}
.score-6 {{ color: {SCORE_COLORS[6]}; font-weight: bold; }}
.score-7 {{ color: {SCORE_COLORS[7]}; font-weight: bold; }}
.score-8 {{ color: {SCORE_COLORS[8]}; font-weight: bold; }}
.score-9 {{ color: {SCORE_COLORS[9]}; font-weight: bold; }}
.score-10 {{ color: {SCORE_COLORS[10]}; font-weight: bold; }}
.legend {{
    margin-top: 14px; padding: 8px 0;
    border-top: 1px solid {BORDER};
    font-size: 20px; color: #3C3C50;
    text-align: left; line-height: 1.6;
}}
.legend-title {{ font-weight: bold; color: {HEADER_BG}; }}
.legend-item {{ display: inline-block; margin-right: 18px; }}
.legend-swatch {{
    display: inline-block; width: 18px; height: 14px;
    border: 1px solid {BORDER}; vertical-align: middle;
    margin-right: 4px;
}}
.legend-swatch.cool1 {{ background-color: {COOL_1}; }}
.legend-swatch.warm1 {{ background-color: {WARM_1}; }}
.legend-swatch.header-swatch {{ background-color: {HEADER_BG}; }}
"""

    # ---- 构建表头 ----
    th_html = '<tr>' + ''.join(
        f'<th style="width:{w}px;">{n}</th>' for n, w, *_ in headers
    ) + '</tr>'

    # ---- 构建数据行 ----
    rows_html = ''
    for ri, row in enumerate(data):
        # 行色分组：根据 row 中的 _group 字段决定冷/暖
        group = row.get('_group', 'cool')
        # 同组内交替
        same_group_idx = sum(1 for j in range(ri) if data[j].get('_group', 'cool') == group)
        if group == 'cool':
            row_cls = 'cool-even' if same_group_idx % 2 == 0 else 'cool-odd'
        else:
            row_cls = 'warm-even' if same_group_idx % 2 == 0 else 'warm-odd'

        cells = ''
        for ci, (col_name, col_w, *rest) in enumerate(headers):
            is_left = rest[0] if rest else False
            val = row.get(f'col{ci}', '')
            align_cls = 'col-left' if is_left else ''

            # 从 row 中取 cell 的 CSS 类
            cell_cls = row.get(f'cls{ci}', '')
            cls_str = f'{align_cls} {cell_cls}'.strip()

            cells += f'<td class="{cls_str}">{val}</td>' if cls_str else f'<td>{val}</td>'

        rows_html += f'<tr class="{row_cls}">{cells}</tr>'

    # ---- 底部图例 ----
    if TABLE_TYPE == 'citation_map':
        legend = f'''
    <div class="legend">
        <span class="legend-title">图例 </span>
        <span class="legend-item"><span class="legend-swatch header-swatch"></span> 表头</span>
        <span class="legend-item"><span class="legend-swatch cool1"></span> 冷色组</span>
        <span class="legend-item"><span class="legend-swatch warm1"></span> 暖色组</span>
        <span style="margin-left:16px;">
            <b>文本色：</b>
            <span style="color:{BODY_TEXT_EN};">英文文献</span>
            <span style="color:{BODY_TEXT_CN};margin-left:10px;">中文文献</span>
            <span style="color:{BOOK_BROWN};margin-left:10px;">[M]书籍</span>
            <span style="color:{STD_PURPLE};margin-left:10px;">[S]标准</span>
        </span>
    </div>'''
    else:
        legend = f'''
    <div class="legend">
        <span class="legend-title">图例 </span>
        <span class="legend-item"><span class="legend-swatch header-swatch"></span> 表头</span>
        <span class="legend-item"><span class="legend-swatch cool1"></span> 英文文献行</span>
        <span class="legend-item"><span class="legend-swatch warm1"></span> 中文文献行</span>
        <span class="legend-item" style="margin-left:16px;"><span class="check-green">&#x2713;</span> 已通过验证</span>
        <br>
        <span style="margin-left:62px;">
            <b>文本色：</b>
            <span style="color:{BODY_TEXT_EN};">英文文献</span>
            <span style="color:{BODY_TEXT_CN};margin-left:10px;">中文文献</span>
            <span style="color:{BOOK_BROWN};margin-left:10px;">[M]书籍</span>
            <span style="color:{STD_PURPLE};margin-left:10px;">[S]标准</span>
            <span style="margin-left:12px;"><b>评分：</b></span>
            <span style="color:{SCORE_COLORS[6]};">6</span>
            <span style="color:{SCORE_COLORS[7]};margin-left:3px;">7</span>
            <span style="color:{SCORE_COLORS[8]};margin-left:3px;">8</span>
            <span style="color:{SCORE_COLORS[9]};margin-left:3px;">9</span>
            <span style="color:{SCORE_COLORS[10]};margin-left:3px;">10</span>
        </span>
    </div>'''

    # ---- 拼装 HTML ----
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"><style>{css}</style></head>
<body>
<div class="table-wrapper">
    <div class="table-title">{title}</div>
    <table><thead>{th_html}</thead><tbody>{rows_html}</tbody></table>
    {legend}
</div>
</body></html>'''

    # ---- 渲染 PDF → PNG ----
    pdf_path = output_png.replace('.png', '_tmp.pdf')
    HTML(string=html).write_pdf(pdf_path)

    doc = fitz.open(pdf_path)
    mat = fitz.Matrix(2.0, 2.0)
    pix = doc[0].get_pixmap(matrix=mat)
    pix.save(output_png)
    doc.close()

    # ---- 裁剪底部空白 ----
    img = Image.open(output_png)
    w, h = img.size
    for y in range(h - 1, 0, -1):
        row_pixels = list(img.crop((0, y, w, y + 1)).getdata())
        if not all(sum(p[:3]) >= 750 for p in row_pixels):
            crop_h = min(y + 30, h)
            if crop_h < h:
                img = img.crop((0, 0, w, crop_h))
                img.save(output_png)
            break

    os.remove(pdf_path)
    size_kb = os.path.getsize(output_png) / 1024
    print(f'PNG: {output_png} ({size_kb:.0f} KB, {img.size[0]}x{img.size[1]}px)')
    print('Done.')


# ============================================================
# 使用示例
# ============================================================
if __name__ == '__main__':
    # 示例：文献验证报告
    data = [
        {'_group': 'cool', 'col0': '[1]', 'col1': 'Smith J',
         'cls1': 'lang-en',  # 第一作者：英文色
         'col2': 'CAD/CAE/CAM integration review',
         'cls2': 'lang-en col-left',  # 标题：英文色+左对齐
         'col3': '2022', 'col4': 'doi.org/10.xxx <span class="check-green">&#x2713;</span>',
         'cls4': 'col-left', 'col5': '9/10', 'cls5': 'score-9',
         'col6': '期刊论文[J]', 'cls6': 'type-journal'},
        {'_group': 'warm', 'col0': '[2]', 'col1': '张伟',
         'cls1': 'lang-cn', 'col2': '注塑模具设计优化研究',
         'cls2': 'lang-cn col-left', 'col3': '2021',
         'col4': '知网检索 <span class="check-green">&#x2713;</span>',
         'cls4': 'col-left', 'col5': '8/10', 'cls5': 'score-8',
         'col6': '期刊论文[J]', 'cls6': 'type-journal'},
    ]

    headers = [
        ('编号', 55), ('第一作者', 100), ('文献标题(简)', 300, True),
        ('年份', 60), ('DOI/来源验证', 240, True),
        ('相关性', 55), ('文献类别', 90),
    ]

    render(data, headers, OUTPUT_PNG, TABLE_TITLE)
