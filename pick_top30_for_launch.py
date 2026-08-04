"""
从590篇素材中筛选前30条起号脚本 + 制作使用追踪表
============================================
配比: 人性真相10 / 搞钱认知8 / 社交关系6 / 自我成长4 / 职场生存2
优先选：⭐金句 + 📐排比句标记的文章
"""

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import random

random.seed(42)  # 可重复的结果

SRC = 'C:/Users/lenovo/WorkBuddy/自媒体/开窍开悟开智_全素材分类_带出处_修复版.xlsx'
DST = 'C:/Users/lenovo/WorkBuddy/自媒体/起号前30条_使用追踪.xlsx'

# 目标配比
TARGET = {
    '人性真相': 10,
    '搞钱认知': 8,
    '社交关系': 6,
    '自我成长': 4,
    '职场生存': 2,
}

def pick_articles():
    """从修复版Excel中按配比选文章"""
    wb = openpyxl.load_workbook(SRC)
    ws = wb['全部素材']
    
    # 按分类收集文章
    articles_by_cat = {cat: [] for cat in TARGET}
    
    for row in range(5, ws.max_row + 1):
        v1 = ws.cell(row, 1).value  # 编号
        v2 = ws.cell(row, 2).value  # 来源
        v3 = ws.cell(row, 3).value  # 主分类
        v4 = ws.cell(row, 4).value  # 出处
        v5 = ws.cell(row, 5).value  # 内容（标题）
        v6 = ws.cell(row, 6).value  # 原文内容
        v7 = ws.cell(row, 7).value  # 长度
        v8 = ws.cell(row, 8).value  # 金句
        v9 = ws.cell(row, 9).value  # 排比句
        v10 = ws.cell(row, 10).value  # 所有分类
        
        if not v1 or not str(v1).isdigit():
            continue
        
        cat = str(v3).strip() if v3 else ''
        if cat not in TARGET:
            continue
        
        # 计算评分（优先选金句+排比句）
        score = 0
        if v8 and '⭐' in str(v8):
            score += 2
        if v9 and '📐' in str(v9):
            score += 2
        
        # 原文长度适中最好（太长难录，太短没料）
        content = str(v6 or '')
        word_count = len(content)
        if 200 <= word_count <= 800:
            score += 1
        elif word_count < 100:
            score -= 1
        
        articles_by_cat[cat].append({
            'row': row,
            'id': int(v1),
            'category': cat,
            'source': str(v2 or ''),
            'source_page': str(v4 or ''),
            'title': str(v5 or '')[:80],
            'content': content,
            'word_count': word_count,
            'has_jinju': bool(v8 and '⭐' in str(v8)),
            'has_paibi': bool(v9 and '📐' in str(v9)),
            'all_cats': str(v10 or ''),
            'score': score,
        })
    
    # 按评分排序，取每个分类需要的前N条
    selected = []
    for cat, need in TARGET.items():
        pool = articles_by_cat.get(cat, [])
        # 按评分降序，同分随机
        pool.sort(key=lambda x: (-x['score'], random.random()))
        
        picked = pool[:need]
        selected.extend(picked)
        
        print(f'  {cat}: 池子{len(pool)}篇 → 选{len(picked)}篇 '
              f'(评分前3: {", ".join([p["title"][:20] for p in picked[:3]])})')
    
    # 写入时按分类分组排序
    cat_order = {c: i for i, c in enumerate(TARGET.keys())}
    selected.sort(key=lambda x: (cat_order.get(x['category'], 99), x['score']))
    
    return selected


