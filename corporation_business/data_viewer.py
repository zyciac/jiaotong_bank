#!/usr/bin/env python3
"""
数据查看器：用于查看和分析爬取结果
"""

import json
import os
from datetime import datetime


def load_data(filename=None):
    """加载爬取数据"""
    if filename is None:
        # 自动查找最新的数据文件
        import glob
        json_files = glob.glob('bankcomm_data_*.json')
        if json_files:
            filename = max(json_files, key=os.path.getctime)
            print(f"自动选择最新文件: {filename}")
        else:
            # 回退到默认文件名
            filename = 'bankcomm_data.json'
    
    if not os.path.exists(filename):
        print(f"数据文件 {filename} 不存在")
        # 列出所有可用的数据文件
        import glob
        json_files = glob.glob('bankcomm_data*.json')
        if json_files:
            print("可用的数据文件:")
            for f in sorted(json_files):
                print(f"  - {f}")
        return None
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"读取数据文件失败: {e}")
        return None


def analyze_data(data):
    """分析数据"""
    if not data:
        return
    
    print("=" * 60)
    print("数据分析报告")
    print("=" * 60)
    
    total_items = len(data)
    print(f"总爬取条目数: {total_items}")
    
    if total_items == 0:
        print("没有爬取到数据")
        return
    
    # 统计有标题和内容的条目
    items_with_title = sum(1 for item in data if item.get('title'))
    items_with_content = sum(1 for item in data if item.get('content'))
    
    print(f"有标题的条目: {items_with_title} ({items_with_title/total_items*100:.1f}%)")
    print(f"有内容的条目: {items_with_content} ({items_with_content/total_items*100:.1f}%)")
    
    # 统计内容长度
    content_lengths = [len(item.get('content', '')) for item in data]
    if content_lengths:
        avg_length = sum(content_lengths) / len(content_lengths)
        max_length = max(content_lengths)
        min_length = min(content_lengths)
        
        print(f"平均内容长度: {avg_length:.0f} 字符")
        print(f"最长内容: {max_length} 字符")
        print(f"最短内容: {min_length} 字符")
    
    # 统计URL域名
    unique_urls = set(item.get('url', '') for item in data)
    print(f"唯一URL数量: {len(unique_urls)}")
    
    print("\n" + "=" * 60)


def display_samples(data, count=3):
    """显示样本数据"""
    if not data:
        return
    
    print("样本数据:")
    print("-" * 60)
    
    for i, item in enumerate(data[:count]):
        print(f"\n样本 {i+1}:")
        print(f"URL: {item.get('url', 'N/A')}")
        print(f"标题: {item.get('title', 'N/A')[:100]}...")
        print(f"内容长度: {len(item.get('content', ''))} 字符")
        print(f"爬取时间: {item.get('crawl_time', 'N/A')}")
        
        content = item.get('content', '')
        if content:
            print(f"内容预览: {content[:200]}...")
        print("-" * 60)


def search_data(data, keyword):
    """搜索数据"""
    if not data:
        return
    
    results = []
    for item in data:
        title = item.get('title', '')
        content = item.get('content', '')
        
        if keyword.lower() in title.lower() or keyword.lower() in content.lower():
            results.append(item)
    
    print(f"\n搜索 '{keyword}' 的结果: {len(results)} 条")
    
    if results:
        display_samples(results, min(5, len(results)))


def export_summary(data, filename='summary.txt'):
    """导出摘要"""
    if not data:
        return
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("交通银行网站爬取摘要\n")
            f.write("=" * 40 + "\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"总条目数: {len(data)}\n\n")
            
            for i, item in enumerate(data, 1):
                f.write(f"{i}. {item.get('title', '无标题')}\n")
                f.write(f"   URL: {item.get('url', 'N/A')}\n")
                f.write(f"   内容长度: {len(item.get('content', ''))} 字符\n")
                f.write(f"   时间: {item.get('crawl_time', 'N/A')}\n\n")
        
        print(f"摘要已导出到 {filename}")
    except Exception as e:
        print(f"导出摘要失败: {e}")


def main():
    """主函数"""
    print("交通银行爬虫数据查看器")
    print("=" * 40)
    
    # 列出可用文件
    import glob
    json_files = glob.glob('bankcomm_data*.json')
    if json_files:
        print("发现数据文件:")
        for i, f in enumerate(sorted(json_files), 1):
            size = os.path.getsize(f)
            mtime = os.path.getmtime(f)
            mtime_str = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
            print(f"  {i}. {f} ({size:,} bytes, {mtime_str})")
        
        choice = input(f"\n选择文件 (1-{len(json_files)}) 或回车使用最新: ").strip()
        
        if choice.isdigit() and 1 <= int(choice) <= len(json_files):
            selected_file = sorted(json_files)[int(choice)-1]
            data = load_data(selected_file)
        else:
            data = load_data()  # 自动选择最新文件
    else:
        data = load_data()
    
    if data is None:
        return
    
    while True:
        print("\n选择操作:")
        print("1. 数据分析")
        print("2. 查看样本")
        print("3. 搜索数据")
        print("4. 导出摘要")
        print("5. 退出")
        
        choice = input("\n请输入选择 (1-5): ").strip()
        
        if choice == '1':
            analyze_data(data)
        elif choice == '2':
            count = input("显示样本数量 (默认3): ").strip()
            try:
                count = int(count) if count else 3
            except ValueError:
                count = 3
            display_samples(data, count)
        elif choice == '3':
            keyword = input("输入搜索关键词: ").strip()
            if keyword:
                search_data(data, keyword)
        elif choice == '4':
            export_summary(data)
        elif choice == '5':
            print("再见!")
            break
        else:
            print("无效选择，请重试")


if __name__ == "__main__":
    main()
