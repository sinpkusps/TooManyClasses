from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Alignment, Font
from openpyxl.utils import get_column_letter
import sqlite3
import os
import random
import db_manager

DB_FILE = "courses.db"
WEEKLY_TEMPLATE_FILE = "templates/Weekly_Schedule_Template.xlsx"
SEMESTER_TEMPLATE_FILE = "templates/Schedule_Template.xlsx"

COLORS = [
    "FFB3BA", "FFDFBA", "FFFFBA", "BAFFC9", "BAE1FF", 
    "D0B0FF", "FFD1DC", "E2F0CB", "CBAACB", "FFB7B2",
    "B5EAD7", "E0BBE4", "FFDAC1", "C7CEEA", "F3B0C3",
    "AEC6CF", "F49AC2", "CB99C9", "FDFD96", "FF6961",
    "77DD77", "84B6F4", "FDCAE1", "B39EB5", "F5C85D",
    "DEA5A4", "B19CD9", "779ECB", "03C03C", "E6E6FA"
]

def fetch_courses(username):
    conn = db_manager.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM courses WHERE username = ?", (username,))
    courses = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return courses

def format_weeks_text(weeks_str):
    """将周次格式化,如1-4周、1-7周（单周）"""
    if not weeks_str: return "无"
    nums = sorted(list(set([int(x) for x in str(weeks_str).split(',') if x.strip().isdigit()])))
    groups = []
    i = 0
    while i < len(nums):
        j = i
        # 尝试匹配连续递增
        while j + 1 < len(nums) and nums[j + 1] - nums[j] == 1:
            j += 1
        if j > i:
            groups.append(f"{nums[i]} - {nums[j]}周")
            i = j + 1
            continue
        
        # 尝试匹配单双周递增
        j = i
        while j + 1 < len(nums) and nums[j+1] - nums[j] == 2:
            j += 1
        if j > i:
            suffix = "（单周）" if nums[i] % 2 != 0 else "（双周）"
            groups.append(f"{nums[i]}-{nums[j]}周{suffix}")
            i = j + 1
            continue
        
        # 孤立的单独周次
        groups.append(f"{nums[i]}周")
        i += 1
    return "、".join(groups)
        
def generate_weekly_excel(username, max_weeks=16):
    """
    基于模板生成分周次的Excel课表

    Args:
        username (str): 用户名
        max_weeks (int, optional): 课程周数,默认为16
    """
    # 每次生成文件之前打乱颜色列表并重置映射字典，保证每次生成文件的颜色组合都是新的
    random.shuffle(COLORS) 
    course_color_map = {} 
    color_index = 0
    
    def get_course_color(course_name):
        nonlocal color_index
        if course_name not in course_color_map:
            color_hex = COLORS[color_index % len(COLORS)]
            course_color_map[course_name] = color_hex
            color_index += 1
        else:
            color_hex = course_color_map[course_name]
        return PatternFill(start_color=color_hex, end_color=color_hex, fill_type="solid")
    
    
    courses = fetch_courses(username)
    schedule = {w: {d: {p: [] for p in range(1, 13)} for d in range(1, 8)} for w in range(1, max_weeks + 1)}
    # 解析课程位于的周次、周几、哪一节课
    for c in courses:
        weeks_list = [int(w) for w in c['weeks'].split(',') if w.strip().isdigit()]
        day = int(c['day'])
        period = int(c['period'])
        for w in weeks_list:
            if 1 <= w <= max_weeks:
                schedule[w][day][period].append(c)
    
    # 打开模板文件
    wb = load_workbook(WEEKLY_TEMPLATE_FILE)
    template_sheet = wb.activeSEMESTER_TEMPLATE_FILE = ""
    template_sheet.title = "Template"
    
    # 设置通用样式
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    course_font = Font(name="宋体", size=11, bold = False, color="333333")

    # 开始逐周生成课表
    for week in range(1, max_weeks + 1):
        ws = wb.copy_worksheet(template_sheet)
        ws.title = f"第{week}周"
        for day in range(1, 8):
            for period in range(1, 13):       
                #计算行列坐标
                r_start = 2 + (period - 1) * 3
                r_end = r_start + 2
                
                c_left = 2 + (day - 1) * 2
                c_right = c_left + 1
                courses_in_slot = schedule[week][day][period]
                
                # 情况1：没课
                if len(courses_in_slot) == 0:
                    for r in range(r_start, r_end + 1):
                        ws.merge_cells(start_row=r, start_column=c_left, end_row=r, end_column=c_right)
                        
                # 情况2：一节课
                elif len(courses_in_slot) == 1:
                    c = courses_in_slot[0]
                    fill_color = get_course_color(c['name'])
                    row_content = [
                        c['name'],
                        c['location'] if c['location'] else "未知",
                        f"考试时间：{c['exam_time']}" if c.get('exam_time') else "考核方式:堂考、论文或统一时间考试"
                    ]

                    # 第一行填名字,第二行填地点,第三行填考试时间
                    for r_offset in range(3):
                        current_row = r_start + r_offset
                        ws.merge_cells(start_row=current_row, start_column=c_left, end_row=current_row, end_column=c_right)
                        cell = ws.cell(row=current_row, column=c_left)
                        cell.value = row_content[r_offset]
                        cell.alignment = center_align
                        cell.font = course_font
                        cell.fill = fill_color
                            
                    
                # 情况3：两门课
                elif len(courses_in_slot) == 2:
                    c1 = courses_in_slot[0]
                    c2 = courses_in_slot[1]
                    fill_color_1 = get_course_color(c1['name'])
                    fill_color_2 = get_course_color(c2['name'])
                    contents_c1 = [
                        c1['name'],
                        c1['location'] if c1['location'] else "未知",
                        f"考试时间:{c1['exam_time']}" if c1.get('exam_time') else "考核方式:堂考、论文或统一时间考试"
                    ]
                    
                    contents_c2 = [
                        c2['name'],
                        c2['location'] if c2['location'] else "未知",
                        f"考试时间:{c2['exam_time']}" if c2.get('exam_time') else "考核方式:堂考、论文或统一时间考试"
                    ]
                    
                    # 分别填左右两边的格子
                    # 左边的
                    for r_offset in range(3):
                        current_row = r_start + r_offset
                        # 填左侧课
                        cell_left = ws.cell(row=current_row, column=c_left)
                        cell_left.value = contents_c1[r_offset]
                        cell_left.alignment = center_align
                        cell_left.font = course_font
                        cell_left.fill = fill_color_1
                        
                        # 填右侧课
                        cell_right = ws.cell(row=current_row, column=c_right)
                        cell_right.value = contents_c2[r_offset]
                        cell_right.alignment = center_align
                        cell_right.font = course_font
                        cell_right.fill = fill_color_2
                    
    wb.remove(template_sheet)
    export_dir = "exports"
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
        
    output_filename = os.path.join(export_dir, f"{username}_Weekly_Schedule.xlsx")
    wb.save(output_filename)
    
