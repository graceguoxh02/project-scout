# Project Scout

## 项目概述

开源项目调研 Skills 包，配合 Claude Code 使用。每次开发新项目前，快速搜索 GitHub、HuggingFace、Product Hunt 三个平台，找到类似项目/模型/产品作为参考。

## 项目结构

```
project-scout/
├── CLAUDE.md              # 本文件（项目开发文档）
├── SKILLS.md              # Skill 定义（由 setup.sh 生成，供其他项目引用）
├── SKILLS.template.md     # Skill 模板（提交到 git 的源文件）
├── setup.sh               # 安装脚本（创建 venv + 安装依赖 + 生成 SKILLS.md）
├── requirements.txt       # Python 依赖
├── venv/                  # Python 虚拟环境（setup.sh 创建）
├── tools/
│   ├── scout.py           # 主入口
│   ├── search_github.py   # GitHub REST API 搜索
│   ├── search_huggingface.py  # HuggingFace Hub 搜索
│   └── report.py          # 报告生成（Markdown + Excel）
└── reports/               # 输出目录
```

## 技术说明

- GitHub 搜索：REST API（`/search/repositories`），无需认证，10次/分钟限速
- HuggingFace 搜索：`huggingface_hub` 库，搜索 models/datasets/spaces
- Product Hunt：由 Claude WebSearch 补充，不在脚本中
- 报告输出：Markdown + Excel（openpyxl）

## 开发环境

```bash
# 首次安装
./setup.sh

# 手动激活环境（开发时）
source venv/bin/activate
pip install -r requirements.txt
```

## 当前状态

- **V1 完成**，2026-02-18 完成开发 + 端到端测试 + 通用化改造
- 已通过真实测试：用 "PDF content extraction" 跑完整流程，GitHub 10 repos + HF 30 results
- 通用化完成：setup.sh + 模板机制，可直接开源
- 尚未初始化 git 仓库，尚未推送到 GitHub

## V1 覆盖平台

| 平台 | 搜索方式 | 搜什么 |
|------|---------|--------|
| GitHub | Python 脚本（REST API） | 开源仓库，按 stars 排序 |
| HuggingFace | Python 脚本（huggingface_hub） | 模型、数据集、Spaces |
| Product Hunt | Claude WebSearch | 产品/竞品 |

## 通用化设计

- `SKILLS.template.md`：用 `__PROJECT_ROOT__` 占位符，提交到 git
- `SKILLS.md`：由 setup.sh 生成，含本地路径，在 .gitignore 中
- `setup.sh`：一键安装（venv → 依赖 → 生成 SKILLS.md）
- 脚本内部：用 `os.path.dirname(__file__)` 推导路径，不依赖硬编码

## 后续迭代方向

- 增加平台：Gitee、Kaggle、Papers with Code、npm、PyPI
- 增加 Awesome 列表搜索
- 增加项目详情深入分析（自动读取 README）
- 搜索结果缓存
- 初始化 git 并推送到 GitHub 开源
