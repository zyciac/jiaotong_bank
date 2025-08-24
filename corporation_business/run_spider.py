#!/usr/bin/env python3
"""
交通银行网站爬虫启动脚本
使用方法：python run_spider.py
"""

import subprocess
import sys
import os
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def install_requirements():
    """安装依赖包"""
    try:
        logger.info("Installing requirements...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("Requirements installed successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install requirements: {e}")
        return False
    return True


def run_spider():
    """运行爬虫"""
    try:
        logger.info("Starting spider...")
        # 运行scrapy爬虫
        subprocess.check_call(["scrapy", "crawl", "bankcomm"])
        logger.info("Spider completed successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Spider failed: {e}")
        return False
    except FileNotFoundError:
        logger.error("Scrapy not found. Please install scrapy first.")
        return False
    return True


def main():
    """主函数"""
    print("=" * 50)
    print("交通银行网站爬虫")
    print("=" * 50)
    
    # 检查是否在正确的目录
    if not os.path.exists("scrapy.cfg"):
        logger.error("scrapy.cfg not found. Please run this script from the project root directory.")
        return
    
    # 安装依赖
    if not install_requirements():
        logger.error("Failed to install requirements. Exiting.")
        return
    
    # 运行爬虫
    if run_spider():
        logger.info("Crawling completed. Check bankcomm_data.json for results.")
    else:
        logger.error("Crawling failed.")


if __name__ == "__main__":
    main()