def build_tracking_excel(articles):
    """制作带追踪列的Excel"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '起号前30条'
    
    # 样式定义
    header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill('solid', fgColor='2F5496')
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    
    body_font = Font(name='微软雅黑', size=10)
    body_alignment = Alignment(vertical='top', wrap_text=True)
    center_alignment = Alignment(horizontal='center', vertical='center')
    
    thin_border = Border(
        left=Side(style='thin', color='B4C6E7'),
        right=Side(style='thin', color='B4C6E7'),
        top=Side(style='thin', color='B4C6E7'),
        bottom=Side(style='thin', color='B4C6E7'),
    )
    
    # 追踪列的颜色
    not_used_fill = PatternFill('solid', fgColor='FFFFFF')
    recorded_fill = PatternFill('solid', fgColor='FFF2CC')  # 淡黄
    published_fill = PatternFill('solid', fgColor='E2EFDA')  # 淡绿
    
    # 表头
    headers = [
        '序号', '分类', '出处', '文章标题',
        '原文内容（完整文章）',
        '字数', '金句', '排比', '💡 状态', '使用日期', '备注'
    ]
    
    col_widths = [6, 10, 28, 35, 60, 7, 6, 6, 14, 12, 20]
    
    for col_idx, (header_text, width) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(1, col_idx, header_text)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    
    # 冻结表头
    ws.freeze_panes = 'A2'
    
    # 筛选状态列（第9列）设置数据验证下拉
    from openpyxl.worksheet.datavalidation import DataValidation
    dv = DataValidation(type='list', formula1='"未使用,已录制,已发布"', allow_blank=True)
    dv.error = '请选择：未使用 / 已录制 / 已发布'
    dv.errorTitle = '无效输入'
    ws.add_data_validation(dv)
    
    # 写入数据
    for i, art in enumerate(articles):
        row = i + 2
        
        ws.cell(row, 1, i + 1).font = body_font
        ws.cell(row, 1).alignment = center_alignment
        
        ws.cell(row, 2, art['category']).font = body_font
        ws.cell(row, 2).alignment = center_alignment
        
        ws.cell(row, 3, art['source_page']).font = body_font
        
        ws.cell(row, 4, art['title']).font = Font(name='微软雅黑', size=10, bold=True)
        
        ws.cell(row, 5, art['content']).font = body_font
        ws.cell(row, 5).alignment = body_alignment
        
        ws.cell(row, 6, art['word_count']).font = body_font
        ws.cell(row, 6).alignment = center_alignment
        
        jinju = '⭐' if art['has_jinju'] else ''
        paibi = '📐' if art['has_paibi'] else ''
        ws.cell(row, 7, jinju).font = body_font
        ws.cell(row, 7).alignment = center_alignment
        ws.cell(row, 8, paibi).font = body_font
        ws.cell(row, 8).alignment = center_alignment
        
        # 状态列：默认"未使用"
        status_cell = ws.cell(row, 9, '未使用')
        status_cell.font = Font(name='微软雅黑', size=10, color='999999')
        status_cell.alignment = center_alignment
        status_cell.fill = not_used_fill
        dv.add(status_cell)
        
        ws.cell(row, 10, '').font = body_font  # 使用日期
        ws.cell(row, 10).alignment = center_alignment
        ws.cell(row, 11, '').font = body_font  # 备注
        
        # 隔行颜色
        if i % 2 == 1:
            for col in range(1, 12):
                ws.cell(row, col).fill = PatternFill('solid', fgColor='F2F2F2')
        
        # 边框
        for col in range(1, 12):
            ws.cell(row, col).border = thin_border
    
    # 设置行高
    ws.row_dimensions[1].height = 30
    for i in range(2, len(articles) + 2):
        ws.row_dimensions[i].height = 60
    
    # ====== Sheet2: 使用说明 ======
    ws2 = wb.create_sheet('使用说明')
    
    instructions = [
        ['起号前30条 - 使用追踪表', ''],
        ['', ''],
        ['📌 配比方案', ''],
        ['', ''],
        ['分类', '数量'],
        ['人性真相', '10条 — 冲突感强，拉流量'],
        ['搞钱认知', '8条 — 高分享率，追热度'],
        ['社交关系', '6条 — 覆盖面广，保完播'],
        ['自我成长', '4条 — 定人设，账号灵魂'],
        ['职场生存', '2条 — 占赛道，差异化'],
        ['', ''],
        ['🎯 使用方法', ''],
        ['1. 选中一条 → 打开原文内容列 → 改编成口播稿', ''],
        ['2. 录制完成后 → 在"状态"列选"已录制"', ''],
        ['3. 发布后 → 改选"已发布"，填写日期', ''],
        ['4. 一条用完前不要选下一条同分类的', ''],
        ['', ''],
        ['💡 筛选标准', ''],
        ['- ⭐标 = 本身就是金句，适合做钩子或结尾', ''],
        ['- 📐标 = 排比句式，口播节奏感强', ''],
        ['- 字数200~800字 = 约1.5~5分钟口播时长', ''],
    ]
    
    for i, (a, b) in enumerate(instructions, 1):
        cell_a = ws2.cell(i, 1, a)
        cell_b = ws2.cell(i, 2, b)
        if i == 1:
            cell_a.font = Font(name='微软雅黑', size=16, bold=True, color='2F5496')
        elif i <= 4:
            cell_a.font = Font(name='微软雅黑', size=11, bold=True, color='2F5496')
        else:
            cell_a.font = Font(name='微软雅黑', size=10)
            cell_b.font = Font(name='微软雅黑', size=10)
    
    ws2.column_dimensions['A'].width = 20
    ws2.column_dimensions['B'].width = 50
    
    # 保存
    wb.save(DST)
    print(f'\n✅ 保存至: {DST}')
    print(f'   共 {len(articles)} 条脚本')
    
    # 统计
    from collections import Counter
    cat_count = Counter(a['category'] for a in articles)
    print(f'   配比: {dict(cat_count)}')
    print(f'   含⭐金句: {sum(1 for a in articles if a["has_jinju"])}条')
    print(f'   含📐排比: {sum(1 for a in articles if a["has_paibi"])}条')


def main():
    print('🚀 起号前30条 - 筛选 & 追踪表制作')
    print('=' * 50)
    
    print('\n📂 读取素材库...')
    articles = pick_articles()
    
    print('\n📝 制作追踪Excel...')
    build_tracking_excel(articles)
    
    print('\n✅ 完成! 打开Excel开始录视频吧!')


if __name__ == '__main__':
    main()
