#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示脚本 - 展示智能文献和图像管理功能
"""

import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.document_manager import DocumentManager
from modules.image_manager import ImageManager
from config.settings import Settings


def demo_document_management():
    """演示文献管理功能"""
    print("📚 智能文献管理演示")
    print("=" * 50)
    
    settings = Settings()
    doc_manager = DocumentManager(settings)
    
    # 1. 测试PDF文本提取
    print("1. PDF文本提取测试")
    # 创建一个简单的测试PDF（这里用文本文件模拟）
    test_pdf_content = """
    基于Transformer的深度学习模型在自然语言处理领域取得了重大突破。
    Transformer模型的核心是自注意力机制，它能够有效处理长距离依赖关系。
    该模型在机器翻译、文本生成等任务中表现出色。
    """
    
    test_pdf_path = os.path.join("examples", "test_nlp.pdf")
    os.makedirs(os.path.dirname(test_pdf_path), exist_ok=True)
    
    # 由于没有真实的PDF，这里模拟提取文本
    print(f"   模拟PDF内容: {test_pdf_content[:100]}...")
    
    # 2. 测试分类功能
    print("\n2. 论文自动分类测试")
    topic = doc_manager.classify_paper(test_pdf_content)
    print(f"   分类结果: {topic}")
    
    # 3. 测试语义搜索
    print("\n3. 语义搜索测试")
    # 先添加一些测试文档到向量数据库
    test_docs = [
        "Transformer模型在NLP领域的应用",
        "计算机视觉中的目标检测算法",
        "强化学习在游戏AI中的应用",
        "深度学习模型优化方法"
    ]
    
    for i, doc in enumerate(test_docs):
        doc_manager.collection.add(
            ids=[f"test_doc_{i}"],
            documents=[doc],
            metadatas=[{"type": "test", "file_path": f"test_{i}.txt", "topic": "测试"}]
        )
    
    # 搜索测试
    query = "自然语言处理模型"
    results = doc_manager.search_papers(query, limit=3)
    print(f"   搜索查询: '{query}'")
    for j, result in enumerate(results, 1):
        print(f"   {j}. {result.get('snippet', result.get('full_text', 'N/A'))}")
    
    print("\n✅ 文献管理演示完成")


def demo_image_management():
    """演示图像管理功能"""
    print("\n🖼️ 智能图像管理演示")
    print("=" * 50)
    
    settings = Settings()
    img_manager = ImageManager(settings)
    
    # 1. 测试模型加载
    print("1. CLIP模型测试")
    test_result = img_manager.test_model()
    print(f"   模型状态: {test_result['status']}")
    print(f"   运行设备: {test_result['device']}")
    
    # 2. 测试文本编码
    print("\n2. 文本编码测试")
    test_text = "海边的日落"
    text_embedding = img_manager.embed_text(test_text)
    print(f"   文本: '{test_text}'")
    print(f"   嵌入向量维度: {len(text_embedding)}")
    
    # 3. 测试图像搜索（模拟）
    print("\n3. 以文搜图测试")
    # 添加一些测试图像数据
    test_images = [
        "海边日落的美丽景色",
        "城市夜景灯光璀璨",
        "森林中的清晨阳光",
        "雪山上的蓝天白云"
    ]
    
    for i, img_desc in enumerate(test_images):
        # 模拟图像嵌入（使用文本嵌入代替）
        img_embedding = img_manager.embed_text(img_desc)
        img_manager.collection.add(
            ids=[f"test_img_{i}"],
            embeddings=[img_embedding],
            documents=[img_desc],
            metadatas=[{"type": "test", "file_path": f"test_image_{i}.jpg", "description": img_desc}]
        )
    
    # 搜索测试
    search_query = "美丽的自然风景"
    results = img_manager.search_images(search_query, limit=3)
    print(f"   搜索查询: '{search_query}'")
    for j, result in enumerate(results, 1):
        print(f"   {j}. {result.get('file_path', 'N/A')} (相似度: {result['similarity']:.4f})")
    
    print("\n✅ 图像管理演示完成")


def main():
    """主演示函数"""
    print("🚀 本地 AI 智能文献与图像管理助手演示")
    print("=" * 60)
    
    try:
        demo_document_management()
        demo_image_management()
        
        print("\n" + "=" * 60)
        print("🎉 所有演示功能测试完成！")
        print("\n📋 下一步操作建议:")
        print("1. 准备真实的PDF文献文件进行测试")
        print("2. 准备图像文件进行以文搜图测试")
        print("3. 使用命令行接口体验完整功能")
        
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")
        print("💡 请检查依赖包是否安装完整")


if __name__ == "__main__":
    main()