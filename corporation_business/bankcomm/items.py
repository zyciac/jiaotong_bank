# Define here the models for your scraped items
import scrapy
from datetime import datetime


class BankcommItem(scrapy.Item):
    """定义爬取的数据结构"""
    url = scrapy.Field()
    title = scrapy.Field()
    content = scrapy.Field()
    crawl_time = scrapy.Field()
    
    def __init__(self):
        super().__init__()
        self['crawl_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
