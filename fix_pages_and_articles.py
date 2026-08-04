"""
全素材分类Excel修复脚本 - 按文章归组 + 精确页码
================================================
核心修复：
1. 不再每段单独一行，而是按"文章"单位归组
2. 页码基于PDF实际页数计算，不再 (index//25)+1
3. 原文内容 = 完整文章（标题+全部段落）
"""

import openpyxl
from docx import Document
from pypdf import PdfReader
from collections import OrderedDict
import re

# ============================================
# 1. 定义各书的信息
# ============================================
BOOKS = [
    {
        'name': '第一版',
        'docx_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第一版.docx',
        'pdf_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第一版.pdf',
    },
    {
        'name': '第二版',
        'docx_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第二版.docx',
        'pdf_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第二版.pdf',
    },
    {
        'name': '第三版',
        'docx_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第三版.docx',
        'pdf_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第三版.pdf',
    },
    {
        'name': '第四部',
        'docx_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第四部.docx',
        'pdf_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第四部.pdf',
    },
    {
        'name': '第五版',
        'docx_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第五版.docx',
        'pdf_path': 'F:/新建文件夹/65开窍5本/开窍开悟开智第五版.pdf',
    },
]


def get_pdf_page_count(pdf_path):
    """获取PDF实际页数"""
    try:
        reader = PdfReader(pdf_path)
        return len(reader.pages)
    except Exception as e:
        print(f'  [警告] PDF读取失败: {e}')
        return None


def is_title_paragraph(text, formatting_flags, book_name='第一版', prev_text=None, next_text=None, char_pos=0):
    """
    判断一段文本是否为"文章标题"
    
    formatting_flags: dict with keys:
      - font_name: str or None
      - font_size: float or None (pt)
      - is_bold: bool
    """
    text = text.strip()
    if not text:
        return False
    
    text_len = len(text)
    
    bold = formatting_flags.get('is_bold', False)
    font_name = formatting_flags.get('font_name', '')
    font_size = formatting_flags.get('font_size', 0)
    
    # === 统一排除规则 ===
    
    # 排除广告行
    ad_patterns = ['学习更多课程', '加v', '加微信', '19978448361', '公众号', '更多课程']
    for ap in ad_patterns:
        if ap in text:
            return False
    
    # 排除纯数字行（如 "66"）
    if re.match(r'^\d+$', text):
        return False
    
    # 排除极短无意义行（但允许SimHei字体的单字标题如"序""跋"，或加粗大号字的单字标题）
    if text_len <= 2 and not ((font_name == 'SimHei' and text in ('序', '跋')) or (bold and font_size >= 14)):
        return False
    
    # 排除以标点结尾的行（内容段落的特征）
    if text[-1] in '。！？；：」』）】…':
        return False
    
    # 排除以"了/的/吗/呢/吧/啊/嘛/哦/呀"结尾的行（口语内容行）
    if text_len > 5 and text[-1] in '了吗呢吧啊嘛哦呀的':
        return False
    
    # === 第三版特殊规则：问答格式 ===
    if book_name == '第三版':
        # 只识别加粗的Q&A编号项作为标题
        if bold and font_size >= 14 and re.match(r'^\d+[.、]', text):
            return True
        # 章节标题
        if '章' in text and text_len < 40:
            return True
        return False
    
    # === 第五版特殊规则 ===
    if book_name == '第五版':
        if bold and 4 <= text_len <= 50:
            return True
        if re.match(r'^第[一二三四五六七八九十\d]+[节部分]', text):
            return True
        return False
    
    # === 第二版特殊规则 ===
    if book_name == '第二版':
        if bold and font_name in ('SimHei', '黑体') and 1 <= text_len <= 45:
            return True
        if bold and font_size >= 14 and text_len < 45:
            return True
        if re.match(r'^第[一二三四五六七八九十\d]+[节部分篇章]', text):
            return True
        return False
    
    # === 第四部特殊规则 ===
    if book_name == '第四部':
        if bold and 4 <= text_len <= 45:
            return True
        return False
    
    # === 默认（第一版）规则 ===
    # 规则1: SimHei字体 + 任何长度（第一版标题的真正特征，不一定加粗）
    if font_name in ('SimHei', '黑体') and 1 <= text_len <= 45:
        return True
    
    # 规则2: 加粗 + 字号明显大于正文(>=14pt) + 短文本
    if bold and font_size >= 14 and 4 <= text_len <= 45:
        return True
    
    # 规则3: 加粗 + 短文本(<=30)
    if bold and 4 <= text_len <= 30:
        return True
    
    # 规则4: 无加粗 + 大号字体(>=20pt) + 短文本(章节标题如"第一部分")
    if not bold and font_size >= 20 and text_len < 20:
        return True
    
    # 规则5: 以"第X"开头的短行（章节标题）
    if re.match(r'^第[一二三四五六七八九十\d]+[部分]', text) and text_len < 20:
        return True
    
    # 规则6: 内容短 + 无格式信息的首段（书名）
    if not bold and font_name is None and font_size == 0 and text_len < 15 and char_pos == 0:
        return True


def extract_articles_from_docx(docx_path, book_name):
    """
    从docx中提取文章列表
    返回: [(title, full_content, start_para_idx, end_para_idx, start_char_pos, end_char_pos), ...]
    """
    doc = Document(docx_path)
    
    # 读取所有非空段落及其格式信息
    para_info = []  # [(text, formatting_flags, char_position)]
    char_pos = 0
    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            continue
        
        # 读取第一个run的格式
        flags = {'font_name': None, 'font_size': 0, 'is_bold': False}
        if p.runs:
            r = p.runs[0]
            flags['is_bold'] = r.font.bold or False
            flags['font_name'] = r.font.name
            if r.font.size:
                flags['font_size'] = r.font.size.pt
        
        para_info.append({
            'text': text,
            'flags': flags,
            'char_pos': char_pos,
            'char_len': len(text),
        })
        char_pos += len(text)
    
    total_chars = char_pos
    
    # 识别文章边界
    articles = []
    current_title = None
    current_title_idx = -1
    
    for i, info in enumerate(para_info):
        text = info['text']
        flags = info['flags']
        
        # 获取前后文
        prev_text = para_info[i-1]['text'] if i > 0 else None
        next_text = para_info[i+1]['text'] if i + 1 < len(para_info) else None
        
        is_title = is_title_paragraph(text, flags, book_name, prev_text, next_text, info['char_pos'])
        
        if is_title:
            if current_title is not None:
                # 结束上一篇文章
                prev_title_idx = current_title_idx
                # 收集该文章的所有段落
                art_paras = []
                for j in range(prev_title_idx, i):
                    art_paras.append(para_info[j]['text'])
                
                articles.append({
                    'title': current_title,
                    'start_para_idx': prev_title_idx,
                    'end_para_idx': i - 1,
                    'start_char': para_info[prev_title_idx]['char_pos'],
                    'end_char': para_info[i - 1]['char_pos'] + para_info[i - 1]['char_len'],
                    'paragraphs': art_paras,
                })
            
            current_title = text
            current_title_idx = i
    
    # 处理最后一篇文章
    if current_title is not None:
        art_paras = []
        for j in range(current_title_idx, len(para_info)):
            art_paras.append(para_info[j]['text'])
        
        articles.append({
            'title': current_title,
            'start_para_idx': current_title_idx,
            'end_para_idx': len(para_info) - 1,
            'start_char': para_info[current_title_idx]['char_pos'],
            'end_char': para_info[-1]['char_pos'] + para_info[-1]['char_len'],
            'paragraphs': art_paras,
        })
    
    # 计算每篇文章的全文（标题 + 所有内容段落）
    for art in articles:
        art['full_content'] = '\n'.join(art['paragraphs'])
    
    # 如果没有识别到任何标题，特殊处理：把整个文档当一篇文章
    if len(articles) == 0:
        all_texts = [p['text'] for p in para_info]
        articles.append({
            'title': '(全书)',
            'start_para_idx': 0,
            'end_para_idx': len(para_info) - 1,
            'start_char': 0,
            'end_char': total_chars,
            'full_content': '\n'.join(all_texts),
            'paragraphs': all_texts,
        })
    
    return articles, para_info, total_chars


