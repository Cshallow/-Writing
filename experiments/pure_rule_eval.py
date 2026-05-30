"""
纯规则引擎检查实验
仅使用规则引擎（不调用LLM，无RAG），评估在公文检查任务上的指标
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import csv
from collections import defaultdict
from src.rule_engine import run_all_rules

def load_truth(truth_file="data/test_samples_truth.csv"):
    """加载标准答案（制表符分隔）"""
    truth_dict = defaultdict(list)
    with open(truth_file, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            cleaned = {k.strip(): v.strip() for k, v in row.items() if k}
            sid = cleaned.get("sample_id", "")
            if not sid:
                continue
            try:
                sample_id = int(sid)
            except ValueError:
                continue
            truth_dict[sample_id].append({
                "type": cleaned.get("error_type", ""),
                "location": cleaned.get("location", ""),
                "severity": cleaned.get("severity", "")
            })
    return truth_dict

def load_test_samples(samples_file="data/test_samples.txt"):
    """加载测试样本"""
    with open(samples_file, "r", encoding="utf-8") as f:
        samples = [line.strip() for line in f if line.strip()]
    return samples

def evaluate(truth_dict, system_outputs):
    """
    计算精确率、召回率、F1值
    system_outputs: list of dict, 每个元素包含 'id' 和 'errors'（规则引擎返回的错误列表）
    """
    all_tp, all_fp, all_fn = 0, 0, 0
    for item in system_outputs:
        sample_id = item['id']
        true_errors = truth_dict.get(sample_id, [])
        detected_errors = item['errors']
        
        true_matched = [False] * len(true_errors)
        detected_matched = [False] * len(detected_errors)
        
        # 模糊匹配：比较错误类型
        for di, d_err in enumerate(detected_errors):
            d_type = d_err.get("type", "")
            for ti, t_err in enumerate(true_errors):
                if not true_matched[ti]:
                    t_type = t_err.get("type", "")
                    # 关键词包含匹配
                    if t_type in d_type or d_type in t_type:
                        true_matched[ti] = True
                        detected_matched[di] = True
                        break
        
        tp = sum(detected_matched)
        fp = len(detected_errors) - tp
        fn = len(true_errors) - sum(true_matched)
        
        all_tp += tp
        all_fp += fp
        all_fn += fn
    
    precision = all_tp / (all_tp + all_fp) if (all_tp + all_fp) > 0 else 0
    recall = all_tp / (all_tp + all_fn) if (all_tp + all_fn) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    return precision, recall, f1, all_tp, all_fp, all_fn

if __name__ == "__main__":
    # 加载数据
    truth_dict = load_truth()
    print(f"已加载标准答案，共 {len(truth_dict)} 个样本")
    
    test_samples = load_test_samples()
    print(f"已加载 {len(test_samples)} 条测试样本")
    
    # 运行纯规则检查
    system_outputs = []
    for i, text in enumerate(test_samples, 1):
        rule_errors = run_all_rules(text)
        # 提取错误类型
        errors = [{"type": err.get("type", ""), "severity": err.get("severity", "")} for err in rule_errors]
        system_outputs.append({"id": i, "errors": errors})
        print(f"样本 {i}: 检出 {len(errors)} 个错误")
    
    # 评估
    precision, recall, f1, tp, fp, fn = evaluate(truth_dict, system_outputs)
    
    print("\n" + "=" * 50)
    print("纯规则引擎检查实验结果")
    print("=" * 50)
    print(f"精确率: {precision:.3f} ({precision*100:.1f}%)")
    print(f"召回率: {recall:.3f} ({recall*100:.1f}%)")
    print(f"F1值:   {f1:.3f} ({f1*100:.1f}%)")
    print(f"TP={tp}, FP={fp}, FN={fn}")