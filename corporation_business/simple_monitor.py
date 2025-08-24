#!/usr/bin/env python3
"""
简单的JSON文件监控器 - 实时显示文件内容变化
"""

import json
import os
import time
from datetime import datetime


def watch_json_file():
    """监控JSON文件的实时变化"""
    print("🔍 JSON文件实时监控器")
    print("=" * 40)
    
    # 查找最新的数据文件
    import glob
    json_files = glob.glob('bankcomm_data_*.json')
    
    if not json_files:
        print("❌ 未找到数据文件")
        print("请先启动爬虫: python start_crawler.py")
        return
    
    # 选择最新文件
    latest_file = max(json_files, key=os.path.getctime)
    print(f"📁 监控文件: {latest_file}")
    print("🔄 实时更新中...\n")
    
    last_count = 0
    
    try:
        while True:
            if os.path.exists(latest_file):
                try:
                    with open(latest_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    current_count = len(data) if isinstance(data, list) else 0
                    
                    # 如果有新数据
                    if current_count > last_count:
                        new_items = current_count - last_count
                        print(f"\n🆕 发现 {new_items} 条新数据! (总计: {current_count})")
                        
                        # 显示最新的数据
                        for i in range(last_count, current_count):
                            if i < len(data):
                                item = data[i]
                                title = item.get('title', '无标题')[:60]
                                url = item.get('url', '')
                                content_len = len(item.get('content', ''))
                                
                                print(f"📄 第 {i+1} 条:")
                                print(f"   标题: {title}...")
                                print(f"   链接: {url}")
                                print(f"   内容: {content_len} 字符")
                                print(f"   时间: {datetime.now().strftime('%H:%M:%S')}")
                                print("   " + "-" * 50)
                        
                        last_count = current_count
                    
                    # 显示当前状态
                    file_size = os.path.getsize(latest_file)
                    print(f"\r💾 当前: {current_count} 条 | {file_size:,} bytes | {datetime.now().strftime('%H:%M:%S')}", end='', flush=True)
                    
                except json.JSONDecodeError:
                    print(f"\r⏳ 文件正在写入中... {datetime.now().strftime('%H:%M:%S')}", end='', flush=True)
                except Exception as e:
                    print(f"\r❌ 读取错误: {e}", end='', flush=True)
            
            time.sleep(1)  # 每秒检查一次
            
    except KeyboardInterrupt:
        print(f"\n\n✅ 监控结束!")
        print(f"📊 最终统计: {last_count} 条数据")


if __name__ == "__main__":
    watch_json_file()
