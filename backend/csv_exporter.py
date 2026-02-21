import sqlite3
import os
import re
import db_manager
import pandas as pd

DB_FILE = "course.db"

def format_weeks_for_csv(weeks_str):
    """
    处理周数的多种格式,压缩为导入WakeUp课程表的标准格式
    """
    # 处理形如1,2,3,4,5的连续匹配
    if not weeks_str:
        return "无"
    nums = sorted(list(set([int(x) for x in weeks_str.split(',') if x.strip().isdigit()])))
    if not nums:
        return "无"
    groups = []
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j+1] - nums[j] == 1:
            j += 1
        if j > i:
            groups.append(f"{nums[i]}-{nums[j]}")
            i = j + 1
            continue
    
        # 处理形如3,5,7的单双连续匹配
        j = i
        while j + 1 < len(nums) and nums[j+1] - nums[j] == 2:
            j += 1
        if j > i:
            suffix = "单" if nums[i] % 2 != 0 else "双"
            groups.append(f"{nums[i]}-{nums[j]}{suffix}")
            i = j + 1
            continue
    
        # 都不满足就直接加入
        groups.append(str(nums[i]))
        i += 1
    
    return  "、".join(groups)
    
def group_course_periods(courses):
    """
    将同一天、同一门课、同地点的连续节次合并。
    例如 period 1 和 period 2 合并为 start 1, end 2。
    """
    # 先按特征排序，确保同类的课挨在一起且节次递增
    sorted_courses = sorted(courses, key=lambda x: (x['name'], x['day'], x['weeks'], x['location'], x['period']))
    
    grouped = []
    if not sorted_courses:
        return grouped
        
    current = dict(sorted_courses[0])
    current['start_period'] = current['period']
    current['end_period'] = current['period']
    
    for c in sorted_courses[1:]:
        # 判断是否为同一节课的连续节次
        if (c['name'] == current['name'] and 
            c['day'] == current['day'] and 
            c['weeks'] == current['weeks'] and 
            c['location'] == current['location'] and 
            c['period'] == current['end_period'] + 1):
            current['end_period'] = c['period']
        else:
            grouped.append(current)
            current = dict(c)
            current['start_period'] = current['period']
            current['end_period'] = current['period']
        
    grouped.append(current)
    return grouped

class CSVExporter:
    def __init__(self, username):
        self.username = username
        self.export_dir = "exports"
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)
    
        conn = db_manager.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM courses WHERE username = ?", (username,))
        self.raw_courses = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
    def to_csv(self):
        """
        导出符合特定 APP 导入格式的 CSV
        列名: 课程名称, 星期, 开始节数, 结束节数, 老师, 地点, 周数
        """ 
        if not self.raw_courses:
            return None
        
        grouped_courses = group_course_periods(self.raw_courses)
        csv_data = []
        for c in grouped_courses:
            location = c['location'].strip() if c['location'] else "无"
            
            csv_data.append({
                "课程名称": c['name'],
                "星期": c['day'],
                "开始节数": c['start_period'],
                "结束节数": c['end_period'],
                "老师": "无",
                "地点": location,
                "周数": format_weeks_for_csv(c['weeks'])
            })
        df = pd.DataFrame(csv_data)
        columns_order = ["课程名称", "星期", "开始节数", "结束节数", "老师", "地点", "周数"]
        df = df[columns_order]
        file_path = os.path.join(self.export_dir, f"{self.username}_schedule.csv")
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
        return file_path
    