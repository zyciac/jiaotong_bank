# 交通银行网站爬虫

这是一个基于Scrapy + Selenium的网络爬虫，用于爬取交通银行网站的内容。

## 功能特点

- **广度优先搜索**：采用BFS算法遍历网站页面
- **智能过滤**：只爬取以`www.bankcomm.com/BankCommSite/shtml/jyjr/cn/7387`开头的URL
- **iframe处理**：专门处理id为`InfoContentIfm`的iframe内容
- **中文内容提取**：只提取和保存中文内容
- **标题提取**：从`div class="main crumbs"`中提取中文标题
- **JSON输出**：结果保存为格式化的JSON文件

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 方法1：使用启动脚本（推荐）

**基本用法：**
```bash
python start_crawler.py
```

**推荐的完整爬取命令：**
```bash
python start_crawler.py --parallel 4 --domain-parallel 2 --delay 2.0 --log-level INFO
```

**命令参数详解：**
- `--parallel 4`: 设置全局并行请求数为4，即同时最多发起4个HTTP请求
- `--domain-parallel 2`: 设置单域名并行数为2，即对同一域名最多同时发起2个请求
- `--delay 2.0`: 设置请求间隔为2.0秒，避免对目标服务器造成过大压力
- `--log-level INFO`: 设置日志级别为INFO，显示关键信息但不过于详细

**其他可用参数：**
```bash
python start_crawler.py [选项]

选项说明：
  --parallel, -p        并行请求数量 (默认: 4)
  --delay, -d          请求延迟时间(秒) (默认: 1.0)
  --domain-parallel    单域名并行数 (默认: 2)
  --output-dir, -o     输出目录 (默认: 当前目录)
  --spider, -s         爬虫名称 (默认: bankcomm)
  --log-level          日志级别 (DEBUG/INFO/WARNING/ERROR, 默认: INFO)
  --monitor, -m        启动后自动打开实时监控
  --max-items          最大爬取条目数 (默认: 0=无限制)
```

**使用示例：**
```bash
# 调试模式，只爬取10条记录
python start_crawler.py --max-items 10 --log-level DEBUG

# 快速爬取模式
python start_crawler.py --parallel 8 --delay 1.0

# 保守爬取模式（适合网络不稳定时）
python start_crawler.py --parallel 1 --delay 3.0

# 启用实时监控
python start_crawler.py --monitor
```

## 输出格式

爬取结果将保存在`bankcomm_data.json`文件中，每个条目包含以下字段：

```json
{
  "url": "页面URL",
  "title": "从div.main.crumbs提取的中文标题",
  "content": "页面中的中文内容",
  "crawl_time": "爬取时间"
}
```

## 项目结构

```
bankcomm/
├── bankcomm/
│   ├── __init__.py
│   ├── items.py          # 数据模型定义
│   ├── middlewares.py    # 中间件（包含Selenium处理）
│   ├── pipelines.py      # 数据处理管道
│   ├── settings.py       # Scrapy配置
│   └── spiders/
│       ├── __init__.py
│       └── bankcomm_spider.py  # 主爬虫逻辑
├── scrapy.cfg           # Scrapy项目配置
├── requirements.txt     # 依赖包列表
└── run_spider.py       # 启动脚本
```

## 技术特点

1. **Selenium集成**：使用Selenium处理JavaScript渲染的页面和iframe
2. **智能重试**：内置重试机制和错误处理
3. **并发控制**：配置了合理的请求延迟和并发数
4. **缓存机制**：启用HTTP缓存提高效率
5. **日志记录**：详细的日志记录便于调试

## 配置说明

主要配置项在`bankcomm/settings.py`中：

- `DOWNLOAD_DELAY = 2`：请求间隔2秒
- `CONCURRENT_REQUESTS_PER_DOMAIN = 1`：单域名并发数为1
- `ROBOTSTXT_OBEY = False`：不遵守robots.txt
- Selenium使用无头模式Chrome浏览器

## 注意事项

1. 首次运行会自动下载ChromeDriver
2. 确保系统已安装Chrome浏览器
3. 爬取过程中请遵守网站使用条款
4. 建议在网络状况良好时运行

