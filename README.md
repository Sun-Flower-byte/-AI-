# 本地 AI 智能文献与图像管理助手

## 项目简介与核心功能列表

本项目是一个基于 Python 的本地多模态 AI 智能助手，旨在解决本地大量文献和图像素材管理困难的问题。不同于传统的文件名搜索，本项目利用多模态神经网络技术，实现对内容的**语义搜索**和**自动分类**。

### 核心功能

#### 智能文献管理
- **语义搜索**: 支持使用自然语言提问（如"Transformer 的核心架构是什么？"），基于语义理解返回最相关的论文文件
- **自动分类与整理**: 根据论文内容自动分类到指定主题文件夹（CV、NLP、RL等）
- **批量整理**: 支持对现有文件夹进行"一键整理"，自动扫描并归档所有PDF文件

#### 智能图像管理
- **以文搜图**: 通过自然语言描述（如"海边的日落"）查找本地图片库中最匹配的图像
- **图像索引**: 支持批量添加图像到向量数据库，建立高效的图像检索系统

## 环境配置与依赖安装说明

### 环境要求
- **操作系统**: Windows / macOS / Linux
- **Python 版本**: Python 3.8 及以上
- **内存**: 建议 8GB 及以上

### 安装步骤

1. **创建并激活虚拟环境**（推荐）:
   ```bash
   conda create -n multi python=3.8
   conda activate multi
   ```

2. **安装依赖包**:
   ```bash
   pip install -r requirements.txt
   ```

3. **验证安装**:
   ```bash
   python test_offline.py
   ```

### requirements.txt 依赖包列表
- sentence-transformers>=2.2.0
- chromadb>=0.4.0
- torch>=2.0.0
- torchvision>=0.15.0
- openai-clip>=1.0.0
- PyPDF2>=3.0.0
- Pillow>=10.0.0
- numpy>=1.21.0
- tqdm>=4.64.0

## 详细的使用说明

### 命令行接口使用示例

项目提供统一的命令行接口，通过 `main.py` 文件调用：

```bash
# 查看帮助信息
python main.py --help

# 添加并分类单篇论文
python main.py add_paper path/to/paper.pdf --topics "NLP,CV"

# 语义搜索论文（返回最相关的5篇）
python main.py search_paper "Transformer的核心架构是什么" --limit 5

# 批量整理论文文件夹
python main.py organize_papers path/to/papers/folder --topics "NLP,RL,CV"

# 以文搜图（返回最匹配的3张图像）
python main.py search_image "海边的日落" --limit 3

# 添加单张图像到索引
python main.py add_image path/to/image.jpg

# 批量添加图像文件夹
python main.py add_images path/to/images/folder
```

### 功能演示

运行演示脚本查看完整功能：
```bash
python examples/demo.py
```

**演示结果截图：**

**图1：智能文献管理演示结果**
![智能文献管理演示](examples/result_1.png)

**图2：智能图像管理演示结果**  
![智能图像管理演示](examples/result_2.png)

演示脚本将展示以下功能：
- PDF文本提取与自动分类
- 语义搜索论文内容
- CLIP模型加载与文本编码
- 以文搜图功能测试

### 项目结构说明

```
Experiment2/
├── main.py                    # 主入口文件（命令行接口）
├── requirements.txt           # 依赖包列表
├── test_offline.py           # 离线测试脚本
├── config/                   # 配置文件目录
│   └── settings.py           # 全局设置（模型配置、路径设置等）
├── modules/                  # 核心功能模块
│   ├── document_manager.py   # 文献管理模块（PDF处理、语义搜索、分类）
│   └── image_manager.py      # 图像管理模块（以文搜图、图像索引）
├── examples/                 # 示例文件目录
│   ├── demo.py              # 功能演示脚本
│   ├── sample_papers/       # 示例论文文本文件
│   └── sample_images/       # 示例图像文件
├── papers/                   # 论文存储目录（自动创建）
│   ├── CV/                  # 计算机视觉主题
│   ├── NLP/                 # 自然语言处理主题
│   ├── RL/                  # 强化学习主题
│   └── 其他/                # 其他主题
├── images/                   # 图像存储目录（自动创建）
└── chroma_store/            # 向量数据库存储目录
```

## 技术选型说明

### 核心模型与数据库

#### 文本处理
- **文本嵌入模型**: `sentence-transformers/all-MiniLM-L6-v2`
  - 轻量级 Sentence-BERT 模型，专门为语义相似度搜索优化
  - 支持多语言文本嵌入，内存占用小，推理速度快
  - 生成384维的文本向量表示

#### 图像处理
- **多模态模型**: `CLIP (Contrastive Language-Image Pre-training)`
  - OpenAI 开源的经典图文匹配模型
  - 支持文本和图像的跨模态语义理解
  - 使用 ViT-B/32 架构，生成512维的图像和文本向量

#### 向量数据库
- **存储引擎**: `ChromaDB`
  - 嵌入式向量数据库，无需额外服务器配置
  - 支持高效的相似度搜索和最近邻查找
  - 自动持久化存储，重启后数据不丢失

#### 文件处理
- **PDF解析**: `PyPDF2` - 用于从PDF文件中提取文本内容
- **图像处理**: `Pillow` - 用于图像加载和预处理

### 技术架构特点

1. **模块化设计**: 文献管理和图像管理功能独立封装，便于维护和扩展
2. **配置驱动**: 所有模型参数和路径设置通过配置文件管理
3. **离线优先**: 支持完全离线运行，不依赖外部API服务
4. **易于扩展**: 支持自定义分类主题、更换模型等扩展功能

### 性能优化

- **轻量级模型**: 选择适合本地部署的轻量级模型
- **批量处理**: 支持批量添加和搜索操作
- **智能缓存**: 向量数据库自动缓存嵌入结果
- **内存管理**: 优化内存使用，支持大文件处理

## 快速开始

1. 按照"环境配置"章节安装依赖
2. 运行 `python test_offline.py` 验证安装
3. 查看 `python main.py --help` 了解可用命令
4. 运行 `python examples/demo.py` 体验完整功能
5. 开始使用命令行接口管理您的文献和图像资源