# Scrapy settings for bankcomm project
BOT_NAME = 'bankcomm'

SPIDER_MODULES = ['bankcomm.spiders']
NEWSPIDER_MODULE = 'bankcomm.spiders'

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Configure a delay for requests for the same website (default: 0)
DOWNLOAD_DELAY = 2  # 增加延迟以便调试观察
RANDOMIZE_DOWNLOAD_DELAY = True

# Enable parallel processing (调试模式降低并发)
CONCURRENT_REQUESTS = 2  # 降低并发数便于调试
CONCURRENT_REQUESTS_PER_DOMAIN = 1  # 单域名串行处理
CONCURRENT_ITEMS = 10

# Enable and configure the AutoThrottle extension
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 0.5
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
AUTOTHROTTLE_DEBUG = False

# Override the default request headers:
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Enable or disable spider middlewares
SPIDER_MIDDLEWARES = {
    'bankcomm.middlewares.BankcommSpiderMiddleware': 543,
}

# Enable or disable downloader middlewares
DOWNLOADER_MIDDLEWARES = {
    'bankcomm.middlewares.SeleniumMiddleware': 543,
}

# Configure item pipelines
ITEM_PIPELINES = {
    # 'bankcomm.pipelines.JsonWriterPipeline': 300,
    # 实时写入Pipeline (适合调试和小量数据)
    'bankcomm.advanced_pipelines.RealtimeJsonWriterPipeline': 300,
    # 'bankcomm.advanced_pipelines.StreamingJsonWriterPipeline': 300,
}

# Enable and configure HTTP caching
HTTPCACHE_ENABLED = True
HTTPCACHE_EXPIRATION_SECS = 3600
HTTPCACHE_DIR = 'httpcache'

# Selenium settings
SELENIUM_DRIVER_NAME = 'chrome'
SELENIUM_DRIVER_ARGUMENTS = [
    '--headless',
    '--no-sandbox', 
    '--disable-dev-shm-usage',
    '--disable-gpu',
    '--window-size=1920,1080'
]

# Log level
LOG_LEVEL = 'INFO'
