from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import re
import db_manager

from bs4 import BeautifulSoup
import re

def parse_bjmu_weeks(week_str_list):
    """
    解析北医复杂的周次字符串列表，返回包含周次整数的集合。
    
    Args:
        week_str_list: 类似 ["1-8周", "10周(双)"] 的列表
        
    Returns:
        set: {1, 2, 3, 4, ..., 8, 10}
    """
    weeks = set()
    for part in week_str_list:
        part = part.strip()
        if not part:
            continue

        # 检查单双周标记
        is_even = "(双)" in part or "双周" in part
        is_odd = "(单)" in part or "单周" in part
        
        # 提取数字
        range_match = re.search(r'(\d+)-(\d+)', part)
        single_match = re.search(r'(\d+)', part)

        if range_match:
            start, end = int(range_match.group(1)), int(range_match.group(2))
            for w in range(start, end + 1):
                if is_even and w % 2 != 0:
                    continue
                if is_odd and w % 2 == 0:
                    continue
                weeks.add(w)
        elif single_match:
            w = int(single_match.group(1))
            if is_even and w % 2 != 0:
                pass
            elif is_odd and w % 2 == 0:
                pass
            else:
                weeks.add(w)                
    return weeks


def parse_schedule_html(html_content):
    """
    解析北医课表 HTML,返回课程字典列表。
    会自动合并同一时间段内、同一门课但因老师不同而分散的条目。
    
    Args:
        html_content: 网页 HTML 源码
        
    Returns:
        list[dict]: 适配 db_manager 的课程列表
    """
    if not html_content:
        return []
        
    soup = BeautifulSoup(html_content, "lxml")
    
    # 使用字典进行去重和合并
    merged_courses = {}
    
    # 找到所有承载课程数据的单元格
    tds = soup.find_all('td', attrs={'data-role': 'item'})
    
    for td in tds:
        day_str = td.get('data-week')
        begin_unit_str = td.get('data-begin-unit')
        end_unit_str = td.get('data-end-unit')
        if not (day_str and begin_unit_str and end_unit_str):
            continue
        day = int(day_str)
        begin_unit = int(begin_unit_str)
        end_unit = int(end_unit_str)
        
        items = td.find_all('div', class_='mtt_arrange_item')
        
        for item in items:
            # --- 提取课程名 ---
            kcmc_div = item.find('div', class_='mtt_item_kcmc')
            if not kcmc_div:
                continue
                
            # 获取直接子节点的文本
            course_name = "".join([str(c) for c in kcmc_div.contents if c.name != 'div']).strip()
            
            # --- 提取地点和周次 ---
            room_div = item.find('div', class_='mtt_item_room')
            if not room_div:
                continue
            
            info_text = room_div.get_text(strip=True)
            info_parts = info_text.split(',')
            
            week_part_strs = []
            location = ""
            # 倒序查找，通常地点在最后
            if len(info_parts) > 0:
                # 按照北医格式，最后一段通常是地点，或者"无"
                loc_candidate = info_parts[-1].strip()
                # 如果不是 "第x节"，也不是 "星期x"，那大概率就是地点
                if "节" not in loc_candidate and "星期" not in loc_candidate:
                    location = loc_candidate
                    if location == "无":
                        location = ""
                
            # 提取周次部分：所有不包含 "星期" 且不包含 "节" 且不是地点的部分
            for part in info_parts:
                if "周" in part and "星期" not in part:
                    week_part_strs.append(part)
                    
            current_weeks = parse_bjmu_weeks(week_part_strs)

            # --- 合并 ---
            # 将该块数据按节次展开，并存入 merged_courses
            for period in range(begin_unit, end_unit + 1):
                key = (course_name, day, period)
                
                if key not in merged_courses:
                    merged_courses[key] = {
                        'weeks': set(),
                        'locations': set()
                    }
                
                # 合并周次
                merged_courses[key]['weeks'].update(current_weeks)
                # 合并地点
                if location:
                    merged_courses[key]['locations'].add(location)

    # 将合并后的字典转换为列表
    final_course_list = []
    
    for (name, day, period), data in merged_courses.items():
        # 格式化周次: 排序并转为字符串 "1,2,3,4"
        sorted_weeks = sorted(list(data['weeks']))
        weeks_str = ",".join(map(str, sorted_weeks))
        
        # 格式化地点:如果有多个地点，用 / 分隔
        location_str = " / ".join(sorted(list(data['locations'])))
        
        final_course_list.append({
            'name': name,
            'day': day,
            'period': period,
            'location': location_str,
            'weeks': weeks_str,
            'exam_time': '',  # 北医考试时间全部依赖前端手动输入
            'source': 'BJMU'
        })
        
    return final_course_list

