"""RAG Top-K 参数对比实验（含实时输出）"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.rule_engine import run_all_rules
from src.llm_client import call_deepseek
from src.rag_retriever import retrieve

SYSTEM_PROMPT = "你是公文规范性审核专家，请用简短列表输出错误类型。"

def count_semantic_errors(result_text):
    """统计语义输出中的错误条目数"""
    count = 0
    for line in result_text.split('\n'):
        line = line.strip()
        if line and (line[0].isdigit() or line.startswith('- ') or line.startswith('* ')):
            count += 1
    return count

if __name__ == "__main__":
    with open("data/test_samples.txt", "r", encoding="utf-8") as f:
        samples = [line.strip() for line in f if line.strip()][:5]

    print("RAG Top-K 参数对比实验（实时输出）")
    print("=" * 60)
    print(f"测试样本数：{len(samples)}\n")

    for k in [1, 3, 5, 7]:
        total_rule = 0
        total_semantic = 0
        print(f"--- Top-K = {k} ---")
        
        for i, sample in enumerate(samples, 1):
            # 规则检查
            rule_errors = run_all_rules(sample)
            rule_count = len(rule_errors)
            
            # RAG检索
            knowledge = retrieve(sample[:200], top_k=k)
            
            # 语义检查
            user_prompt = f"请根据以下法规检查公文：\n{knowledge}\n\n【待检公文】\n{sample}\n\n请用简短列表输出错误类型。"
            try:
                semantic_result = call_deepseek(SYSTEM_PROMPT, user_prompt, 0.1)
                semantic_count = count_semantic_errors(semantic_result)
            except Exception as e:
                print(f"  样本 {i} LLM调用失败: {e}")
                semantic_count = 0
            
            total_rule += rule_count
            total_semantic += semantic_count
            print(f"  样本 {i}: 规则={rule_count}, 语义={semantic_count}, 合计={rule_count+semantic_count}")
            sys.stdout.flush()  # 强制输出
        
        avg_rule = total_rule / len(samples)
        avg_semantic = total_semantic / len(samples)
        avg_total = (total_rule + total_semantic) / len(samples)
        print(f"  平均: 规则={avg_rule:.1f}, 语义={avg_semantic:.1f}, 合计={avg_total:.1f}\n")

    print("实验完成")