def calculate_page_numbers(articles, total_chars, pdf_page_count):
    """
    基于PDF实际页数 + 字符位置计算每篇文章的页码
    """
    if not pdf_page_count or pdf_page_count <= 0:
        # 无PDF，使用更合理的默认估算（每页平均15个段落）
        return articles
    
    chars_per_page = total_chars / pdf_page_count
    
    for art in articles:
        start_page = max(1, int(art['start_char'] / chars_per_page) + 1)
        end_page = min(pdf_page_count, max(start_page, int(art['end_char'] / chars_per_page) + 1))
        art['start_page'] = start_page
        art['end_page'] = end_page
        if start_page == end_page:
            art['page_str'] = f'第{start_page}页'
        else:
            art['page_str'] = f'第{start_page}-{end_page}页'
    
    return articles


def build_excel_article_mapping(excel_path):
    """
    读取现有Excel，建立段落文本 → Excel行的映射
    返回: (wb, ws, sheet_names, row_data)
    """
    wb = openpyxl.load_workbook(excel_path)
    
    # 读取"全部素材"Sheet
    ws = wb['全部素材']
    
    # 找到表头行（第4行）
    headers = {}
    for col in range(1, ws.max_column + 1):
        val = ws.cell(4, col).value
        if val:
            headers[val.strip()] = col
    
    print(f'  表头: {headers}')
    
    # 读取所有数据行（从第5行开始）
    rows = []
    for row_idx in range(5, ws.max_row + 1):
        row_data = {}
        for col_name, col_idx in headers.items():
            val = ws.cell(row_idx, col_idx).value
            row_data[col_name] = str(val).strip() if val else ''
        if row_data.get('编号', '').isdigit():
            rows.append(row_data)
    
    print(f'  共读取 {len(rows)} 行数据')
    return wb, ws, headers, rows