def generate_semester_excel(username):
    """生成完整的学期列表

    Args:
        username (str): 用户名，用于命名导出的文件
    """
    random.shuffle(COLORS) 
    course_color_map = {} 
    color_index = 0
    
    def get_course_color(course_name):
        nonlocal color_index
        if course_name not in course_color_map:
            color_hex = COLORS[color_index % len(COLORS)]
            course_color_map[course_name] = color_hex
            color_index += 1
        else:
            color_hex = course_color_map[course_name]
        return PatternFill(start_color=color_hex, end_color=color_hex, fill_type="solid")
    
    courses = fetch_courses(username)
    
    # 对不同时间段的课程进行去重与合并
    unique_courses = {}
    for c in courses:
        key = (c['name'], int(c['day']), int(c['period']), c.get('source', 'PKU'))
        if key not in unique_courses:
            unique_courses[key] = {
                'name': c['name'],
                'day': int(c['day']),
                'period': int(c['period']),
                'source': c.get('source', 'PKU'),
                'location_set': set([c['location']]) if c['location'] else set(),
                'weeks_set': set([int(w) for w in str(c['weeks']).split(',') if w.strip().isdigit()]),
                'exam_time': c.get('exam_time', '')
            }
        else:
            if c.get('weeks'):
                unique_courses[key]['weeks_set'].update([int(w) for w in str(c['weeks']).split(',') if w.strip().isdigit()])
            if c.get('location'):
                unique_courses[key]['location_set'].add(c['location'])
            if c.get('exam_time') and not unique_courses[key]['exam_time']:
                unique_courses[key]['exam_time'] = c['exam_time']
    
    # 解析课程列表            
    schedule = {d: {p: [] for p in range(1, 13)} for d in range(1, 8)}
    for key, data in unique_courses.items():
        day = data['day']
        period = data['period']
        weeks_str = ",".join(map(str, sorted(list(data['weeks_set']))))
        locations_str = " / ".join(filter(None, data['location_set']))
        schedule[day][period].append({
            'name': data['name'],
            'location': locations_str,
            'weeks': weeks_str,
            'exam_time': data['exam_time'],
            'source': data['source']
        })
        
    # 同一时间段大于等于4门课时需要将课程按照PKU和BJMU进行聚合
    for day in range(1, 8):
        for period in range(1, 13):
            if len(schedule[day][period]) >= 4:
                slot_courses = schedule[day][period]
                pku_courses = [c for c in slot_courses if c.get('source', 'PKU') == 'PKU']
                bjmu_courses = [c for c in slot_courses if c.get('source', 'PKU') == 'BJMU']

                super_courses = []
                for group, source in [(pku_courses, 'PKU'), (bjmu_courses, 'BJMU')]:
                    if not group: continue
                    names = "、".join(list(dict.fromkeys(c['name'] for c in group)))
                    all_weeks = set()
                    for c in group:
                        if c.get('weeks'):
                            all_weeks.update([int(w) for w in str(c['weeks']).split(',') if w.strip().isdigit()])
                    merged_weeks_str = ",".join(map(str, sorted(list(all_weeks))))

                    super_courses.append({
                        'name': names,
                        'location': '多个地点',
                        'weeks': merged_weeks_str,
                        'exam_time': '请以实际情况为准',
                        'source': source
                    })
                schedule[day][period] = super_courses
                
    # 渲染Excel文件
    wb = load_workbook(SEMESTER_TEMPLATE_FILE)
    ws = wb.active
    ws.title = "学期总课程表"
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    course_font = Font(name="宋体", size=11, bold=False, color="333333")
    
    def render_course(ws, course, r_start, c_start, c_end):
        """将单个课程内容填入指定的区域"""
        fill_color = get_course_color(course['name'])
        # 准备需要填入的文本
        weeks_txt = format_weeks_text(course.get('weeks', ''))
        location = course['location'] if course['location'] else "未知"
        
        if course.get('exam_time') == '请以实际情况为准':
            exam_txt = "考试时间:请以实际情况为准"
        elif course.get('exam_time'):
            exam_txt = f"考试时间:{course['exam_time']}"
        else:
            exam_txt = "考核方式:堂考、论文或统一时间考试"
        
        row_content = [
            course['name'], # 课程名
            location, # 地点
            weeks_txt, # 周次
            exam_txt, # 考试时间
        ]
        
        # 依次填入内容
        for r_offset in range(4):
            current_row = r_start + r_offset
            ws.merge_cells(start_row=current_row, start_column=c_start, end_row=current_row, end_column=c_end)
            cell = ws.cell(row=current_row, column=c_start)
            cell.value = row_content[r_offset]
            cell.alignment = center_align
            cell.font = course_font
            cell.fill = fill_color
            
    
    # 开始遍历每一天进行填写
    for day in range(1, 8):
        c_start = 2 + (day - 1) * 6
        
        # 检查是否在同一时间段有3门课，如果有需要对列进行加宽处理
        has_3_courses = any(len(schedule[day][p]) == 3 for p in range(1, 13))
        if has_3_courses:
            for col_offset in range(6):
                col_letter = get_column_letter(c_start + col_offset)
                ws.column_dimensions[col_letter].width = 12.09
                
        for period in range(1, 13):
            slot_courses = schedule[day][period]
            r_start = 2 + (period - 1) * 4
            pku_list = [c for c in slot_courses if c.get('source', 'PKU') == 'PKU']
            bjmu_list = [c for c in slot_courses if c.get('source', 'PKU') == 'BJMU']       
            # 如果三门课里面有1门北大和2门北医，就把北大课放中间
            if len(slot_courses) == 3 and len(pku_list) == 1 and len(bjmu_list) == 2:
                # 顺序：北医 -> 北大 -> 北医
                sorted_courses = [bjmu_list[0], pku_list[0], bjmu_list[1]]
            else:
                # 默认排序：北大在左，北医在右
                sorted_courses = pku_list + bjmu_list
            
            # 分类讨论对课程进行填充    
            if len(sorted_courses) == 0:
                for r_offset in range(4):
                    current_r = r_start + r_offset
                    ws.merge_cells(start_row=current_r, start_column=c_start, end_row=current_r, end_column=c_start+5)
            
            elif len(sorted_courses) == 1:
                render_course(ws, sorted_courses[0], r_start, c_start, c_start+5)
            
            elif len(sorted_courses) == 2:
                render_course(ws, sorted_courses[0], r_start, c_start, c_start+2)
                render_course(ws, sorted_courses[1], r_start, c_start+3, c_start+5)
            
            elif len(sorted_courses) == 3:
                render_course(ws, sorted_courses[0], r_start, c_start, c_start+1)
                render_course(ws, sorted_courses[1], r_start, c_start+2, c_start+3)
                render_course(ws, sorted_courses[2], r_start, c_start+4, c_start+5)
    
    export_dir = "exports"
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
        
    output_filename = os.path.join(export_dir, f"{username}_Semester_Schedule.xlsx")
    wb.save(output_filename)
                    
                    