## 故障排除

1. **ChromeDriver错误**：确保Chrome浏览器已安装并更新到最新版本
2. **网络超时**：检查网络连接，可适当增加延迟时间
3. **内存不足**：对于大量数据，建议增加系统内存或优化批处理大小

## 适配其他银行

本爬虫框架设计为通用架构，可以轻松适配其他银行网站。以下是需要修改的关键文件：

### 1. 爬虫核心逻辑 (`bankcomm/spiders/bankcomm_spider.py`)

**必须修改的配置项：**
```python
class BankcommSpider(scrapy.Spider):
    name = 'bankcomm'  # 修改爬虫名称
    allowed_domains = ['www.bankcomm.com']  # 修改允许的域名
    start_urls = ['https://www.bankcomm.com/...']  # 修改起始URL
    
    def __init__(self, *args, **kwargs):
        # 修改URL过滤模式
        self.base_pattern = 'www.bankcomm.com/BankCommSite/shtml/jyjr/cn/7387'
```

**可能需要调整的方法：**
- `extract_title()`: 修改面包屑导航的选择器
- `extract_chinese_content()`: 调整内容提取规则
- `is_valid_url()`: 修改URL过滤条件

### 2. Selenium中间件 (`bankcomm/middlewares.py`)

**iframe处理配置：**
```python
# 修改iframe的ID选择器
iframe = WebDriverWait(self.driver, 3).until(
    EC.presence_of_element_located((By.ID, "InfoContentIfm"))  # 修改iframe ID
)

# 修改面包屑导航选择器
WebDriverWait(self.driver, 3).until(
    EC.presence_of_element_located((By.CSS_SELECTOR, "div.main.crumbs"))  # 修改选择器
)
```

### 3. 数据模型 (`bankcomm/items.py`)

根据目标银行的数据结构，可能需要添加或修改字段：
```python
class BankcommItem(scrapy.Item):
    url = scrapy.Field()
    title = scrapy.Field()
    content = scrapy.Field()
    crawl_time = scrapy.Field()
    # 添加银行特定字段，如：
    # category = scrapy.Field()
    # product_type = scrapy.Field()
    # publish_date = scrapy.Field()
```

### 4. 项目配置 (`bankcomm/settings.py`)

**基本配置调整：**
```python
BOT_NAME = 'bankcomm'  # 修改项目名称

# 根据目标网站调整请求参数
DOWNLOAD_DELAY = 2  # 根据目标网站调整延迟
CONCURRENT_REQUESTS_PER_DOMAIN = 1  # 调整并发数
```

**User-Agent调整：**
```python
DEFAULT_REQUEST_HEADERS = {
    'User-Agent': 'Mozilla/5.0 ...',  # 根据需要调整User-Agent
}
```

### 5. 启动脚本 (`start_crawler.py`)

**默认配置修改：**
```python
parser.add_argument('--spider', '-s', type=str, default='bankcomm',  # 修改默认爬虫名
                   help='爬虫名称 (默认: bankcomm)')
```

### 6. 项目根配置 (`scrapy.cfg`)

如果创建新的银行爬虫项目，需要修改：
```ini
[settings]
default = bankcomm.settings  # 修改为新的项目名

[deploy]
project = bankcomm  # 修改项目名
```

## 快速适配步骤

1. **复制项目目录**并重命名为新银行名称
2. **全局替换**项目中的`bankcomm`为新银行名称
3. **修改起始URL**和域名过滤规则
4. **测试并调整**选择器和内容提取规则
5. **验证iframe处理**逻辑是否适用
6. **调整请求参数**以适应目标网站

## 常见适配场景

### 场景1：目标网站无iframe
- 注释掉middleware中的iframe处理逻辑
- 直接在主页面提取所有内容

### 场景2：不同的面包屑结构
- 修改`extract_title()`方法中的CSS选择器
- 调整标题拼接逻辑

### 场景3：不同的内容结构
- 修改`extract_chinese_content()`方法
- 添加特定的内容过滤规则

### 场景4：需要登录或特殊Headers
- 在settings.py中添加认证Headers
- 在middleware中处理登录逻辑
