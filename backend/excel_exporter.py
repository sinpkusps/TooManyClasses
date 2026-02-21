from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Alignment, Font
from openpyxl.utils import get_column_letter
import sqlite3
import os
import random
import db_manager

DB_FILE = "courses.db"
TEMPLATE_FILE = "templates/Weekly_Schedule_Template.xlsx"

PASTEL_COLORS = [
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

def generate_weekly_excel(username, max_weeks=16):
    """
    基于模板生成分周次的Excel课表

    Args:
        username (str): 用户名
        max_weeks (int, optional): 课程周数,默认为16
    """
    # 每次生成文件之前打乱颜色列表并重置映射字典，保证每次生成文件的颜色组合都是新的
    random.shuffle(PASTEL_COLORS) 
    course_color_map = {} 
    color_index = 0
    
    def get_course_color(course_name):
        nonlocal color_index
        if course_name not in course_color_map:
            color_hex = PASTEL_COLORS[color_index % len(PASTEL_COLORS)]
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
    wb = load_workbook(TEMPLATE_FILE)
    template_sheet = wb.active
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
    
if __name__ == "__main__":
    generate_weekly_excel("2310307218", max_weeks=16)
                    
                    
