"""消融实验：去除规则引擎，仅基础LLM + RAG"""
import sys, os, csv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.llm_client import call_deepseek
from src.rag_retriever import get_all_knowledge

SYSTEM_PROMPT = """你是公文规范性审核专家。请检查以下公文是否存在问题。"""

def check_doc_no_rule(text):
    """仅RAG增强 + LLM语义检查，不调用规则引擎"""
    knowledge = get_all_knowledge(text[:200])
    
    user_prompt = f"""请根据以下法规和规范，检查这篇公文是否存在问题。

{knowledge}

【待检公文】
{text}

请逐条列出错误类型、严重等级和修改建议。"""
    
    result = call_deepseek(SYSTEM_PROMPT, user_prompt, 0.1)
    
    report = "=" * 60 + "\n"
    report += "           公文规范性检查报告（消融实验：去除规则引擎）\n"
    report += "=" * 60 + "\n\n"
    report += "【纯RAG+LLM语义诊断（无规则引擎）】\n"
    report += result
    return report

# 加载测试数据并运行
with open("data/test_samples.txt", "r", encoding="utf-8") as f:
    samples = [line.strip() for line in f if line.strip()]

results = []
print(f"运行消融实验：去除规则引擎（共{len(samples)}条）")
for i, sample in enumerate(samples, 1):
    result = check_doc_no_rule(sample)
    results.append({"method": "消融-去除规则", "task": "检查", "id": i,
                    "input": sample[:80], "output": result[:500]})
    print(f"  完成 {i}/{len(samples)}")

os.makedirs("results", exist_ok=True)
with open("results/ablation_no_rule.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["method", "task", "id", "input", "output"])
    writer.writeheader()
    writer.writerows(results)
print("结果已保存到 results/ablation_no_rule.csv")