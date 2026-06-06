# RAG eval datasets

每条 JSONL 记录代表一个可重复的 RAG 问答评估 case。

必填字段：

- `id`: 稳定 case ID
- `question`: 发给目标 RAG 服务的问题
- `ground_truth`: 标准答案

推荐字段：

- `expected_context_files`: 期望命中的文件名列表，用于 deterministic retrieval 指标
- `expected_context_contains`: 期望 retrieved contexts 包含的关键词或短语
- `tags`: 业务标签，用于分组统计
- `difficulty`: 难度标签
- `notes`: 人工备注
