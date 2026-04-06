import time
import random
import re
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import os
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class JobSpider:
    """使用 Selenium 模拟浏览器，爬取 51job 招聘数据"""
    
    def __init__(self, keyword: str = "大数据", city: str = "广州", headless: bool = False):
        self.keyword = keyword
        self.city = city
        self.driver = self._init_driver(headless)
        self.base_url = f"https://search.51job.com/list/030200,000000,0000,00,9,99,{keyword},2,1.html"
        
    def _init_driver(self, headless: bool):
        """初始化 Chrome WebDriver"""
        chrome_options = Options()
        # 防止被网站识别为自动化工具
        chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        # 不加载图片，加快访问速度
        chrome_options.add_experimental_option("prefs", {"profile.managed_default_content_settings.images": 2})
        
        if headless:
            chrome_options.add_argument('--headless')
        
        # 确保你的系统里安装了 Chrome 浏览器
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            """
        })
        return driver
    
    def _random_delay(self, min_sec: float = 2, max_sec: float = 5):
        """随机延迟，模拟人类行为"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def _extract_skills(self, description: str) -> List[str]:
        """从职位描述中提取技能关键词"""
        skill_keywords = [
            'Python', 'Java', 'Scala', 'SQL', 'Hadoop', 'Spark', 'Flink', 'Hive',
            'Tableau', 'Power BI', 'Excel', 'R', 'Pandas', 'NumPy', 'TensorFlow',
            'PyTorch', 'Kafka', 'HBase', 'MongoDB', 'Redis', 'Docker', 'Kubernetes',
            'Airflow', 'Data Warehouse', 'ETL', 'Data Mining', 'Machine Learning'
        ]
        found_skills = []
        desc_lower = description.lower()
        for skill in skill_keywords:
            if skill.lower() in desc_lower:
                found_skills.append(skill)
        return found_skills
    
    def _parse_salary(self, salary_str: str) -> Dict:
        """解析薪资字符串，返回月薪中位数"""
        if not salary_str or salary_str == '暂无':
            return {'monthly_mid': None}
        
        # 清洗文本，去除多余的字符
        cleaned = salary_str.replace('万', '').replace('千', '').replace('·', '-').strip()
        
        # 匹配薪资范围
        patterns = [
            r'(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)',  # 范围薪资: 1.5-2.5
            r'(\d+(?:\.\d+)?)千?/?月?',          # 单一薪资: 1.5万/月
        ]
        
        for pattern in patterns:
            match = re.search(pattern, cleaned)
            if match:
                groups = match.groups()
                if len(groups) == 2:  # 薪资范围
                    low, high = float(groups[0]), float(groups[1])
                    # 如果包含'万'且薪资值较小，说明以万为单位
                    if '万' in salary_str and low < 100:
                        low, high = low * 10, high * 10
                    monthly_mid = (low + high) / 2
                else:  # 单一薪资
                    val = float(groups[0])
                    if '万' in salary_str and val < 100:
                        val = val * 10
                    monthly_mid = val
                
                # 判断是否是年薪
                if '年' in salary_str:
                    monthly_mid = monthly_mid / 12
                
                return {'monthly_mid': round(monthly_mid, 2)}
        
        return {'monthly_mid': None}
    
    def _parse_company_type(self, company_info: str) -> str:
        """解析企业类型"""
        if not company_info:
            return '其他'
        info_lower = company_info.lower()
        if any(kw in info_lower for kw in ['国企', '国有', '央企']):
            return '国企/央企'
        elif any(kw in info_lower for kw in ['外企', '外资']):
            return '外企'
        elif any(kw in info_lower for kw in ['民营', '私企']):
            return '民营企业'
        elif any(kw in info_lower for kw in ['上市']):
            return '上市公司'
        return '其他'
    
    def search_jobs(self, max_pages: int = 3) -> List[Dict]:
        """搜索职位，max_pages: 最大爬取页数"""
        all_jobs = []
        current_page = 1
        
        print(f"正在访问: {self.base_url}")
        try:
            self.driver.get(self.base_url)
            self._random_delay(3, 6)  # 等待页面加载
            
            # 显式等待职位列表加载完成
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.el"))
            )
            
            while current_page <= max_pages:
                print(f"正在解析第 {current_page} 页...")
                page_source = self.driver.page_source
                soup = BeautifulSoup(page_source, 'html.parser')
                job_cards = soup.find_all('div', class_='el')
                
                if not job_cards:
                    print("未找到职位卡片，页面结构可能有变，终止爬取。")
                    break
                
                for card in job_cards:
                    try:
                        # 提取职位名称
                        title_elem = card.find('a', class_='jname')
                        if not title_elem:
                            continue
                        title = title_elem.text.strip()
                        
                        # 提取公司名称
                        company_elem = card.find('a', class_='cname')
                        company = company_elem.text.strip() if company_elem else ''
                        
                        # 提取工作地点
                        location_elem = card.find('span', class_='lname')
                        location = location_elem.text.strip() if location_elem else self.city
                        
                        # 提取薪资
                        salary_elem = card.find('span', class_='sal')
                        salary = salary_elem.text.strip() if salary_elem else '暂无'
                        
                        # 提取发布日期
                        date_elem = card.find('span', class_='date')
                        publish_date = date_elem.text.strip() if date_elem else ''
                        
                        # 提取职位详情页链接
                        detail_url = title_elem.get('href')
                        description = ''
                        if detail_url:
                            description = self._get_job_description(detail_url)
                        
                        skills = self._extract_skills(description)
                        salary_info = self._parse_salary(salary)
                        company_type = self._parse_company_type(company)
                        
                        all_jobs.append({
                            'job_title': title,
                            'company_name': company,
                            'location': location,
                            'salary_raw': salary,
                            'salary_monthly_mid': salary_info['monthly_mid'],
                            'publish_date': publish_date,
                            'description': description[:500] + '...' if len(description) > 500 else description,
                            'skills': str(skills),
                            'skill_count': len(skills),
                            'company_type': company_type,
                            'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        })
                    except Exception as e:
                        print(f"解析卡片时出错: {e}")
                        continue
                
                print(f"第 {current_page} 页解析完成，累计获取 {len(all_jobs)} 条")
                current_page += 1
                
                # 尝试点击下一页
                try:
                    next_btn = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "a.next"))
                    )
                    # 滚动到按钮位置
                    self.driver.execute_script("arguments[0].scrollIntoView();", next_btn)
                    self._random_delay(1, 3)
                    next_btn.click()
                    self._random_delay(3, 6)  # 等待新页面加载
                except (TimeoutException, NoSuchElementException):
                    print("未找到下一页按钮或已是最后一页，爬取结束。")
                    break
                    
        except Exception as e:
            print(f"爬取过程中发生错误: {e}")
        finally:
            self.driver.quit()
        
        return all_jobs
    
    def _get_job_description(self, detail_url: str) -> str:
        """获取职位详情描述"""
        try:
            self.driver.get(detail_url)
            self._random_delay(2, 4)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.job_msg, div.bmsg"))
            )
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            desc_elem = soup.find('div', class_='job_msg')
            if not desc_elem:
                desc_elem = soup.find('div', class_='bmsg')
            if desc_elem:
                return desc_elem.text.strip()
            return ''
        except Exception as e:
            print(f"获取职位详情失败: {e}")
            return ''
    
    def save_to_csv(self, jobs: List[Dict], filename: str = None):
        if not jobs:
            print("没有数据需要保存")
            return
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"jobs_{self.keyword}_{self.city}_{timestamp}.csv"
        os.makedirs('data/raw', exist_ok=True)
        filepath = os.path.join('data/raw', filename)
        df = pd.DataFrame(jobs)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        print(f"成功保存 {len(jobs)} 条数据到 {filepath}")

def main():
    spider = JobSpider(keyword="大数据", city="广州")
    jobs = spider.search_jobs(max_pages=2)   # 先爬2页测试
    if jobs:
        spider.save_to_csv(jobs)
    else:
        print("未获取到任何数据，请检查网络或网站结构")

if __name__ == "__main__":
    main()