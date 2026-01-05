#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件 - 模型设置和参数配置
"""

import os
from dataclasses import dataclass
from typing import List


@dataclass
class Settings:
    """全局设置类"""
    
    # 向量数据库设置
    chroma_persist_dir: str = "chroma_store"
    
    # 文本模型设置
    text_model_name: str = "all-MiniLM-L6-v2"
    text_collection_name: str = "documents"
    
    # 图像模型设置
    image_model_name: str = "ViT-B/32"
    image_collection_name: str = "images"
    
    # 文献管理设置
    default_topics: List[str] = None
    max_text_length: int = 512
    
    # 文件路径设置
    papers_dir: str = "papers"
    images_dir: str = "images"
    
    def __post_init__(self):
        """初始化后处理"""
        if self.default_topics is None:
            self.default_topics = ["CV", "NLP", "RL", "其他"]
        
        # 创建必要的目录
        os.makedirs(self.papers_dir, exist_ok=True)
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs(self.chroma_persist_dir, exist_ok=True)
        
        # 创建主题子文件夹
        for topic in self.default_topics:
            topic_dir = os.path.join(self.papers_dir, topic)
            os.makedirs(topic_dir, exist_ok=True)