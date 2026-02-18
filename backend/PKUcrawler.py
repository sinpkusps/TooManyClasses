from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import re
import time

# 课表解析函数
def parse_schedule_html(html_content):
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
      course_info = {
        "name": lines[0].strip(),
        "location": "",
        "weeks": "",
        "exam_time": "",
        "day": day_index + 1,
        "period": period_name,
      }
      for line in lines[1:]:
        line = line.strip()
        if line.startswith("(") and line.endswith(")") and "备注" not in line:
          course_info["location"] = line[1:-1]
        elif "周" in line:
          clean_line = re.sub(r'[\(\（]备注：.*?[\)\）]', '', line)
          course_info["weeks"] = clean_line.strip()
        elif "考试时间" in line:
          course_info["exam_time"] = line.replace("考试时间：", "").replace("；", "")
      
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
    pwd_input = self.driver.find_element(By.ID, "password")
    pwd_input.clear()
    pwd_input.send_keys(password)

    # 寻找登录按钮并点击
    login_btn = self.driver.find_element(By.ID, "logon_button")
    login_btn.click()
    
  def get_schedule(self):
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
      courses = parse_schedule_html(page_source)
      
      return courses

    except Exception as e:
      print(f"抓取失败: {e}")
      self.driver.save_screenshot("schedule_error_final.png")
      return []
  
  def close(self):
    self.driver.quit()