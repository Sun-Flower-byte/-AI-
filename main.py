#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地 AI 智能文献与图像管理助手
Local Multimodal AI Agent

统一入口文件，支持命令行调用核心功能
"""

import argparse
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.document_manager import DocumentManager
from modules.image_manager import ImageManager
from config.settings import Settings


def main():
    """主函数 - 命令行接口"""
    parser = argparse.ArgumentParser(
        description="本地 AI 智能文献与图像管理助手",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py add_paper papers/transformer.pdf --topics "NLP,深度学习"
  python main.py search_paper "Transformer的核心架构是什么"
  python main.py search_image "海边的日落"
  python main.py organize_papers papers/
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 添加论文命令
    add_paper_parser = subparsers.add_parser('add_paper', help='添加并分类论文')
    add_paper_parser.add_argument('file_path', help='PDF文件路径')
    add_paper_parser.add_argument('--topics', help='主题列表（逗号分隔）', default="")
    
    # 搜索论文命令
    search_paper_parser = subparsers.add_parser('search_paper', help='语义搜索论文')
    search_paper_parser.add_argument('query', help='搜索查询')
    search_paper_parser.add_argument('--limit', type=int, default=5, help='返回结果数量')
    
    # 整理论文命令
    organize_paper_parser = subparsers.add_parser('organize_papers', help='批量整理论文文件夹')
    organize_paper_parser.add_argument('folder_path', help='论文文件夹路径')
    organize_paper_parser.add_argument('--topics', help='主题列表（逗号分隔）', default="")
    
    # 搜索图像命令
    search_image_parser = subparsers.add_parser('search_image', help='以文搜图')
    search_image_parser.add_argument('query', help='图像描述')
    search_image_parser.add_argument('--limit', type=int, default=5, help='返回结果数量')
    
    # 添加图像命令
    add_image_parser = subparsers.add_parser('add_image', help='添加图像到索引')
    add_image_parser.add_argument('file_path', help='图像文件路径')
    
    # 批量添加图像命令
    add_images_parser = subparsers.add_parser('add_images', help='批量添加图像')
    add_images_parser.add_argument('folder_path', help='图像文件夹路径')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 初始化设置
    settings = Settings()
    
    try:
        if args.command == 'add_paper':
            doc_manager = DocumentManager(settings)
            result = doc_manager.add_paper(args.file_path, args.topics.split(',') if args.topics else [])
            print(f"✅ 论文添加成功: {result}")
            
        elif args.command == 'search_paper':
            doc_manager = DocumentManager(settings)
            results = doc_manager.search_papers(args.query, args.limit)
            print(f"\n📚 搜索论文: '{args.query}'")
            print("=" * 50)
            for i, result in enumerate(results, 1):
                print(f"{i}. {result['file_path']}")
                print(f"   相似度: {result['similarity']:.4f}")
                if 'snippet' in result:
                    print(f"   片段: {result['snippet'][:100]}...")
                print()
                
        elif args.command == 'organize_papers':
            doc_manager = DocumentManager(settings)
            topics = args.topics.split(',') if args.topics else []
            results = doc_manager.organize_folder(args.folder_path, topics)
            print(f"\n📂 批量整理完成: {args.folder_path}")
            print("=" * 50)
            for topic, files in results.items():
                print(f"📁 {topic}: {len(files)} 个文件")
                for file in files:
                    print(f"   - {file}")
                print()
                
        elif args.command == 'search_image':
            img_manager = ImageManager(settings)
            results = img_manager.search_images(args.query, args.limit)
            print(f"\n🖼️ 搜索图像: '{args.query}'")
            print("=" * 50)
            for i, result in enumerate(results, 1):
                print(f"{i}. {result['file_path']}")
                print(f"   相似度: {result['similarity']:.4f}")
                print()
                
        elif args.command == 'add_image':
            img_manager = ImageManager(settings)
            result = img_manager.add_image(args.file_path)
            print(f"✅ 图像添加成功: {result}")
            
        elif args.command == 'add_images':
            img_manager = ImageManager(settings)
            results = img_manager.add_images_from_folder(args.folder_path)
            print(f"✅ 批量添加图像完成: 共添加 {len(results)} 张图像")
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()