# 爬虫类
class BJMUCrawler:
    def __init__(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        self.service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=self.service, options=options)
        self.wait = WebDriverWait(self.driver, 30)
     
    def force_click(self, element):
        self.driver.execute_script("arguments[0].click();", element)  
        
    def login(self, username, password):
        self.driver.get("https://apps.bjmu.edu.cn/default/index.html#/")
        time.sleep(3)
        
        # 切换到iframe
        iframe_element = self.wait.until(
            EC.presence_of_element_located((By.ID, "template-container"))
        )
        self.driver.switch_to.frame(iframe_element)
        
        # 点击“登录”按钮
        login_entry_btn = self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".login__btn"))
        )
        self.force_click(login_entry_btn)
        
        # 输入学号和密码进行登录
        self.driver.switch_to.default_content()
        user_input = self.wait.until(EC.visibility_of_element_located((By.ID, "username")))
        pwd_input = self.wait.until(EC.visibility_of_element_located((By.ID, "password")))
        user_input.click()
        user_input.clear()
        user_input.send_keys(username)
        time.sleep(1)
        pwd_input.click()
        pwd_input.clear()
        pwd_input.send_keys(password)
        submit_btn = self.driver.find_element(By.ID, "login_submit")
        self.force_click(submit_btn)

    def auto_select_schedule(self):
        """
        自动点击更改学期,跳过“请选择”和“3学期”,选择最新的有效学期。
        """
        change_btn = self.wait.until(EC.presence_of_element_located(
                (By.XPATH, "//a[contains(@class, 'jxrw-a-adjust') and contains(text(), '更改')]")
            ))
        self.force_click(change_btn)
        time.sleep(1)
        dropdown = self.wait.until(EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "div.dropdowm-xnxqList2[role='combobox']")
            ))
        
        # 必须使用组件自带的原生click否则无法点击
        try:
            dropdown.click()
        except Exception:
            arrow = dropdown.find_element(By.CSS_SELECTOR, ".jqx-icon-arrow-down")
            arrow.click()
            
        # 获取到那些选项并爬取下来，选择第一个合适的项目进行点击
        time.sleep(1)
        options = self.driver.find_elements(
                By.XPATH, "//div[@role='option' and contains(@class, 'jqx-listitem-element')]"
            )
        valid_options = []
        for opt in options:
            text = opt.text.strip()
            if text and text != "请选择" and opt.is_displayed():
                valid_options.append((opt, text))
                
        if valid_options:
            target_opt = None
            for opt, text in valid_options:
                if "3学期" not in text:
                    target_opt = opt
                    break
                
        if target_opt:
            target_opt.click()
        time.sleep(1)
        
        # 点击确定按钮
        confirm_btn = self.wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "button.bh-btn.bh-btn-primary.bh-pull-right")
            ))
        self.force_click(confirm_btn)
        time.sleep(5)
        
    
    def get_schedule(self, bjmu_weeks=18):
        self.driver.switch_to.default_content()
        iframe = self.wait.until(EC.presence_of_element_located((By.ID, "template-container")))
        self.driver.switch_to.frame(iframe)
        
        # 点击服务大厅
        service_hall = self.wait.until(EC.presence_of_element_located(
            (By.XPATH, "//span[contains(text(), '服务大厅')]")
        ))
        self.force_click(service_hall)
        time.sleep(2)
        
        # 点击我的课表
        my_schedule_btn = self.wait.until(EC.presence_of_element_located(
            (By.XPATH, "//*[contains(text(), '我的课表')]")
        ))
        self.force_click(my_schedule_btn)
        time.sleep(5)
        
        # 进入到弹出的我的课表页面进行课表爬取
        windows = self.driver.window_handles
        if len(windows) > 1:
            self.driver.switch_to.window(windows[-1])
        time.sleep(5)
        self.auto_select_schedule()
        page_source = self.driver.page_source
        courses = parse_schedule_html(page_source)
        return courses
        
        
    def close(self):
        self.driver.quit()