import scrapy
import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from bankcomm.items import BankcommItem
import logging

logger = logging.getLogger(__name__)


class BankcommSpider(scrapy.Spider):
    name = 'bankcomm'
    allowed_domains = ['www.bankcomm.com']
    start_urls = ['https://www.bankcomm.com/BankCommSite/shtml/jyjr/cn/7387/list.shtml?channelId=7387']
    
    def __init__(self, *args, **kwargs):
        super(BankcommSpider, self).__init__(*args, **kwargs)
        self.visited_urls = set()
        self.base_pattern = 'www.bankcomm.com/BankCommSite/shtml/jyjr/cn/7387'
        
        # 从命令行参数获取最大条目数
        self.max_items = int(kwargs.get('max_items', 0))  # 0表示无限制
        self.item_count = 0
        
        if self.max_items > 0:
            logger.info(f"设置最大爬取条目数: {self.max_items}")
        else:
            logger.info("无爬取条目数限制")
        
    def start_requests(self):
        """开始请求"""
        for url in self.start_urls:
            yield scrapy.Request(
                url=url,
                callback=self.parse,
                dont_filter=True,
                meta={'dont_cache': True}
            )
    
    def parse(self, response):
        """解析页面"""
        current_url = response.url
        logger.info(f"Parsing: {current_url}")
        
        # 避免重复访问
        if current_url in self.visited_urls:
            logger.info(f"Already visited: {current_url}")
            return
        
        self.visited_urls.add(current_url)
        
        # 检查是否有iframe内容
        has_iframe = response.meta.get('has_iframe', False)
        
        if has_iframe:
            # 处理包含iframe的页面，需要分别处理主页面和iframe内容
            yield from self.parse_combined_content(response)
        else:
            # 只有主页面内容的情况
            yield from self.parse_main_page_content(response)
        
        # 提取页面中的链接（无论是否有iframe都要提取）
        yield from self.extract_links(response)
    
    def parse_combined_content(self, response):
        """处理包含主页面和iframe的组合内容"""
        # 检查是否已达到最大条目数
        if self.max_items > 0 and self.item_count >= self.max_items:
            logger.info(f"已达到最大条目数 {self.max_items}，停止爬取")
            return
            
        logger.info(f"Processing combined content for: {response.url}")
        
        try:
            # 获取完整的HTML内容
            full_html = response.text
            
            # 分离主页面和iframe内容
            main_content = ""
            iframe_content = ""
            
            # 解析主页面内容（面包屑导航）
            main_start = full_html.find("<!-- MAIN_PAGE_START -->")
            main_end = full_html.find("<!-- MAIN_PAGE_END -->")
            if main_start != -1 and main_end != -1:
                main_content = full_html[main_start:main_end]
                
            # 解析iframe内容
            iframe_start = full_html.find("<!-- IFRAME_CONTENT_START -->")
            iframe_end = full_html.find("<!-- IFRAME_CONTENT_END -->")
            if iframe_start != -1 and iframe_end != -1:
                iframe_content = full_html[iframe_start:iframe_end]
            
            # 从主页面提取面包屑导航
            breadcrumb_title = ""
            if main_content:
                main_soup = BeautifulSoup(main_content, 'html.parser')
                breadcrumb_title = self.extract_title_from_main_page(main_soup)
                logger.info(f"Extracted breadcrumb from main page: {breadcrumb_title}")
            
            # 从iframe提取中文内容
            iframe_chinese_content = ""
            if iframe_content:
                iframe_soup = BeautifulSoup(iframe_content, 'html.parser')
                iframe_chinese_content = self.extract_chinese_content(iframe_soup)
                logger.info(f"Extracted Chinese content from iframe: {len(iframe_chinese_content)} characters")
            
            # 合并内容创建item
            if breadcrumb_title or iframe_chinese_content:
                self.item_count += 1
                item = BankcommItem()
                item['url'] = response.url
                item['title'] = breadcrumb_title
                item['content'] = iframe_chinese_content
                
                logger.info(f"Created item #{self.item_count} from combined content: title='{breadcrumb_title}', content_length={len(iframe_chinese_content)}")
                yield item
                
                # 检查是否已达到最大条目数
                if self.max_items > 0 and self.item_count >= self.max_items:
                    logger.info(f"已收集到 {self.max_items} 条数据，停止爬取")
                    return
            else:
                logger.warning(f"No valid content found for {response.url}")
                
        except Exception as e:
            logger.error(f"Error parsing combined content for {response.url}: {e}")
    
    def parse_main_page_content(self, response):
        """处理只有主页面内容的情况"""
        # 检查是否已达到最大条目数
        if self.max_items > 0 and self.item_count >= self.max_items:
            logger.info(f"已达到最大条目数 {self.max_items}，停止爬取")
            return
            
        logger.info(f"Processing main page content for: {response.url}")
        
        try:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取面包屑导航标题
            title = self.extract_title_from_main_page(soup)
            
            # 提取主页面的中文内容
            content = self.extract_chinese_content(soup)
            
            if title or content:
                self.item_count += 1
                item = BankcommItem()
                item['url'] = response.url
                item['title'] = title
                item['content'] = content
                
                logger.info(f"Extracted item #{self.item_count} from main page: title='{title[:50]}...', content_length={len(content)}")
                yield item
                
                # 检查是否已达到最大条目数
                if self.max_items > 0 and self.item_count >= self.max_items:
                    logger.info(f"已收集到 {self.max_items} 条数据，停止爬取")
                    return
            else:
                logger.warning(f"No valid content found in main page for {response.url}")
                
        except Exception as e:
            logger.error(f"Error parsing main page content for {response.url}: {e}")

    def extract_title_from_main_page(self, soup):
        """专门从主页面提取面包屑导航标题"""
        return self.extract_title(soup)  # 使用原有的提取方法
    
    def extract_links(self, response):
        """提取页面中的链接"""
        try:
            # 如果是组合内容，只从主页面部分提取链接
            if response.meta.get('has_iframe', False):
                # 获取主页面内容部分
                full_html = response.text
                main_start = full_html.find("<!-- MAIN_PAGE_START -->")
                main_end = full_html.find("<!-- MAIN_PAGE_END -->")
                
                if main_start != -1 and main_end != -1:
                    main_content = full_html[main_start:main_end]
                    soup = BeautifulSoup(main_content, 'html.parser')
                    logger.debug(f"Extracting links from main page content for {response.url}")
                else:
                    # 如果分离失败，使用完整内容
                    soup = BeautifulSoup(response.text, 'html.parser')
                    logger.debug(f"Fallback: extracting links from full content for {response.url}")
            else:
                # 普通页面，直接解析
                soup = BeautifulSoup(response.text, 'html.parser')
                logger.debug(f"Extracting links from regular page for {response.url}")
            
            # 查找所有链接
            links = soup.find_all('a', href=True)
            logger.debug(f"Found {len(links)} links in {response.url}")
            
            for link in links:
                href = link['href']
                absolute_url = urljoin(response.url, href)
                
                # 检查URL是否符合条件
                if self.is_valid_url(absolute_url):
                    if absolute_url not in self.visited_urls:
                        logger.info(f"Found new URL: {absolute_url}")
                        yield scrapy.Request(
                            url=absolute_url,
                            callback=self.parse,
                            dont_filter=True,
                            meta={'dont_cache': True}
                        )
                    else:
                        logger.debug(f"URL already visited: {absolute_url}")
                        
        except Exception as e:
            logger.error(f"Error extracting links from {response.url}: {e}")
    
    def is_valid_url(self, url):
        """检查URL是否符合爬取条件"""
        try:
            # 检查是否以指定前缀开头
            if self.base_pattern in url:
                # 排除一些不需要的文件类型
                excluded_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx', '.xls', '.xlsx']
                url_lower = url.lower()
                
                for ext in excluded_extensions:
                    if url_lower.endswith(ext):
                        return False
                
                return True
            return False
        except Exception:
            return False
    
    def extract_title(self, soup):
        """从div class="main crumbs"中提取面包屑导航标题"""
        try:
            # 更精确的查找，支持多种可能的面包屑元素
            crumbs_div = None
            
            # 方法1：查找具有完整属性的div
            crumbs_div = soup.find('div', {
                'class': 'main crumbs',
                'tabindex': '0',
                'aria-regiontype': '1'
            })
            
            # 方法2：如果没找到，尝试只用class和tabindex
            if not crumbs_div:
                crumbs_div = soup.find('div', {
                    'class': 'main crumbs',
                    'tabindex': '0'
                })
            
            # 方法3：如果还没找到，使用原来的简单方法
            if not crumbs_div:
                crumbs_div = soup.find('div', class_='main crumbs')
            
            # 方法4：使用CSS选择器查找
            if not crumbs_div:
                crumbs_div = soup.select_one('div.main.crumbs[tabindex="0"]')
            
            # 方法5：模糊匹配，查找包含main和crumbs类的div
            if not crumbs_div:
                all_divs = soup.find_all('div')
                for div in all_divs:
                    div_class = div.get('class', [])
                    if isinstance(div_class, list):
                        div_class = ' '.join(div_class)
                    if 'main' in div_class and 'crumbs' in div_class:
                        crumbs_div = div
                        break
            
            logger.debug(f"Found crumbs div: {crumbs_div is not None}")
            if crumbs_div:
                logger.debug(f"Crumbs div attributes: {crumbs_div.attrs}")
                logger.debug(f"Crumbs div HTML snippet: {str(crumbs_div)[:200]}...")
                
                # 找到所有的链接
                links = crumbs_div.find_all('a')
                logger.debug(f"Found {len(links)} links in crumbs div")
                title_parts = []
                
                for link in links:
                    # 获取链接文本，只提取纯文本，排除图标等元素
                    link_text = ""
                    for text_node in link.stripped_strings:
                        # 只保留中文字符、数字和字母
                        clean_part = re.sub(r'[^\u4e00-\u9fff0-9A-Za-z]', '', text_node).strip()
                        if clean_part:
                            link_text = clean_part
                            break  # 取第一个有效的文本节点
                    
                    # 跳过"首页"和空文本
                    if link_text and link_text != '首页':
                        title_parts.append(link_text)
                        logger.debug(f"Added breadcrumb part: {link_text}")
                
                # 如果通过链接方式没有找到足够内容，尝试备用方法
                if not title_parts:
                    logger.debug("No links found, trying alternative extraction")
                    # 提取所有文本并解析
                    full_text = crumbs_div.get_text()
                    logger.debug(f"Full crumbs text: {full_text}")
                    
                    # 查找所有中文词组
                    chinese_words = re.findall(r'[\u4e00-\u9fff]+', full_text)
                    logger.debug(f"Found Chinese words: {chinese_words}")
                    
                    # 过滤掉"您当前位置"和"首页"
                    filtered_words = [word for word in chinese_words if word not in ['您当前位置', '首页']]
                    title_parts = filtered_words
                
                # 用"-"连接所有部分
                if title_parts:
                    title = '-'.join(title_parts)
                    logger.info(f"Extracted breadcrumb title: {title}")
                    return title
            
            # 如果没找到面包屑，尝试其他可能的标题位置
            title_selectors = [
                'h1', 'h2', 'h3',
                '.title', '.page-title', '.article-title',
                '[class*="title"]', '[class*="Title"]'
            ]
            
            for selector in title_selectors:
                element = soup.select_one(selector)
                if element:
                    text = element.get_text(strip=True)
                    chinese_chars = re.findall(r'[\u4e00-\u9fff]+', text)
                    title = ''.join(chinese_chars)
                    if title:
                        logger.info(f"Extracted fallback title: {title}")
                        return title.strip()
            
            logger.warning("No title found")
            return ""
        except Exception as e:
            logger.error(f"Error extracting title: {e}")
            return ""
    
    def extract_chinese_content(self, soup):
        """提取页面中的中文内容"""
        try:
            # 移除脚本和样式标签
            for script in soup(["script", "style", "nav", "header", "footer"]):
                script.decompose()
            
            # 获取所有文本
            text = soup.get_text()
            
            # 清理文本
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # 只保留中文字符、数字、标点符号和空格
            chinese_content = re.sub(r'[^\u4e00-\u9fff\u3000-\u303f\uff00-\uffef0-9\s.,，。！？；：""''（）【】\-\+\*\/\=\%\&\#\@\$\^\~\`]', '', text)
            
            # 清理多余的空白字符
            chinese_content = re.sub(r'\s+', ' ', chinese_content).strip()
            
            # 过滤掉太短的内容
            if len(chinese_content) < 20:
                return ""
                
            return chinese_content
            
        except Exception as e:
            logger.error(f"Error extracting Chinese content: {e}")
            return ""
    
    def closed(self, reason):
        """爬虫关闭时的清理工作"""
        logger.info(f"Spider closed: {reason}")
        logger.info(f"Total URLs visited: {len(self.visited_urls)}")
