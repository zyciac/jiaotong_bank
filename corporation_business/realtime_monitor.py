#!/usr/bin/env python3
"""
实时监控脚本：监控爬虫运行状态和实时结果
"""

import json
import os
import time
import glob
from datetime import datetime
import threading


class RealtimeMonitor:
    """实时监控器"""
    
    def __init__(self):
        self.last_size = 0
        self.last_count = 0
        self.start_time = time.time()
        self.monitoring = False
        
    def find_latest_file(self):
        """查找最新的数据文件"""
        json_files = glob.glob('bankcomm_data_*.json')
        if json_files:
            return max(json_files, key=os.path.getctime)
        return None
    
    def get_file_stats(self, filename):
        """获取文件统计信息"""
        if not os.path.exists(filename):
            return 0, 0
        
        try:
            file_size = os.path.getsize(filename)
            
            # 尝试读取JSON文件获取条目数
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                item_count = len(data) if isinstance(data, list) else 0
            
            return file_size, item_count
        except:
            return 0, 0
    
    def format_time(self, seconds):
        """格式化时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def display_stats(self, filename, file_size, item_count):
        """显示统计信息"""
        current_time = time.time()
        elapsed = current_time - self.start_time
        
        # 计算速度
        if elapsed > 0:
            items_per_sec = item_count / elapsed
            size_per_sec = file_size / elapsed
        else:
            items_per_sec = 0
            size_per_sec = 0
        
        # 清屏并显示信息
        os.system('cls' if os.name == 'nt' else 'clear')
        
        print("🔍 交通银行爬虫实时监控")
        print("=" * 60)
        print(f"📁 监控文件: {filename}")
        print(f"⏰ 运行时间: {self.format_time(elapsed)}")
        print(f"📊 数据条目: {item_count} 条")
        print(f"💾 文件大小: {file_size:,} bytes")
        print(f"⚡ 爬取速度: {items_per_sec:.2f} 条/秒")
        print(f"📈 写入速度: {size_per_sec:.0f} bytes/秒")
        print("=" * 60)
        
        # 显示变化
        if item_count > self.last_count:
            new_items = item_count - self.last_count
            print(f"🆕 新增: {new_items} 条数据")
        
        if file_size > self.last_size:
            size_increase = file_size - self.last_size
            print(f"📈 文件增长: +{size_increase:,} bytes")
        
        print("\n💡 按 Ctrl+C 停止监控")
        print(f"🔄 最后更新: {datetime.now().strftime('%H:%M:%S')}")
        
        self.last_size = file_size
        self.last_count = item_count
    
    def monitor_file(self, filename):
        """监控指定文件"""
        print(f"开始监控文件: {filename}")
        print("等待数据更新...")
        
        self.monitoring = True
        while self.monitoring:
            try:
                file_size, item_count = self.get_file_stats(filename)
                self.display_stats(filename, file_size, item_count)
                time.sleep(2)  # 每2秒更新一次
                
            except KeyboardInterrupt:
                self.monitoring = False
                print("\n监控已停止")
                break
            except Exception as e:
                print(f"监控出错: {e}")
                time.sleep(5)
    
    def auto_monitor(self):
        """自动监控最新文件"""
        print("🔍 自动查找最新数据文件...")
        
        # 等待文件出现
        filename = None
        for i in range(30):  # 等待30秒
            filename = self.find_latest_file()
            if filename:
                break
            print(f"⏳ 等待爬虫启动... ({i+1}/30)")
            time.sleep(1)
        
        if not filename:
            print("❌ 未找到数据文件，请确保爬虫正在运行")
            return
        
        print(f"✅ 找到文件: {filename}")
        self.monitor_file(filename)


def show_recent_data(filename, count=5):
    """显示最新的几条数据"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list) or len(data) == 0:
            print("暂无数据")
            return
        
        print(f"\n📋 最新 {min(count, len(data))} 条数据:")
        print("-" * 60)
        
        for i, item in enumerate(data[-count:], 1):
            title = item.get('title', '无标题')[:50]
            url = item.get('url', 'N/A')
            content_len = len(item.get('content', ''))
            crawl_time = item.get('crawl_time', 'N/A')
            
            print(f"{i}. {title}...")
            print(f"   🔗 {url}")
            print(f"   📊 {content_len} 字符 | ⏰ {crawl_time}")
            print()
        
    except Exception as e:
        print(f"读取数据失败: {e}")


def main():
    """主函数"""
    print("🔍 交通银行爬虫实时监控器")
    print("=" * 40)
    
    monitor = RealtimeMonitor()
    
    # 检查是否有现有文件
    existing_files = glob.glob('bankcomm_data_*.json')
    
    if existing_files:
        print("发现现有数据文件:")
        for i, f in enumerate(sorted(existing_files), 1):
            size = os.path.getsize(f)
            mtime = datetime.fromtimestamp(os.path.getmtime(f))
            print(f"  {i}. {f} ({size:,} bytes, {mtime.strftime('%H:%M:%S')})")
        
        print(f"\n选择操作:")
        print("1. 自动监控最新文件")
        print("2. 选择特定文件监控")
        print("3. 查看最新数据内容")
        print("4. 等待新的爬虫任务")
        
        choice = input("\n请选择 (1-4): ").strip()
        
        if choice == '1':
            monitor.auto_monitor()
        elif choice == '2':
            file_choice = input(f"选择文件 (1-{len(existing_files)}): ").strip()
            if file_choice.isdigit() and 1 <= int(file_choice) <= len(existing_files):
                selected_file = sorted(existing_files)[int(file_choice)-1]
                monitor.monitor_file(selected_file)
        elif choice == '3':
            latest_file = max(existing_files, key=os.path.getctime)
            show_recent_data(latest_file)
        elif choice == '4':
            monitor.auto_monitor()
        else:
            print("无效选择")
    else:
        print("未发现现有数据文件，等待爬虫启动...")
        monitor.auto_monitor()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 监控已停止，再见!")
    except Exception as e:
        print(f"\n❌ 程序出错: {e}")
