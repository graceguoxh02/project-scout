# Skill: 项目调研（Project Scout）

> 把这个文件的内容复制到你任何项目的 CLAUDE.md 中，
> 或在对话中告诉 Claude "按照 __PROJECT_ROOT__/SKILLS.md 来"，
> 即可启用此 skill。

## 能力描述

你拥有一个开源项目调研工具，可以帮用户快速搜索 GitHub、HuggingFace、Product Hunt 三个平台，找到与用户项目想法相关的已有项目/模型/产品，生成结构化的调研报告（Markdown + Excel）。

## 调研流程

当用户描述一个项目想法后，按以下步骤执行：

### 第一步：理解需求，确认关键词

1. 理解用户的项目想法
2. 和用户确认 3-5 个最核心的**英文**搜索关键词（英文关键词搜索效果远好于中文）
3. 确定搜索侧重点（代码实现 / AI模型 / 产品形态 / 全部）

### 第二步：执行自动搜索（GitHub + HuggingFace）

运行脚本自动搜索两个平台：

```bash
"__PROJECT_ROOT__/venv/bin/python3" "__PROJECT_ROOT__/tools/scout.py" --query "项目描述（英文）" --keywords "keyword1,keyword2,keyword3" --limit 10
```

参数说明：
- `--query`：项目描述或主搜索词（建议英文）
- `--keywords`：逗号分隔的关键词（建议英文）
- `--limit`：每个平台最多返回多少结果（默认 10）
- `--github-only`：只搜 GitHub
- `--hf-only`：只搜 HuggingFace

脚本会在 `__PROJECT_ROOT__/reports/{日期}_{项目名}/` 下生成：
- `report.md` — Markdown 调研报告
- `report.xlsx` — Excel 表格（每个平台一个 Sheet）

### 第三步：搜索 Product Hunt（Claude WebSearch）

脚本跑完后，用 WebSearch 工具搜索 Product Hunt 上的相关产品：

1. 搜索 `site:producthunt.com {关键词}` （每个关键词搜一次）
2. 从搜索结果中提取：产品名、Tagline、链接、分类
3. 将 Product Hunt 结果补充到 report.md 的 "Product Hunt" 表格中

### 第四步：阅读报告并提供分析

1. 读取生成的 report.md
2. 结合 Product Hunt 搜索结果，给用户提供：
   - **市场概览**：已有多少类似项目/产品，生态成熟度如何
   - **竞争格局**：最热门的项目是哪些，各自的差异点和定位
   - **技术栈参考**：主流使用什么语言/框架/模型
   - **差异化建议**：用户的项目可以在哪些方面做出差异化
3. 如果用户需要深入某个项目，可以进一步查看其 README 或详情

## 输出位置

报告保存在 `__PROJECT_ROOT__/reports/{日期}_{项目名}/`：

| 文件 | 用途 |
|------|------|
| `report.md` | Markdown 格式调研报告，按平台分节，含汇总统计 |
| `report.xlsx` | Excel 表格，6 个 Sheet（Summary / GitHub / HF Models / HF Datasets / HF Spaces / Product Hunt） |

## 使用场景示例

**场景 1：新项目想法调研**
```
用户: 我想做一个 AI 驱动的代码审查工具，帮我调研下
你:
  1. 确认关键词: "AI code review", "automated code review", "LLM code analysis"
  2. 跑 scout.py
  3. WebSearch 搜 Product Hunt
  4. 读报告，给出竞争分析和差异化建议
```

**场景 2：技术选型调研**
```
用户: 帮我看看现在 OCR 相关的开源项目和模型有哪些
你:
  1. 确认关键词: "OCR", "optical character recognition", "document AI"
  2. 跑 scout.py（关注 HuggingFace 上的模型）
  3. 给出技术栈对比和推荐
```

**场景 3：竞品分析**
```
用户: 我们的产品是 PDF 转知识库，帮我看看竞品
你:
  1. 确认关键词: "PDF knowledge base", "document to skills", "PDF AI extraction"
  2. 跑 scout.py
  3. 重点分析 Product Hunt 和 GitHub 上的竞品
```

## 注意事项

- 搜索工具有独立的 Python 虚拟环境，必须使用完整 venv 路径调用
- GitHub API 无认证时限速 10 次/分钟，通常足够；如需提高限额可设置 `GITHUB_TOKEN` 环境变量
- HuggingFace 搜索不需要 API key
- Product Hunt 搜索通过 Claude WebSearch 完成，无需脚本
- 英文关键词效果远好于中文关键词，调研时建议使用英文
- 报告生成后，Claude 应主动阅读并提供分析，而不是只给文件路径
