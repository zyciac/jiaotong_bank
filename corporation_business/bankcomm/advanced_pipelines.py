# 高级实时写入Pipeline
import json
import logging
import os
import threading
from datetime import datetime
from itemadapter import ItemAdapter

logger = logging.getLogger(__name__)


class RealtimeJsonWriterPipeline:
    """实时JSON写入管道，支持线程安全的实时写入"""
    
    def __init__(self):
        self.items = []
        self.lock = threading.Lock()  # 线程锁确保写入安全
        
        # 生成时间戳文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.output_file = f'bankcomm_data_{timestamp}.json'
        self.temp_file = f'bankcomm_data_{timestamp}_temp.json'
        
        # 初始化文件
        self._init_files()
        logger.info(f"🔄 实时写入模式已启用，文件: {self.output_file}")
    
    def _init_files(self):
        """初始化JSON文件"""
        try:
            # 创建空的JSON数组文件
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
            
            # 创建临时文件用于安全写入
            with open(self.temp_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"初始化JSON文件失败: {e}")
    
    def _safe_write_to_file(self):
        """线程安全的文件写入"""
        try:
            # 先写入临时文件
            with open(self.temp_file, 'w', encoding='utf-8') as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
            
            # 成功后替换主文件
            if os.path.exists(self.temp_file):
                if os.path.exists(self.output_file):
                    os.remove(self.output_file)
                os.rename(self.temp_file, self.output_file)
                
        except Exception as e:
            logger.error(f"写入文件失败: {e}")
    
    def process_item(self, item, spider):
        """处理每个爬取的item并实时写入"""
        adapter = ItemAdapter(item)
        
        # 确保所有必需字段都存在
        if adapter.get('url') and adapter.get('content'):
            item_dict = dict(adapter)
            
            # 使用线程锁确保写入安全
            with self.lock:
                self.items.append(item_dict)
                
                # 实时写入文件
                self._safe_write_to_file()
            
            # 显示实时信息
            title = item_dict.get('title', '无标题')[:50]
            content_length = len(item_dict.get('content', ''))
            url = item_dict.get('url', '')
            
            # 控制台实时显示
            print(f"\n🆕 第 {len(self.items)} 条数据已保存:")
            print(f"   📄 标题: {title}...")
            print(f"   🔗 URL: {url}")
            print(f"   📊 内容: {content_length} 字符")
            print(f"   📁 文件: {self.output_file}")
            print(f"   ⏰ 时间: {datetime.now().strftime('%H:%M:%S')}")
            
            logger.info(f"✅ 已保存第 {len(self.items)} 条数据: {title}...")
            
        else:
            logger.warning(f"⚠️  跳过无效数据: {adapter.get('url')}")
        
        return item
    
    def close_spider(self, spider):
        """爬虫结束时的总结"""
        try:
            # 最终写入一次确保数据完整
            with self.lock:
                self._safe_write_to_file()
            
            # 清理临时文件
            if os.path.exists(self.temp_file):
                os.remove(self.temp_file)
            
            file_size = os.path.getsize(self.output_file) if os.path.exists(self.output_file) else 0
            
            print(f"\n" + "🎉" * 20)
            print(f"🎊 爬取任务圆满完成! 🎊")
            print(f"🎉" * 20)
            print(f"📁 最终文件: {self.output_file}")
            print(f"📊 数据条目: {len(self.items)} 条")
            print(f"💾 文件大小: {file_size:,} bytes")
            print(f"⏰ 完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🎉" * 20)
            
            logger.info(f"🎉 爬取完成! 总共保存 {len(self.items)} 条数据")
            
        except Exception as e:
            logger.error(f"保存最终数据失败: {e}")


class StreamingJsonWriterPipeline:
    """流式JSON写入Pipeline，每个item立即追加到文件"""
    
    def __init__(self):
        self.item_count = 0
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.output_file = f'bankcomm_data_{timestamp}.jsonl'  # JSONL格式，每行一个JSON
        
        # 初始化文件
        self._init_file()
        logger.info(f"📝 流式写入模式已启用，文件: {self.output_file}")
    
    def _init_file(self):
        """初始化文件"""
        try:
            # 创建空文件
            open(self.output_file, 'w', encoding='utf-8').close()
        except Exception as e:
            logger.error(f"初始化文件失败: {e}")
    
    def process_item(self, item, spider):
        """处理每个item并立即写入"""
        adapter = ItemAdapter(item)
        
        if adapter.get('url') and adapter.get('content'):
            self.item_count += 1
            item_dict = dict(adapter)
            
            try:
                # 立即追加到文件
                with open(self.output_file, 'a', encoding='utf-8') as f:
                    json.dump(item_dict, f, ensure_ascii=False)
                    f.write('\n')
                
                title = item_dict.get('title', '无标题')[:50]
                print(f"💾 第 {self.item_count} 条已写入: {title}...")
                
            except Exception as e:
                logger.error(f"写入失败: {e}")
        
        return item
    
    def close_spider(self, spider):
        """转换为标准JSON格式"""
        try:
            # 读取JSONL文件并转换为JSON数组
            items = []
            with open(self.output_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        items.append(json.loads(line))
            
            # 生成最终的JSON文件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            final_file = f'bankcomm_data_{timestamp}_final.json'
            
            with open(final_file, 'w', encoding='utf-8') as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
            
            print(f"\n✅ 转换完成:")
            print(f"   📝 流式文件: {self.output_file}")
            print(f"   📁 最终文件: {final_file}")
            print(f"   📊 数据条目: {len(items)} 条")
            
        except Exception as e:
            logger.error(f"转换文件失败: {e}")
