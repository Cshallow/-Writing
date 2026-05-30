# 公文辅助写作与规范性检查系统

基于大语言模型的公文辅助写作与规范性检查方法研究 · 毕业设计原型系统

## 功能简介

本系统提供两大核心功能：

- **公文辅助写作** — 输入自然语言写作指令，自动生成符合《党政机关公文格式》(GB/T 9704-2012) 规范的公文，支持通知、请示、报告、函、通报、批复、纪要 7 种文种
- **公文规范性检查** — 粘贴公文全文，输出结构化检查报告，覆盖形式规范与内容规范共 10 类常见错误

## 技术路线

采用 **RAG（检索增强生成）+ 规则引擎** 的混合增强方法，无需模型微调，零训练成本：

- **LLM**：DeepSeek API，通过 OpenAI 兼容接口调用
- **向量知识库**：ChromaDB + `shibing624/text2vec-base-chinese` 中文语义嵌入模型
- **规则引擎**：9 条正则/关键词规则，提供可解释的形式规范检查
- **前端**：Gradio Web 界面

```
用户输入 → RAG 检索相关知识 → LLM 生成/检查 → 规则引擎纠错 → 输出结果
```

## 项目结构

```
├── app.py                      # Gradio Web 界面入口
├── config.py                   # API 密钥、模型参数配置
├── requirements.txt            # 依赖清单
├── main.py                     # 命令行入口（备用）
├── check_db.py                 # ChromaDB 知识库状态检查
│
├── src/
│   ├── writing_pipeline.py     # 公文生成管道
│   ├── checking_pipeline.py    # 公文检查管道
│   ├── llm_client.py           # DeepSeek API 封装
│   ├── rag_retriever.py        # RAG 检索模块
│   ├── rule_engine.py          # 规则引擎（9条检查规则）
│   ├── kb_builder.py           # 知识库构建脚本
│   ├── document_loader.py      # 文档加载与分块
│   └── utils.py                # 工具函数
│
├── knowledge_base/
│   ├── regulations.py          # 法规依据（写死知识库）
│   ├── templates.py            # 公文范文
│   └── terms.py                # 规范用语对照表
│
├── docs/                       # 原始文档（法规 + 7类范文）
├── data/                       # 测试数据
├── experiments/                # 实验脚本（消融实验、BLEU/ROUGE）
├── results/                    # 实验结果 CSV
├── chroma_db/                  # ChromaDB 向量数据持久化
└── system_architecture.png     # 系统架构图
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API 密钥

编辑 [config.py](config.py)，填入你的 DeepSeek API Key：

```python
API_KEY = "your-api-key-here"
BASE_URL = "https://api.deepseek.com"
MODEL = "deepseek-chat"
```

### 3. 构建知识库

```bash
python src/kb_builder.py
```

验证知识库是否构建成功：

```bash
python check_db.py
```

### 4. 启动 Web 界面

```bash
python app.py
```

浏览器访问 `http://127.0.0.1:7860` 即可使用。

## 检查覆盖的错误类型

### 形式规范（规则引擎）

| 检查项 | 严重等级 |
|--------|----------|
| 标题要素残缺（缺少发文机关/事由/文种） | 中等 |
| 发文字号格式错误 | 轻微 |
| 成文日期格式错误 | 轻微 |
| 主送机关表述不当 | 中等 |
| 文种与内容不匹配 | 严重 |

### 内容规范（规则引擎 + 语义诊断）

| 检查项 | 严重等级 |
|--------|----------|
| 一文多事（请示类） | 严重 |
| 报告夹带请示事项 | 严重 |
| 越级行文 | 严重 |
| 用语口语化 | 轻微 |
| 特定表述失当（滥用"必须要"等） | 轻微 |

## 知识库说明

系统使用双层知识库架构：

1. **ChromaDB 向量知识库**（优先）：将 `docs/` 目录下的法规条例和范文 txt 文件按段落分块，通过中文嵌入模型向量化后存储，支持语义检索
2. **写死知识库**（后备）：`knowledge_base/` 目录下的 Python 模块，当向量检索失败时自动回退

如需扩充知识库，在 `docs/` 目录下添加新的 txt 文件后重新运行 `python src/kb_builder.py` 即可。

## 注意事项

- 本系统为学术研究原型，生成的公文仅供参考，正式发文请以单位审核为准
- API Key 当前配置为硬编码，生产环境建议迁移至环境变量