def fix_excel(wb, ws, headers, rows, book_articles_mapping):
    """
    修复Excel: 按文章归组 + 更新原文内容 + 更新出处
    """
    # 找到列索引
    try:
        col_bianhao = headers['编号']
    except:
        col_bianhao = 1
    col_laiyuan = headers['来源']
    col_chuchu = headers['出处']
    col_neirong = headers['内容']
    col_yuanwen = headers['原文内容']
    col_fenlei = headers['主分类']
    col_suoyou = headers['所有分类']
    col_changdu = headers['长度']
    col_jinju = headers['金句']
    col_paibi = headers['排比句']
    
    # 为每本书构建段落文本→文章索引的映射
    book_para_to_article = {}
    for book_name, mapping in book_articles_mapping.items():
        para_to_article = {}
        articles = mapping['articles']
        for art_idx, art in enumerate(articles):
            for para_text in art['paragraphs']:
                para_to_article[para_text] = art_idx
        book_para_to_article[book_name] = para_to_article
    
    # 分组：按(书, 文章标题) 聚合行
    from collections import defaultdict
    article_groups = defaultdict(list)
    group_keys = {}  # key -> (book, title)
    
    for row in rows:
        book = row.get('来源', '')
        content = row.get('内容', '')
        
        # 找到该内容所属的文章
        if book in book_para_to_article:
            para_to_article = book_para_to_article[book]
            if content in para_to_article:
                art_idx = para_to_article[content]
                art = book_articles_mapping[book]['articles'][art_idx]
                group_key = (book, art['title'])
                article_groups[group_key].append(row)
                group_keys[book + '|' + content] = group_key
                continue
        
        # 没匹配到 → 单独成行（不归组）
        group_key = (book, '__SINGLE__' + content[:30])
        article_groups[group_key].append(row)
    
    print(f'\n  归组后共有 {len(article_groups)} 组')
    
    # ========== 重建Excel ==========
    # 清除原数据（从第5行开始）
    for row_idx in range(5, ws.max_row + 1):
        for col_idx in range(1, ws.max_column + 1):
            ws.cell(row_idx, col_idx).value = None
    
    # 重新写入
    new_row = 5
    written_count = 0
    single_count = 0
    
    for group_key, group_rows in article_groups.items():
        book, title_or_key = group_key
        is_single = title_or_key.startswith('__SINGLE__')
        
        if is_single:
            # 单行（未归组段落）
            row = group_rows[0]
            ws.cell(new_row, col_bianhao).value = written_count + 1
            ws.cell(new_row, col_laiyuan).value = row.get('来源', '')
            ws.cell(new_row, col_fenlei).value = row.get('主分类', '')
            
            # 出处：使用精确页码
            content = row.get('内容', '')
            book_name = row.get('来源', '')
            if book_name in book_articles_mapping:
                # 找对应文章
                found = False
                for art in book_articles_mapping[book_name]['articles']:
                    if content in art['paragraphs']:
                        page_str = art.get('page_str', '第1页')
                        ws.cell(new_row, col_chuchu).value = f'《开窍开悟开智{book_name}》 {page_str}'
                        found = True
                        break
                if not found:
                    # 计算大致页码
                    para_idx = -1
                    chars_before = 0
                    for pi, art in enumerate(book_articles_mapping[book_name]['articles']):
                        for pp in art['paragraphs']:
                            if pp == content:
                                para_idx = pi
                                break
                            chars_before += len(pp)
                        if para_idx >= 0:
                            break
                    total_chars = book_articles_mapping[book_name]['total_chars']
                    pdf_pages = book_articles_mapping[book_name]['pdf_pages']
                    if pdf_pages:
                        cpp = total_chars / pdf_pages
                        page = max(1, int(chars_before / cpp) + 1) if cpp > 0 else 1
                        ws.cell(new_row, col_chuchu).value = f'《开窍开悟开智{book_name}》 第{page}页'
                    else:
                        ws.cell(new_row, col_chuchu).value = f'《开窍开悟开智{book_name}》 第1页'
            else:
                ws.cell(new_row, col_chuchu).value = row.get('出处', '')
            
            ws.cell(new_row, col_neirong).value = content
            ws.cell(new_row, col_yuanwen).value = content
            ws.cell(new_row, col_changdu).value = row.get('长度', '')
            ws.cell(new_row, col_jinju).value = row.get('金句', '')
            ws.cell(new_row, col_paibi).value = row.get('排比句', '')
            ws.cell(new_row, col_suoyou).value = row.get('所有分类', '')
            
            new_row += 1
            written_count += 1
            single_count += 1
        else:
            # 文章归组：合并多行为一行
            book_name = book
            
            # 找文章对象获取完整信息
            full_content = ''
            page_str = '第1页'
            for art in book_articles_mapping[book_name]['articles']:
                if art['title'] == title_or_key:
                    full_content = art['full_content']
                    page_str = art.get('page_str', '第1页')
                    break
            
            if not full_content:
                # fallback: 合并所有行的原文
                full_content = '\n'.join([r.get('原文内容', r.get('内容', '')) for r in group_rows])
            
            # 合并分类：取第一行的主分类，所有行的所有分类合并去重
            first_row = group_rows[0]
            main_category = first_row.get('主分类', '')
            
            all_categories = set()
            for r in group_rows:
                cats = r.get('所有分类', '').split(',')
                for c in cats:
                    c = c.strip()
                    if c:
                        all_categories.add(c)
            
            all_cats_str = ','.join(sorted(all_categories))
            
            # 判断是否金句/排比
            has_jinju = any(r.get('金句', '') == '⭐' for r in group_rows)
            has_paibi = any(r.get('排比句', '') == '📐' for r in group_rows)
            
            ws.cell(new_row, col_bianhao).value = written_count + 1
            ws.cell(new_row, col_laiyuan).value = book_name
            ws.cell(new_row, col_fenlei).value = main_category
            ws.cell(new_row, col_chuchu).value = f'《开窍开悟开智{book_name}》 {page_str}'
            
            # 内容：显示标题
            first_para = full_content.split('\n')[0] if '\n' in full_content else full_content
            ws.cell(new_row, col_neirong).value = first_para[:100]
            
            # 原文内容：完整文章
            ws.cell(new_row, col_yuanwen).value = full_content
            
            # 长度：取最长段的长度
            max_len = max((r.get('长度', '0') for r in group_rows), key=lambda x: int(x) if x.isdigit() else 0)
            ws.cell(new_row, col_changdu).value = max_len
            
            ws.cell(new_row, col_jinju).value = '⭐' if has_jinju else ''
            ws.cell(new_row, col_paibi).value = '📐' if has_paibi else ''
            ws.cell(new_row, col_suoyou).value = all_cats_str
            
            new_row += 1
            written_count += 1
    
    print(f'  总计写入 {written_count} 行（其中 {single_count} 行未归组）')
    return written_count


