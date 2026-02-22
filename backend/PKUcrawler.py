from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import re
import time
import db_manager

# 节次映射表
PERIOD_MAP = {
    "第一节": 1, "第二节": 2, "第三节": 3, "第四节": 4,
    "第五节": 5, "第六节": 6, "第七节": 7, "第八节": 8,
    "第九节": 9, "第十节": 10, "第十一节": 11, "第十二节": 12
}

# 处理“每周”，“单周”这样的数据
def expand_weeks(week_text, total_weeks=16):
    """
    将 '每周', '单周', '1-8周' 等文本转换为逗号分隔的数字字符串
    例如: "1-4周" -> "1,2,3,4"
          "单周" -> "1,3,5,7,9,11,13,15"
    """
    week_list = []
    range_match = re.search(r'(\d+)-(\d+)', week_text)
    
    start = 1
    end = total_weeks
    
    if range_match:
        start = int(range_match.group(1))
        end = int(range_match.group(2))
        
    if "单周" in week_text:
        current_start = start if start % 2 == 0 else start + 1
        week_list = list(range(current_start, end + 1, 2))
        
    elif "双周" in week_text:
        current_start = start if start % 2 == 0 else start + 1
        week_list = list(range(current_start, end + 1, 2))
        
    else:
        week_list = list(range(start, end + 1))
        
    return ",".join(map(str, week_list))

# 计算学期总周数
def calculate_max_week(courses):
    """根据课程周次推断学期总周数"""
    max_week = 16 # 默认值
    for c in courses:
        w_str = c.get('weeks', '')
        nums = re.findall(r'\d+', w_str)
        if nums:
            local_max = max(map(int, nums))
            if local_max > max_week:
                max_week = local_max
    return min(max_week, 25)

# 课表解析函数
def parse_schedule_html(html_content, total_weeks):
    """
    解析课表 HTML,返回课程字典列表
    """
    
    soup = BeautifulSoup(html_content, "lxml")
    courses = []
    rows = soup.select("tr.course-even, tr.course-odd")
    # 遍历每一行
    for row in rows:
        if "course-header" in row.get("class", []):
            continue
        
        # 通过第一列拿到现在是第几节
        period_col = row.find("td")
        if not period_col:
            continue
        period_name = period_col.get_text(strip=True)
        if len(period_name) > 10:
            continue
        period_num = PERIOD_MAP.get(period_name, 0)
        
        # 遍历这一行的每一列
        cols = row.find_all("td")[1:]
        for day_index, col in enumerate(cols):
            span = col.find("span")
            if not span:
                continue
            cell_txt = span.get_text(separator="\n", strip=True)
            if not cell_txt:
                continue
            
            # 解析课程详细信息
            lines = cell_txt.split("\n")
            
            raw_week_text = ""
            location = ""
            exam_time = ""
            
            for line in lines[1:]:
                line = line.strip()
                if line.startswith("(") and line.endswith(")") and "备注" not in line:
                    location = line[1:-1]
                elif "周" in line:
                    clean_line = re.sub(r'[\(\（]备注：.*?[\)\）]', '', line)
                    raw_week_text = clean_line.strip()
                elif "考试时间" in line:
                    exam_time = line.replace("考试时间：", "").replace("；", "")
            processed_weeks = expand_weeks(raw_week_text, total_weeks=total_weeks)
            
            course_info = {
                "name": lines[0].strip(),
                "location": location,
                "weeks": processed_weeks,
                "exam_time": exam_time,
                "day": day_index + 1,
                "period": period_num,
            }
            courses.append(course_info)
    return courses

# 爬虫类
class PKUCrawler:
    def __init__(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        self.service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=self.service, options=options)
        
    def login(self, username, password):
        login_url = "https://elective.pku.edu.cn/elective2008/" 
        self.driver.get(login_url)

        wait = WebDriverWait(self.driver, 10)
        # 寻找账号框并输入
        user_input = wait.until(EC.presence_of_element_located((By.ID, "user_name")))
        user_input.clear()
        user_input.send_keys(username)

        # 寻找密码框并输入
        time.sleep(1)
        pwd_input = self.driver.find_element(By.ID, "password")
        pwd_input.clear()
        pwd_input.send_keys(password)

        # 寻找登录按钮并点击
        time.sleep(1)
        login_btn = self.driver.find_element(By.ID, "logon_button")
        login_btn.click()
        
    def get_schedule(self, pku_weeks=16):
        wait = WebDriverWait(self.driver, 10)
        try:
            try:
                modal = WebDriverWait(self.driver, 1).until(
                    EC.presence_of_element_located((By.ID, "div"))
                )
                
                if modal.is_displayed():
                    major_btn = self.driver.find_element(By.ID, "div1")
                    self.driver.execute_script("arguments[0].click();", major_btn)
                    time.sleep(1)
            except Exception:
                pass
            
            results_link = wait.until(EC.presence_of_element_located((By.PARTIAL_LINK_TEXT, "选课结果")))
            self.driver.execute_script("arguments[0].click();", results_link)
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "tr.course-even")))
            
            page_source = self.driver.page_source
            courses = parse_schedule_html(page_source, total_weeks=pku_weeks)
            
            return courses

        except Exception as e:
            print(f"抓取失败: {e}")
            return []
    
    def close(self):
        self.driver.quit()

    
"""    
爬取出来的结果示例：
    {'name': '算法设计与分析',
    'location': '二教109',
    'weeks': '每周',
    'exam_time':'20260615上午',
    'day': 1,
    'period': '3'}
    {'name': '操作系统',
    'location': '二教411',
    'weeks': '每周',
    'exam_time': '20260616上午',
    'day': 2,
    'period': '3'}
"""