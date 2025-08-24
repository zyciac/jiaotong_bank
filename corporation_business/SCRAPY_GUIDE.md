# Scrapy爬虫启动和并行配置指南

## 🚀 启动方式

### 1. 推荐方式：使用配置脚本
```bash
# 基础启动
python start_crawler.py

# 自定义并行数
python start_crawler.py --parallel 8

# 自定义延迟时间
python start_crawler.py --delay 0.5

# 完整配置
python start_crawler.py --parallel 8 --domain-parallel 4 --delay 0.5 --log-level DEBUG
```

### 2. Windows批处理启动
```bash
# 双击运行，提供交互式选择
start_crawler.bat
```

### 3. 直接使用Scrapy命令

#### 快速模式（高并行）
```bash
scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=8 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=4 \
  -s DOWNLOAD_DELAY=0.5 \
  -s RANDOMIZE_DOWNLOAD_DELAY=True \
  -s LOG_LEVEL=INFO
```

#### 标准模式（推荐）
```bash
scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=4 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=2 \
  -s DOWNLOAD_DELAY=1.0 \
  -s RANDOMIZE_DOWNLOAD_DELAY=True \
  -s LOG_LEVEL=INFO
```

#### 安全模式（低并行）
```bash
scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=2 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=1 \
  -s DOWNLOAD_DELAY=2.0 \
  -s RANDOMIZE_DOWNLOAD_DELAY=True \
  -s LOG_LEVEL=INFO
```

#### 调试模式
```bash
scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=1 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=1 \
  -s DOWNLOAD_DELAY=3.0 \
  -s LOG_LEVEL=DEBUG
```

### 4. 查看所有命令选项
```bash
python scrapy_commands.py
```

## ⚙️ 并行配置说明

### 关键参数

| 参数 | 说明 | 推荐值 |
|------|------|--------|
| `CONCURRENT_REQUESTS` | 全局最大并行请求数 | 2-8 |
| `CONCURRENT_REQUESTS_PER_DOMAIN` | 单域名最大并行数 | 1-4 |
| `DOWNLOAD_DELAY` | 请求间隔时间(秒) | 0.5-3.0 |
| `RANDOMIZE_DOWNLOAD_DELAY` | 随机化延迟 | True |
| `AUTOTHROTTLE_ENABLED` | 自动限速 | True |

### 性能模式对比

| 模式 | 并行数 | 域名并行 | 延迟 | 适用场景 |
|------|--------|----------|------|----------|
| 快速 | 8 | 4 | 0.5s | 测试、小规模爬取 |
| 标准 | 4 | 2 | 1.0s | 日常使用，推荐 |
| 安全 | 2 | 1 | 2.0s | 避免反爬虫 |
| 调试 | 1 | 1 | 3.0s | 问题排查 |

## 📁 输出文件命名

### 自动时间命名
```
bankcomm_data_20240823_143022.json  # 格式：YYYYMMDD_HHMMSS
```

### 文件内容格式
```json
[
  {
    "url": "页面URL",
    "title": "页面标题",
    "content": "页面内容",
    "crawl_time": "2024-08-23 14:30:22"
  }
]
```

## 📊 监控和分析

### 查看爬取结果
```bash
# 自动选择最新文件
python data_viewer.py

# 分析特定文件
python data_viewer.py your_file.json
```

### 实时监控
爬虫运行时会显示：
- 当前处理的URL
- 并行请求状态
- 数据提取情况
- 错误和警告信息

## 🛠️ 性能优化建议

### 1. 并行数调优
```bash
# 从低并行开始测试
scrapy crawl bankcomm -s CONCURRENT_REQUESTS=2

# 逐步增加直到找到最佳值
scrapy crawl bankcomm -s CONCURRENT_REQUESTS=4
```

### 2. 延迟时间调优
```bash
# 网站响应快时可以减少延迟
-s DOWNLOAD_DELAY=0.5

# 出现频繁超时时增加延迟
-s DOWNLOAD_DELAY=2.0
```

### 3. 内存优化
```bash
# 限制并发item处理数
-s CONCURRENT_ITEMS=50

# 启用内存使用监控
-s MEMUSAGE_ENABLED=True
```

## 🔧 高级配置

### 自定义User-Agent轮换
```bash
scrapy crawl bankcomm \
  -s ROTATING_PROXY_LIST_PATH=proxies.txt \
  -s USER_AGENT_LIST=user_agents.txt
```

### 启用代理支持
```bash
scrapy crawl bankcomm \
  -s ROTATING_PROXY_LIST_PATH=proxies.txt \
  -s PROXY_MODE=0
```

### 数据去重配置
```bash
scrapy crawl bankcomm \
  -s DUPEFILTER_DEBUG=True \
  -s DUPEFILTER_CLASS='scrapy.dupefilters.RFPDupeFilter'
```

## 🚨 常见问题处理

### 1. 内存占用过高
```bash
# 降低并行数
-s CONCURRENT_REQUESTS=2
-s CONCURRENT_ITEMS=25

# 启用内存限制
-s MEMUSAGE_LIMIT_MB=1024
```

### 2. 请求超时频繁
```bash
# 增加超时时间
-s DOWNLOAD_TIMEOUT=30

# 增加延迟
-s DOWNLOAD_DELAY=2.0
```

### 3. 被反爬虫拦截
```bash
# 降低请求频率
-s CONCURRENT_REQUESTS_PER_DOMAIN=1
-s DOWNLOAD_DELAY=3.0

# 随机化请求头
-s RANDOMIZE_DOWNLOAD_DELAY=True
```

### 4. ChromeDriver问题
```bash
# 更新Chrome浏览器到最新版本
# 或手动下载匹配的ChromeDriver
```

## 📈 性能监控

### 启用统计信息
```bash
scrapy crawl bankcomm \
  -s STATS_CLASS='scrapy.statscollectors.MemoryStatsCollector' \
  -s LOGSTATS_INTERVAL=60
```

### 查看详细统计
在爬虫结束时会显示：
- 总请求数
- 成功/失败率
- 平均响应时间
- 内存使用情况

## 🎯 最佳实践

1. **开始时使用低并行数**测试网站响应
2. **逐步增加并行数**直到找到最佳平衡点
3. **监控系统资源**使用情况
4. **定期备份爬取数据**
5. **使用日志分析工具**跟踪性能

## 📝 命令速查

```bash
# 快速启动
python start_crawler.py

# 高性能模式
python start_crawler.py --parallel 8 --delay 0.5

# 安全模式
python start_crawler.py --parallel 2 --delay 2.0

# 查看结果
python data_viewer.py

# 生成命令
python scrapy_commands.py
```
