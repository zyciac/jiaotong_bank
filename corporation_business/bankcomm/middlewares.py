# Define here the models for your spider middleware
from scrapy import signals
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from scrapy.http import HtmlResponse
import time
import logging

logger = logging.getLogger(__name__)


class BankcommSpiderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, or item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request or item objects.
        pass

    def process_start_requests(self, start_requests, spider):
        # Called with the start requests of the spider, and works
        # similarly to the process_spider_output() method, except
        # that it doesn't have a response associated.

        # Must return only requests (not items).
        for r in start_requests:
            yield r

    def spider_opened(self, spider):
        spider.logger.info('Spider opened: %s' % spider.name)


class SeleniumMiddleware:
    """Selenium中间件，用于处理JavaScript渲染的页面"""
    
    def __init__(self):
        self.driver = None
        self._setup_driver()
    
    def _setup_driver(self):
        """设置Chrome驱动"""
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("Chrome driver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Chrome driver: {e}")
            raise
    
    def _wait_for_page_load(self, timeout=3):
        """等待页面完全加载"""
        try:
            # 等待页面基本结构加载
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 等待JavaScript执行完成
            WebDriverWait(self.driver, timeout).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            logger.debug("Page fully loaded")
            return True
        except TimeoutException:
            logger.warning(f"Timeout waiting for page to load (timeout: {timeout}s)")
            return False
        except Exception as e:
            logger.warning(f"Error waiting for page load: {e}")
            return False
    
    def process_request(self, request, spider):
        """处理请求，使用Selenium加载页面"""
        # 如果请求标记跳过selenium，则不处理
        if request.meta.get('skip_selenium', False):
            return None
            
        try:
            logger.info(f"Processing request: {request.url}")
            self.driver.get(request.url)
            
            # 使用自定义的等待方法，等待页面完全加载（3秒超时）
            self._wait_for_page_load(timeout=3)
            
            # 首先获取主页面内容（包含面包屑导航）
            main_content = self.driver.page_source
            logger.debug(f"Captured main page content for {request.url}")
            
            # 检查是否有iframe
            iframe_content = None
            has_iframe = False
            
            try:
                # 使用显式等待查找iframe（3秒超时）
                iframe = WebDriverWait(self.driver, 1).until(
                    EC.presence_of_element_located((By.ID, "InfoContentIfm"))
                )
                logger.info(f"Found iframe in {request.url}")
                has_iframe = True
                
                # 等待iframe完全加载并切换到iframe
                WebDriverWait(self.driver, 1).until(
                    EC.frame_to_be_available_and_switch_to_it((By.ID, "InfoContentIfm"))
                )
                logger.debug(f"Switched to iframe for {request.url}")
                
                # 等待iframe内容加载完成
                self._wait_for_page_load(timeout=3)
                
                # 获取iframe内容
                iframe_content = self.driver.page_source
                logger.debug(f"Captured iframe content for {request.url}")
                
                # 切换回主页面
                self.driver.switch_to.default_content()
                
            except TimeoutException:
                logger.info(f"No iframe found in {request.url} (timeout)")
            except Exception as e:
                logger.info(f"No iframe found in {request.url}: {e}")
            
            # 创建响应对象，同时包含主页面和iframe内容
            if has_iframe and iframe_content:
                # 如果有iframe，将两部分内容合并
                # 使用特殊标记分隔主页面和iframe内容
                combined_content = f"""
                <!-- MAIN_PAGE_START -->
                {main_content}
                <!-- MAIN_PAGE_END -->
                <!-- IFRAME_CONTENT_START -->
                {iframe_content}
                <!-- IFRAME_CONTENT_END -->
                """
                
                response = HtmlResponse(
                    url=request.url,
                    body=combined_content.encode('utf-8'),
                    encoding='utf-8',
                    request=request
                )
                response.meta['has_iframe'] = True
                response.meta['main_content'] = main_content
                response.meta['iframe_content'] = iframe_content
                logger.info(f"Created combined response with main page and iframe content for {request.url}")
                return response
            else:
                # 如果没有iframe，只返回主页面内容
                response = HtmlResponse(
                    url=request.url,
                    body=main_content.encode('utf-8'),
                    encoding='utf-8',
                    request=request
                )
                response.meta['has_iframe'] = False
                response.meta['main_content'] = main_content
                logger.info(f"Created main page only response for {request.url}")
                return response
                
        except Exception as e:
            logger.error(f"Error processing request {request.url}: {e}")
            return None
    
    def spider_closed(self, spider):
        """爬虫关闭时清理资源"""
        if self.driver:
            self.driver.quit()
            logger.info("Chrome driver closed")
