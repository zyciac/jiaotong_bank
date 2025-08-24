#!/usr/bin/env python3
"""
直接使用Scrapy命令启动爬虫的便捷脚本
"""

import os
import sys
from datetime import datetime

def generate_scrapy_commands():
    """生成不同配置的Scrapy启动命令"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    commands = {
        "快速模式": f"""scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=8 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=4 \
  -s DOWNLOAD_DELAY=0.5 \
  -s RANDOMIZE_DOWNLOAD_DELAY=True \
  -s LOG_LEVEL=INFO""",
        
        "标准模式": f"""scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=4 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=2 \
  -s DOWNLOAD_DELAY=1.0 \
  -s RANDOMIZE_DOWNLOAD_DELAY=True \
  -s LOG_LEVEL=INFO""",
        
        "安全模式": f"""scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=2 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=1 \
  -s DOWNLOAD_DELAY=2.0 \
  -s RANDOMIZE_DOWNLOAD_DELAY=True \
  -s LOG_LEVEL=INFO""",
        
        "调试模式": f"""scrapy crawl bankcomm \
  -s CONCURRENT_REQUESTS=1 \
  -s CONCURRENT_REQUESTS_PER_DOMAIN=1 \
  -s DOWNLOAD_DELAY=3.0 \
  -s LOG_LEVEL=DEBUG"""
    }
    
    return commands

def main():
    print("=" * 60)
    print("Scrapy爬虫启动命令生成器")
    print("=" * 60)
    print("以下是不同模式的Scrapy启动命令：\n")
    
    commands = generate_scrapy_commands()
    
    for mode, command in commands.items():
        print(f"🚀 {mode}:")
        print("-" * 40)
        print(command)
        print()
    
    print("💡 使用说明：")
    print("1. 复制上面任一命令到终端运行")
    print("2. 结果会自动保存到时间命名的JSON文件")
    print("3. 可以根据需要调整参数值")
    print()
    
    print("📊 参数说明：")
    print("- CONCURRENT_REQUESTS: 全局并行请求数")
    print("- CONCURRENT_REQUESTS_PER_DOMAIN: 单域名并行数")
    print("- DOWNLOAD_DELAY: 请求间隔时间(秒)")
    print("- RANDOMIZE_DOWNLOAD_DELAY: 随机化延迟")
    print("- LOG_LEVEL: 日志级别 (DEBUG/INFO/WARNING/ERROR)")
    print()
    
    print("🔧 自定义参数示例：")
    print("scrapy crawl bankcomm -s CONCURRENT_REQUESTS=6 -s DOWNLOAD_DELAY=1.5")
    print()
    
    # 检查环境
    if not os.path.exists("scrapy.cfg"):
        print("⚠️  警告: 请在包含scrapy.cfg的项目根目录运行命令")
    
    if not os.path.exists("requirements.txt"):
        print("⚠️  警告: 请先安装依赖: pip install -r requirements.txt")

if __name__ == "__main__":
    main()