def update_sub_sheets(wb, book_articles_mapping):
    """更新各分类子Sheet"""
    source_sheet = wb['全部素材']
    
    # 读取所有数据行
    all_rows = []
    for row_idx in range(5, source_sheet.max_row + 1):
        row_data = {}
        for col in range(1, source_sheet.max_column + 1):
            val = source_sheet.cell(row_idx, col).value
            row_data[col] = str(val).strip() if val else ''
        if row_data.get(1, '').isdigit():
            all_rows.append(row_data)
    
    # 分类子Sheet列表
    category_sheets = ['人性真相', '认知升级', '职场生存', '社交关系', '搞钱认知',
                       '情感心理', '自我成长', '心态情绪', '社交话术', '思维模型']
    
    for sheet_name in category_sheets:
        if sheet_name not in wb.sheetnames:
            continue
        ws = wb[sheet_name]
        
        # 清除旧数据（从第5行开始）
        for row_idx in range(5, ws.max_row + 1):
            for col_idx in range(1, ws.max_column + 1):
                ws.cell(row_idx, col_idx).value = None
        
        # 写入新数据
        new_row = 5
        for row_data in all_rows:
            main_cat = row_data.get(3, '')
            all_cats = row_data.get(10, '')
            if sheet_name == main_cat or sheet_name in all_cats:
                for col_idx in range(1, 11):
                    ws.cell(new_row, col_idx).value = row_data.get(col_idx, '')
                new_row += 1
        
        print(f'  Sheet "{sheet_name}": {new_row - 5} 行')


def main():
    print('=' * 60)
    print(' 开窍开悟开智 - 全素材分类Excel修复')
    print(' 按文章归组 + 精确页码')
    print('=' * 60)
    
    # ========== 阶段1: 解析各本书 ==========
    print('\n【阶段1】解析各本书的结构...')
    book_articles_mapping = {}
    
    for book in BOOKS:
        name = book['name']
        print(f'\n  📖 {name}:')
        print(f'     docx: {book["docx_path"]}')
        
        articles, para_info, total_chars = extract_articles_from_docx(
            book['docx_path'], name
        )
        
        # 获取PDF页数
        pdf_pages = get_pdf_page_count(book['pdf_path'])
        print(f'     PDF: {pdf_pages}页' if pdf_pages else '     PDF: 未读取')
        print(f'     总字符: {total_chars}')
        
        # 计算精确页码
        articles = calculate_page_numbers(articles, total_chars, pdf_pages)
        
        book_articles_mapping[name] = {
            'articles': articles,
            'total_chars': total_chars,
            'pdf_pages': pdf_pages,
        }
        
        print(f'     识别到 {len(articles)} 篇文章')
        # 显示前5篇做验证
        for j, art in enumerate(articles[:8]):
            pg = art.get('page_str', '第?页')
            title_preview = art['title'][:50]
            para_count = len(art['paragraphs'])
            print(f'       #{j+1} {pg} | [{para_count}段] {title_preview}')
        if len(articles) > 8:
            print(f'       ... 共 {len(articles)} 篇')
    
    # ========== 阶段2: 读取现有Excel ==========
    print('\n【阶段2】读取现有Excel...')
    excel_path = 'C:/Users/lenovo/WorkBuddy/自媒体/开窍开悟开智_全素材分类_带出处.xlsx'
    wb, ws, headers, rows = build_excel_article_mapping(excel_path)
    
    # ========== 阶段3: 重建数据 ==========
    print('\n【阶段3】重建数据（按文章归组 + 精确页码）...')
    written = fix_excel(wb, ws, headers, rows, book_articles_mapping)
    
    # ========== 阶段4: 更新分类子Sheet ==========
    print('\n【阶段4】更新分类子Sheet...')
    update_sub_sheets(wb, book_articles_mapping)
    
    # ========== 阶段5: 保存 ==========
    output_path = 'C:/Users/lenovo/WorkBuddy/自媒体/开窍开悟开智_全素材分类_带出处_修复版.xlsx'
    print(f'\n【阶段5】保存到: {output_path}')
    wb.save(output_path)
    
    print(f'\n{"=" * 60}')
    print(f' ✅ 完成! 共 {written} 条文章级记录')
    print(f'    保存至: {output_path}')
    print(f'{"=" * 60}')


if __name__ == '__main__':
    main()
