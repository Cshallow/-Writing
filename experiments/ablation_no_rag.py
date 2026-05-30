"""消融实验：去除RAG，仅基础LLM + 规则引擎"""
import sys, os, csv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.llm_client import call_deepseek
from src.rule_engine import run_all_rules
from src.checking_pipeline import SYSTEM_PROMPT  # 复用检查提示词

def check_doc_no_rag(text):
    """仅规则引擎 + LLM语义检查，不检索知识库"""
    rule_errors = run_all_rules(text)
    
    user_prompt = f"""请检查以下公文是否存在问题，指出具体错误类型、严重等级和修改建议。

【待检公文】
{text}"""
    
    semantic_result = call_deepseek(SYSTEM_PROMPT, user_prompt, 0.1)
    
    report = "=" * 60 + "\n"
    report += "           公文规范性检查报告（消融实验：去除RAG）\n"
    report += "=" * 60 + "\n\n"
    
    if rule_errors:
        report += "【形式规范检查（规则引擎）】\n"
        for i, err in enumerate(rule_errors, 1):
            report += f"  {i}. [{err['severity']}] {err['type']}\n"
            report += f"     详情：{err.get('detail', '')}\n\n"
    
    report += "【内容规范检查（纯LLM语义诊断，无RAG）】\n"
    report += semantic_result
    return report

# 加载测试数据并运行
with open("data/test_samples.txt", "r", encoding="utf-8") as f:
    samples = [line.strip() for line in f if line.strip()]

results = []
print(f"运行消融实验：去除RAG（共{len(samples)}条）")
for i, sample in enumerate(samples, 1):
    result = check_doc_no_rag(sample)
    results.append({"method": "消融-去除RAG", "task": "检查", "id": i, 
                    "input": sample[:80], "output": result[:500]})
    print(f"  完成 {i}/{len(samples)}")

os.makedirs("results", exist_ok=True)
with open("results/ablation_no_rag.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["method", "task", "id", "input", "output"])
    writer.writeheader()
    writer.writerows(results)
print("结果已保存到 results/ablation_no_rag.csv")