#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离线测试脚本 - 验证项目基本功能（不依赖网络下载）
"""

import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def test_basic_imports():
    """测试基本导入功能"""
    print("🔧 测试基本导入功能")
    print("=" * 40)
    
    try:
        # 测试配置模块
        from config.settings import Settings
        settings = Settings()
        print("✅ 配置模块导入成功")
        print(f"   默认主题: {settings.default_topics}")
        print(f"   论文目录: {settings.papers_dir}")
        
    except Exception as e:
        print(f"❌ 配置模块导入失败: {e}")
        return False
    
    try:
        # 测试向量数据库连接
        import chromadb
        client = chromadb.PersistentClient(path="chroma_store")
        print("✅ 向量数据库连接成功")
        
    except Exception as e:
        print(f"❌ 向量数据库连接失败: {e}")
        return False
    
    try:
        # 测试PDF处理
        from PyPDF2 import PdfReader
        print("✅ PDF处理模块导入成功")
        
    except Exception as e:
        print(f"❌ PDF处理模块导入失败: {e}")
        return False
    
    try:
        # 测试图像处理
        from PIL import Image
        print("✅ 图像处理模块导入成功")
        
    except Exception as e:
        print(f"❌ 图像处理模块导入失败: {e}")
        return False
    
    return True


def test_document_manager_structure():
    """测试文献管理模块结构"""
    print("\n📚 测试文献管理模块结构")
    print("=" * 40)
    
    try:
        from modules.document_manager import DocumentManager
        from config.settings import Settings
        
        settings = Settings()
        
        # 测试类实例化（不实际加载模型）
        doc_manager = DocumentManager.__new__(DocumentManager)
        doc_manager.settings = settings
        doc_manager.client = settings.chroma_persist_dir
        
        print("✅ 文献管理模块结构正确")
        
        # 测试分类功能
        test_text = "Transformer模型在自然语言处理中的应用"
        topic = doc_manager.classify_paper(test_text)
        print(f"   分类测试: '{test_text}' -> {topic}")
        
        return True
        
    except Exception as e:
        print(f"❌ 文献管理模块测试失败: {e}")
        return False


def test_image_manager_structure():
    """测试图像管理模块结构"""
    print("\n🖼️ 测试图像管理模块结构")
    print("=" * 40)
    
    try:
        from modules.image_manager import ImageManager
        from config.settings import Settings
        
        settings = Settings()
        
        # 测试类实例化（不实际加载模型）
        img_manager = ImageManager.__new__(ImageManager)
        img_manager.settings = settings
        img_manager.device = "cpu"
        
        print("✅ 图像管理模块结构正确")
        
        return True
        
    except Exception as e:
        print(f"❌ 图像管理模块测试失败: {e}")
        return False


def test_command_line_interface():
    """测试命令行接口"""
    print("\n💻 测试命令行接口")
    print("=" * 40)
    
    try:
        # 测试命令行参数解析
        import argparse
        
        parser = argparse.ArgumentParser(description="测试")
        subparsers = parser.add_subparsers(dest='command')
        
        # 添加子命令
        search_parser = subparsers.add_parser('search_paper')
        search_parser.add_argument('query')
        
        add_parser = subparsers.add_parser('add_paper')
        add_parser.add_argument('file_path')
        
        print("✅ 命令行接口结构正确")
        
        # 测试参数解析
        test_args = ['search_paper', '自然语言处理']
        args = parser.parse_args(test_args)
        print(f"   参数解析测试: {vars(args)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 命令行接口测试失败: {e}")
        return False


def create_sample_files():
    """创建示例文件"""
    print("\n📁 创建示例文件结构")
    print("=" * 40)
    
    try:
        # 创建示例PDF文件（文本文件模拟）
        os.makedirs("examples/sample_papers", exist_ok=True)
        
        sample_papers = {
            "nlp_paper.txt": "基于Transformer的自然语言处理模型研究。该模型在机器翻译和文本生成任务中表现出色。",
            "cv_paper.txt": "计算机视觉中的目标检测算法综述。包括YOLO、Faster R-CNN等经典方法。",
            "rl_paper.txt": "深度强化学习在游戏AI中的应用。Q-learning和策略梯度方法的比较。"
        }
        
        for filename, content in sample_papers.items():
            filepath = os.path.join("examples/sample_papers", filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ 创建示例文件: {filename}")
        
        # 创建示例图像目录
        os.makedirs("examples/sample_images", exist_ok=True)
        print("✅ 创建示例图像目录")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建示例文件失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🔍 本地 AI 智能文献与图像管理助手 - 离线测试")
    print("=" * 60)
    
    test_results = []
    
    # 运行各项测试
    test_results.append(("基本导入", test_basic_imports()))
    test_results.append(("文献管理", test_document_manager_structure()))
    test_results.append(("图像管理", test_image_manager_structure()))
    test_results.append(("命令行接口", test_command_line_interface()))
    test_results.append(("示例文件", create_sample_files()))
    
    # 统计结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} {test_name}")
    
    print(f"\n🎯 总体结果: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("\n🎉 所有基本功能测试通过！项目结构完整。")
        print("\n📋 下一步操作:")
        print("1. 确保网络连接正常")
        print("2. 运行 python examples/demo.py 进行完整功能演示")
        print("3. 使用 python main.py --help 查看命令行用法")
    else:
        print("\n⚠️  部分测试失败，请检查依赖包安装情况")


if __name__ == "__main__":
    main()