#!/usr/bin/env python3
"""
Scrapy爬虫启动脚本（支持并行和时间命名文件）
使用方法：
    python start_crawler.py                    # 使用默认配置
    python start_crawler.py --parallel 8      # 指定并行数
    python start_crawler.py --delay 0.5       # 指定请求延迟
"""

import argparse
import subprocess
import sys
import os
import logging
from datetime import datetime

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='交通银行网站爬虫启动器')
    parser.add_argument('--parallel', '-p', type=int, default=4, 
                       help='并行请求数量 (默认: 4)')
    parser.add_argument('--delay', '-d', type=float, default=1.0,
                       help='请求延迟时间(秒) (默认: 1.0)')
    parser.add_argument('--domain-parallel', type=int, default=2,
                       help='单域名并行数 (默认: 2)')
    parser.add_argument('--output-dir', '-o', type=str, default='.',
                       help='输出目录 (默认: 当前目录)')
    parser.add_argument('--spider', '-s', type=str, default='bankcomm',
                       help='爬虫名称 (默认: bankcomm)')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], 
                       default='INFO', help='日志级别 (默认: INFO)')
    parser.add_argument('--monitor', '-m', action='store_true',
                       help='启动后自动打开实时监控')
    parser.add_argument('--max-items', type=int, default=0,
                       help='最大爬取条目数 (默认: 0=无限制)')
    
    return parser.parse_args()


def install_requirements():
    """安装依赖包"""
    try:
        logger.info("正在检查并安装依赖包...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"
        ])
        logger.info("依赖包检查完成")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"依赖包安装失败: {e}")
        return False


def run_spider(args):
    """运行爬虫"""
    try:
        # 生成时间戳
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = os.path.join(args.output_dir, f'bankcomm_data_{timestamp}.json')
        
        logger.info("=" * 60)
        logger.info("启动Scrapy爬虫")
        logger.info("=" * 60)
        logger.info(f"爬虫名称: {args.spider}")
        logger.info(f"并行请求数: {args.parallel}")
        logger.info(f"单域名并行数: {args.domain_parallel}")
        logger.info(f"请求延迟: {args.delay}秒")
        logger.info(f"输出文件: {output_file}")
        logger.info(f"日志级别: {args.log_level}")
        logger.info(f"最大条目数: {args.max_items if args.max_items > 0 else '无限制'}")
        logger.info(f"实时监控: {'是' if args.monitor else '否'}")
        logger.info("=" * 60)
        
        # 如果启用监控，在后台启动监控程序
        monitor_process = None
        if args.monitor:
            try:
                monitor_process = subprocess.Popen([
                    sys.executable, "simple_monitor.py"
                ], creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
                logger.info("🔍 实时监控已在新窗口启动")
            except Exception as e:
                logger.warning(f"启动监控失败: {e}")
        
        # 构建scrapy命令
        cmd = [
            "scrapy", "crawl", args.spider,
            "-s", f"CONCURRENT_REQUESTS={args.parallel}",
            "-s", f"CONCURRENT_REQUESTS_PER_DOMAIN={args.domain_parallel}",
            "-s", f"DOWNLOAD_DELAY={args.delay}",
            "-s", f"LOG_LEVEL={args.log_level}",
            "-s", "RANDOMIZE_DOWNLOAD_DELAY=True",
            "-L", args.log_level
        ]
        
        # 如果设置了最大条目数，传递给爬虫
        if args.max_items > 0:
            cmd.extend(["-a", f"max_items={args.max_items}"])
        
        # 运行scrapy爬虫
        process = subprocess.Popen(
            cmd, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.STDOUT, 
            universal_newlines=True,
            bufsize=1
        )
        
        # 实时输出日志
        for line in process.stdout:
            print(line.rstrip())
        
        process.wait()
        
        # 清理监控进程
        if monitor_process:
            try:
                monitor_process.terminate()
            except:
                pass
        
        if process.returncode == 0:
            logger.info("爬虫执行成功！")
            return True
        else:
            logger.error(f"爬虫执行失败，返回码: {process.returncode}")
            return False
            
    except FileNotFoundError:
        logger.error("Scrapy未找到，请先安装: pip install scrapy")
        return False
    except KeyboardInterrupt:
        logger.info("用户中断了爬虫执行")
        return False
    except Exception as e:
        logger.error(f"爬虫执行出错: {e}")
        return False


def check_environment():
    """检查运行环境"""
    if not os.path.exists("scrapy.cfg"):
        logger.error("错误: 未找到scrapy.cfg，请在项目根目录运行此脚本")
        return False
    
    if not os.path.exists("requirements.txt"):
        logger.error("错误: 未找到requirements.txt")
        return False
    
    return True


def show_results(args):
    """显示结果文件信息"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_pattern = f"bankcomm_data_{timestamp[:8]}*.json"
    
    print("\n" + "=" * 60)
    print("爬取任务完成")
    print("=" * 60)
    print(f"查找结果文件: {output_pattern}")
    
    # 查找今天的输出文件
    import glob
    today_files = glob.glob(f"bankcomm_data_{timestamp[:8]}*.json")
    
    if today_files:
        print("找到以下结果文件:")
        for file in sorted(today_files):
            size = os.path.getsize(file) if os.path.exists(file) else 0
            print(f"  - {file} ({size:,} bytes)")
        
        print(f"\n使用数据查看器分析结果:")
        print(f"python data_viewer.py")
    else:
        print("未找到输出文件，请检查爬虫日志")


def main():
    """主函数"""
    print("交通银行网站爬虫启动器")
    print("=" * 40)
    
    # 解析参数
    args = parse_arguments()
    
    # 检查环境
    if not check_environment():
        sys.exit(1)
    
    # 创建输出目录
    if args.output_dir != '.' and not os.path.exists(args.output_dir):
        os.makedirs(args.output_dir)
        logger.info(f"创建输出目录: {args.output_dir}")
    
    # 安装依赖
    if not install_requirements():
        logger.error("依赖安装失败，退出")
        sys.exit(1)
    
    # 运行爬虫
    success = run_spider(args)
    
    if success:
        show_results(args)
        print("\n✅ 爬取完成!")
    else:
        print("\n❌ 爬取失败，请检查日志")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n用户取消操作")
        sys.exit(0)
