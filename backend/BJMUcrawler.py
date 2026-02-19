from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time

# 课表解析函数
def parse_schedule_html(html_content):
  """
  解析课表 HTML,返回课程字典列表
  """
  
  return []
  

# 爬虫类
class BJMUCrawler:
  def __init__(self):
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless")
    self.service = Service(ChromeDriverManager().install())
    self.driver = webdriver.Chrome(service=self.service, options=options)
    self.wait = WebDriverWait(self.driver, 15)
   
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
    pwd_input.click()
    pwd_input.clear()
    pwd_input.send_keys(password)
    submit_btn = self.driver.find_element(By.ID, "login_submit")
    self.force_click(submit_btn)
    
  def get_schedule(self):
    self.driver.switch_to.default_content()
    iframe = self.wait.until(EC.presence_of_element_located((By.ID, "template-container")))
    self.driver.switch_to.frame(iframe)
    
    # 点击服务大厅
    service_hall = self.wait.until(EC.presence_of_element_located(
          (By.XPATH, "//span[contains(text(), '服务大厅')]")
      ))
    self.force_click(service_hall)
    
    # 点击我的课表
    my_schedule_btn = self.wait.until(EC.presence_of_element_located(
          (By.XPATH, "//*[contains(text(), '我的课表')]")
      ))
    self.force_click(my_schedule_btn)
    
    # 进入到弹出的我的课表页面进行课表爬取
    time.sleep(2)
    windows = self.driver.window_handles
    if len(windows) > 1:
      self.driver.switch_to.window(windows[-1])
    time.sleep(5)
    page_source = self.driver.page_source
    courses = parse_schedule_html(page_source)
    return courses
    
    
  def close(self):
    self.driver.quit()
  
if __name__ == "__main__":
  crawler = BJMUCrawler()
  crawler.login("USERNAME", "PASSWORD")
  schedule_data = crawler.get_schedule()
  input()
  print("\n--- 最终获取的课表数据 ---")
  for course in schedule_data:
    print(course)
  crawler.close() 