#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能文献管理模块
实现PDF处理、语义搜索、自动分类功能
"""

import os
import re
import shutil
from typing import List, Dict, Any
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer
from PyPDF2 import PdfReader

from config.settings import Settings


class DocumentManager:
    """智能文献管理器"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.text_model = SentenceTransformer(settings.text_model_name)
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self.collection = self._get_collection()
    
    def _get_collection(self):
        """获取或创建文本集合"""
        return self.client.get_or_create_collection(
            name=self.settings.text_collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """从PDF文件中提取文本"""
        try:
            with open(pdf_path, 'rb') as file:
                reader = PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                
                # 清理文本
                text = re.sub(r'\s+', ' ', text)  # 去除多余空格
                text = text.strip()
                
                return text[:self.settings.max_text_length] if text else ""
                
        except Exception as e:
            raise Exception(f"提取PDF文本失败: {e}")
    
    def classify_paper(self, text: str, available_topics: List[str] = None) -> str:
        """根据文本内容自动分类论文"""
        if available_topics is None:
            available_topics = self.settings.default_topics
        
        # 简单的关键词匹配分类
        text_lower = text.lower()
        
        # 定义主题关键词
        topic_keywords = {
            "CV": ["computer vision", "图像处理", "目标检测", "语义分割", "cnn", "resnet", "yolo"],
            "NLP": ["natural language processing", "transformer", "bert", "gpt", "语言模型", "文本分类"],
            "RL": ["reinforcement learning", "强化学习", "q-learning", "policy gradient", "马尔可夫"]
        }
        
        # 计算每个主题的匹配分数
        scores = {}
        for topic in available_topics:
            if topic == "其他":
                scores[topic] = 0
                continue
                
            keywords = topic_keywords.get(topic, [])
            score = sum(1 for keyword in keywords if keyword in text_lower)
            scores[topic] = score
        
        # 选择分数最高的主题，如果都为0则归为"其他"
        best_topic = max(scores, key=scores.get)
        return best_topic if scores[best_topic] > 0 else "其他"
    
    def add_paper(self, pdf_path: str, topics: List[str] = None) -> Dict[str, Any]:
        """添加论文到系统并自动分类"""
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        # 提取文本
        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            raise ValueError("无法从PDF中提取有效文本")
        
        # 自动分类
        if topics:
            topic = self.classify_paper(text, topics)
        else:
            topic = self.classify_paper(text)
        
        # 生成嵌入向量
        embedding = self.text_model.encode([text], normalize_embeddings=True)[0].tolist()
        
        # 生成唯一ID
        file_id = f"doc_{Path(pdf_path).stem}"
        
        # 移动到对应主题文件夹
        target_dir = os.path.join(self.settings.papers_dir, topic)
        target_path = os.path.join(target_dir, os.path.basename(pdf_path))
        
        # 如果文件不在目标位置，则复制过去
        if os.path.abspath(pdf_path) != os.path.abspath(target_path):
            shutil.copy2(pdf_path, target_path)
        
        # 存储到向量数据库
        self.collection.add(
            ids=[file_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[{
                "type": "document",
                "file_path": target_path,
                "topic": topic,
                "original_path": pdf_path
            }]
        )
        
        return {
            "file_id": file_id,
            "file_path": target_path,
            "topic": topic,
            "text_length": len(text)
        }
    
    def search_papers(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """语义搜索论文"""
        # 生成查询嵌入
        query_embedding = self.text_model.encode([query], normalize_embeddings=True)[0].tolist()
        
        # 在向量数据库中搜索
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            include=["metadatas", "documents", "distances"]
        )
        
        # 格式化结果
        formatted_results = []
        for i in range(len(results["ids"][0])):
            metadata = results["metadatas"][0][i]
            document = results["documents"][0][i]
            distance = results["distances"][0][i]
            
            # 计算相似度（1 - 距离）
            similarity = 1 - distance
            
            # 生成文本片段
            snippet = self._generate_snippet(document, query)
            
            formatted_results.append({
                "file_path": metadata["file_path"],
                "topic": metadata["topic"],
                "similarity": similarity,
                "snippet": snippet,
                "full_text": document[:500] + "..." if len(document) > 500 else document
            })
        
        return formatted_results
    
    def _generate_snippet(self, text: str, query: str, snippet_length: int = 200) -> str:
        """生成包含查询关键词的文本片段"""
        # 简单的片段生成：找到包含查询词的句子
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            if query.lower() in sentence.lower():
                # 返回包含查询词的句子
                return sentence.strip()[:snippet_length]
        
        # 如果没有找到包含查询词的句子，返回开头部分
        return text[:snippet_length] + "..."
    
    def organize_folder(self, folder_path: str, topics: List[str] = None) -> Dict[str, List[str]]:
        """批量整理论文文件夹"""
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"文件夹不存在: {folder_path}")
        
        results = {}
        
        # 扫描文件夹中的PDF文件
        pdf_files = []
        for file in os.listdir(folder_path):
            if file.lower().endswith('.pdf'):
                pdf_files.append(os.path.join(folder_path, file))
        
        print(f"📂 发现 {len(pdf_files)} 个PDF文件，开始分类整理...")
        
        for pdf_file in pdf_files:
            try:
                result = self.add_paper(pdf_file, topics)
                topic = result["topic"]
                
                if topic not in results:
                    results[topic] = []
                results[topic].append(result["file_path"])
                
                print(f"✅ 已分类: {os.path.basename(pdf_file)} -> {topic}")
                
            except Exception as e:
                print(f"❌ 处理失败: {os.path.basename(pdf_file)} - {e}")
        
        return results
    
    def get_file_index(self, query: str = None) -> List[Dict[str, Any]]:
        """获取文件索引（支持按条件过滤）"""
        if query:
            # 如果有查询条件，进行搜索
            return self.search_papers(query, limit=100)
        else:
            # 获取所有文档
            results = self.collection.get(
                include=["metadatas", "documents"]
            )
            
            file_list = []
            for i in range(len(results["ids"])):
                metadata = results["metadatas"][i]
                file_list.append({
                    "file_path": metadata["file_path"],
                    "topic": metadata["topic"]
                })
            
            return file_list