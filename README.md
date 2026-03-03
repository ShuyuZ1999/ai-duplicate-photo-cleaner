# 🖼️ AI Duplicate Photo Cleaner

> 智能清理重复照片，释放你的存储空间！

基于**感知哈希 (pHash)** + **深度学习图像嵌入 (ResNet)** 的双引擎重复照片检测与清理工具。不仅能找出完全相同的照片，还能识别出裁剪、滤镜、压缩后的"近似重复"照片。

## ✨ 功能特性

- 🔍 **双引擎检测** — pHash 快速筛选 + ResNet50 深度语义比对
- 🎯 **智能分组** — 自动将重复照片归组，保留最佳质量版本
- 📊 **可视化报告** — 生成 HTML 报告，直观对比重复照片
- 🗑️ **安全清理** — 默认移至回收站，支持 dry-run 预览
- ⚡ **高性能** — 多线程处理，支持增量扫描
- 🖥️ **CLI + GUI** — 命令行极客友好，也有简洁 GUI

## 📦 安装

```bash
pip install -r requirements.txt
```

### 依赖

- Python 3.9+
- PyTorch / torchvision
- Pillow
- imagehash
- scikit-learn
- rich (CLI 美化)

## 🚀 快速开始

### 命令行

```bash
# 扫描目录，查找重复照片
python main.py scan ~/Pictures

# 扫描并生成报告
python main.py scan ~/Pictures --report

# 扫描并自动清理（移至回收站）
python main.py scan ~/Pictures --clean

# Dry-run 模式（只看不动）
python main.py scan ~/Pictures --clean --dry-run

# 调整相似度阈值（默认 0.92）
python main.py scan ~/Pictures --threshold 0.85
```

### GUI 模式

```bash
python gui.py
```

## 🧠 工作原理

```
照片目录
  │
  ▼
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│  Stage 1    │    │   Stage 2    │    │   Stage 3   │
│ 感知哈希    │───▶│ 深度学习嵌入  │───▶│  智能分组    │
│ (pHash)     │    │ (ResNet50)   │    │  & 清理     │
│ 快速粗筛    │    │  精确比对     │    │             │
└─────────────┘    └──────────────┘    └─────────────┘
```

1. **Stage 1 — 感知哈希 (pHash)**：快速计算每张图片的感知哈希值，找出候选重复对
2. **Stage 2 — 深度学习嵌入 (ResNet50)**：对候选对进行深度特征提取，计算余弦相似度
3. **Stage 3 — 智能分组 & 清理**：将确认的重复照片分组，按质量评分保留最佳版本

## 📊 质量评分

保留"最佳"版本的依据：

| 因素 | 权重 | 说明 |
|------|------|------|
| 分辨率 | 40% | 像素越多越好 |
| 文件大小 | 25% | 适中最佳（太小=压缩过度） |
| 色彩深度 | 20% | 色彩信息越丰富越好 |
| EXIF 完整度 | 15% | 保留元数据更完整的版本 |

## 🏗️ 项目结构

```
ai-duplicate-photo-cleaner/
├── main.py              # CLI 入口
├── gui.py               # GUI 入口
├── cleaner/
│   ├── __init__.py
│   ├── scanner.py       # 文件扫描器
│   ├── hasher.py        # 感知哈希引擎
│   ├── embedder.py      # 深度学习嵌入引擎
│   ├── comparator.py    # 相似度比较器
│   ├── grouper.py       # 重复分组器
│   ├── quality.py       # 质量评分器
│   └── reporter.py      # 报告生成器
├── tests/
│   ├── test_hasher.py
│   ├── test_embedder.py
│   ├── test_comparator.py
│   └── test_quality.py
├── requirements.txt
├── setup.py
├── LICENSE
└── README.md
```

## 📄 License

MIT License — 随便用，开心就好。

## 🤝 Contributing

欢迎贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

---

**Made with 🦐 by [ShuyuZ1999](https://github.com/ShuyuZ1999)**
