#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能图像管理模块
实现以文搜图功能
"""

import os
import glob
from typing import List, Dict, Any
from pathlib import Path

import torch
import chromadb
import clip
from PIL import Image

from config.settings import Settings


class ImageManager:
    """智能图像管理器"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model, self.preprocess = self._load_clip_model()
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self.collection = self._get_collection()
    
    def _load_clip_model(self):
        """加载CLIP模型"""
        try:
            model, preprocess = clip.load(self.settings.image_model_name, device=self.device)
            model.eval()
            return model, preprocess
        except Exception as e:
            raise Exception(f"加载CLIP模型失败: {e}")
    
    def _get_collection(self):
        """获取或创建图像集合"""
        return self.client.get_or_create_collection(
            name=self.settings.image_collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def embed_image(self, image_path: str) -> List[float]:
        """生成图像嵌入向量"""
        try:
            image = Image.open(image_path).convert("RGB")
            
            with torch.no_grad():
                # 预处理图像
                image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
                
                # 生成嵌入向量
                features = self.model.encode_image(image_tensor)
                
                # 归一化
                features = features / features.norm(dim=-1, keepdim=True)
                
            return features.squeeze(0).detach().cpu().numpy().tolist()
            
        except Exception as e:
            raise Exception(f"处理图像失败 {image_path}: {e}")
    
    def embed_text(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        try:
            with torch.no_grad():
                # 对文本进行编码
                text_tokens = clip.tokenize([text]).to(self.device)
                
                # 生成文本嵌入
                text_features = self.model.encode_text(text_tokens)
                
                # 归一化
                text_features = text_features / text_features.norm(dim=-1, keepdim=True)
                
            return text_features.squeeze(0).detach().cpu().numpy().tolist()
            
        except Exception as e:
            raise Exception(f"处理文本失败: {e}")
    
    def add_image(self, image_path: str) -> Dict[str, Any]:
        """添加单张图像到索引"""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        # 检查文件类型
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
        if Path(image_path).suffix.lower() not in valid_extensions:
            raise ValueError(f"不支持的图像格式: {image_path}")
        
        # 生成图像嵌入
        embedding = self.embed_image(image_path)
        
        # 生成唯一ID
        file_id = f"img_{Path(image_path).stem}"
        
        # 复制到图像目录
        target_path = os.path.join(self.settings.images_dir, os.path.basename(image_path))
        if os.path.abspath(image_path) != os.path.abspath(target_path):
            import shutil
            shutil.copy2(image_path, target_path)
        
        # 存储到向量数据库
        self.collection.add(
            ids=[file_id],
            embeddings=[embedding],
            documents=[target_path],
            metadatas=[{
                "type": "image",
                "file_path": target_path,
                "original_path": image_path
            }]
        )
        
        return {
            "file_id": file_id,
            "file_path": target_path,
            "embedding_size": len(embedding)
        }
    
    def add_images_from_folder(self, folder_path: str) -> List[Dict[str, Any]]:
        """批量添加文件夹中的图像"""
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"文件夹不存在: {folder_path}")
        
        # 支持的图像格式
        image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.tiff', '*.webp']
        
        image_files = []
        for extension in image_extensions:
            pattern = os.path.join(folder_path, extension)
            image_files.extend(glob.glob(pattern))
            image_files.extend(glob.glob(pattern.upper()))
        
        print(f"🖼️ 发现 {len(image_files)} 张图像，开始处理...")
        
        results = []
        for image_file in image_files:
            try:
                result = self.add_image(image_file)
                results.append(result)
                print(f"✅ 已添加: {os.path.basename(image_file)}")
                
            except Exception as e:
                print(f"❌ 处理失败: {os.path.basename(image_file)} - {e}")
        
        return results
    
    def search_images(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """以文搜图 - 根据文本描述搜索图像"""
        # 生成文本嵌入
        query_embedding = self.embed_text(query)
        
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
            
            formatted_results.append({
                "file_path": metadata["file_path"],
                "similarity": similarity,
                "original_path": metadata.get("original_path", "")
            })
        
        return formatted_results
    
    def get_image_index(self) -> List[Dict[str, Any]]:
        """获取图像索引"""
        results = self.collection.get(
            include=["metadatas", "documents"]
        )
        
        image_list = []
        for i in range(len(results["ids"])):
            metadata = results["metadatas"][i]
            image_list.append({
                "file_path": metadata["file_path"],
                "original_path": metadata.get("original_path", "")
            })
        
        return image_list
    
    def test_model(self) -> Dict[str, Any]:
        """测试模型功能"""
        try:
            # 测试文本编码
            test_text = "一只猫在沙发上"
            text_embedding = self.embed_text(test_text)
            
            # 测试图像编码（使用一个简单的测试图像）
            # 创建一个简单的测试图像
            test_image = Image.new('RGB', (224, 224), color='red')
            test_image_path = os.path.join(self.settings.images_dir, "test_image.png")
            test_image.save(test_image_path)
            
            image_embedding = self.embed_image(test_image_path)
            
            # 清理测试文件
            if os.path.exists(test_image_path):
                os.remove(test_image_path)
            
            return {
                "status": "success",
                "text_embedding_size": len(text_embedding),
                "image_embedding_size": len(image_embedding),
                "device": str(self.device)
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }