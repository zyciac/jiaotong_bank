# Define your item pipelines here
import json
import logging
import os
from datetime import datetime
from itemadapter import ItemAdapter

logger = logging.getLogger(__name__)


class JsonWriterPipeline:
    """JSON写入管道，支持实时写入"""
    
    def __init__(self):
        self.items = []
        # 生成时间戳文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.output_file = f'bankcomm_data_{timestamp}.json'
        
        # 初始化空的JSON文件
        self._init_json_file()
        logger.info(f"实时写入模式已启用，文件: {self.output_file}")
    
    def _init_json_file(self):
        """初始化JSON文件"""
        try:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"初始化JSON文件失败: {e}")
    
    def _write_to_file(self):
        """实时写入数据到JSON文件"""
        try:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"写入文件失败: {e}")
    
    def process_item(self, item, spider):
        """处理每个爬取的item并实时写入"""
        adapter = ItemAdapter(item)
        
        # 确保所有必需字段都存在
        if adapter.get('url') and adapter.get('content'):
            item_dict = dict(adapter)
            self.items.append(item_dict)
            
            # 实时写入文件
            self._write_to_file()
            
            # 显示实时信息
            title = item_dict.get('title', '无标题')[:50]
            content_length = len(item_dict.get('content', ''))
            
            logger.info(f"✅ 已保存第 {len(self.items)} 条数据: {title}... (内容长度: {content_length})")
            print(f"📄 第 {len(self.items)} 条: {title}... ({content_length} 字符)")
            
        else:
            logger.warning(f"⚠️  跳过无效数据: {adapter.get('url')}")
        
        return item
    
    def close_spider(self, spider):
        """爬虫结束时的总结"""
        try:
            # 最终写入一次确保数据完整
            self._write_to_file()
            
            file_size = os.path.getsize(self.output_file) if os.path.exists(self.output_file) else 0
            
            logger.info(f"🎉 爬取完成! 总共保存 {len(self.items)} 条数据到 {self.output_file}")
            
            print(f"\n" + "=" * 60)
            print(f"🎉 爬取任务完成!")
            print(f"📁 保存文件: {self.output_file}")
            print(f"📊 数据条目: {len(self.items)}")
            print(f"💾 文件大小: {file_size:,} bytes")
            print(f"⏰ 完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 60)
            
        except Exception as e:
            logger.error(f"保存最终数据失败: {e}")
