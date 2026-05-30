"""错误类型细分分析：按错误类型统计完整方法的检出指标"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import csv
from collections import defaultdict
from src.rule_engine import run_all_rules
from src.llm_client import call_deepseek
from src.rag_retriever import get_all_knowledge

def load_truth():
    truth_dict = defaultdict(lambda: defaultdict(list))
    with open("data/test_samples_truth.csv", "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            cleaned = {k.strip(): v.strip() for k, v in row.items() if k}
            sid = int(cleaned.get("sample_id", 0))
            etype = cleaned.get("error_type", "")
            truth_dict[sid][etype].append(cleaned)
    return truth_dict

def check_doc_full(text):
    """完整方法检查（规则+语义）"""
    rule_errors = run_all_rules(text)
    knowledge = get_all_knowledge(text[:200])
    
    system_prompt = "你是公文规范性审核专家，请检查以下公文存在的问题。"
    user_prompt = f"请根据以下法规检查公文：\n{knowledge}\n\n【待检公文】\n{text}\n\n请用简短列表输出错误类型。"
    
    semantic_result = call_deepseek(system_prompt, user_prompt, 0.1)
    
    # 提取所有错误类型
    all_errors = []
    for err in rule_errors:
        all_errors.append(err.get("type", ""))
    
    # 简单解析语义输出中的错误类型关键词
    error_keywords = ["文种误用", "文种使用错误", "标题要素", "标题格式", "主送机关",
                      "发文字号", "成文日期", "一文多事", "报告夹带请示", "越级行文",
                      "用语口语", "口语化", "表述失当", "用语不当"]
    for line in semantic_result.split('\n'):
        for kw in error_keywords:
            if kw in line:
                all_errors.append(kw)
                break
    
    return all_errors

def match_type(detected_type, true_type):
    """判断检出类型是否匹配标准答案类型"""
    if true_type in detected_type or detected_type in true_type:
        return True
    type_map = {
        "文种误用": ["文种误用", "文种使用错误", "文种混用"],
        "标题要素残缺": ["标题要素", "标题格式", "标题不规范"],
        "主送机关表述不当": ["主送机关", "主送不规范"],
        "发文字号格式错误": ["发文字号"],
        "成文日期格式错误": ["成文日期"],
        "一文多事": ["一文多事", "一文二事"],
        "报告夹带请示事项": ["报告夹带请示", "夹带请示"],
        "越级行文": ["越级行文"],
        "用语口语化": ["用语口语", "口语化"],
        "特定表述失当": ["表述失当", "用语不当"],
    }
    keywords = type_map.get(true_type, [true_type])
    for kw in keywords:
        if kw in detected_type:
            return True
    return False

if __name__ == "__main__":
    truth_dict = load_truth()
    
    with open("data/test_samples.txt", "r", encoding="utf-8") as f:
        samples = [line.strip() for line in f if line.strip()]
    
    # 按类型统计
    type_stats = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
    
    for i, text in enumerate(samples, 1):
        detected = check_doc_full(text)
        
        # 统计每种标准答案类型的检出情况
        sample_truth = truth_dict.get(i, {})
        for etype in type_stats.keys() | sample_truth.keys():
            true_count = len(sample_truth.get(etype, []))
            detected_count = sum(1 for d in detected if match_type(d, etype))
            
            # TP = min(true_count, detected_count)
            tp = min(true_count, detected_count)
            fp = max(0, detected_count - true_count)
            fn = max(0, true_count - detected_count)
            
            type_stats[etype]["tp"] += tp
            type_stats[etype]["fp"] += fp
            type_stats[etype]["fn"] += fn
        
        print(f"样本 {i}/20 完成")
    
    # 输出结果
    print("\n" + "=" * 70)
    print("各错误类型检出能力分析（完整方法）")
    print("=" * 70)
    print(f"{'错误类型':<20} {'精确率':>8} {'召回率':>8} {'F1值':>8}")
    print("-" * 50)
    
    for etype in sorted(type_stats.keys()):
        tp = type_stats[etype]["tp"]
        fp = type_stats[etype]["fp"]
        fn = type_stats[etype]["fn"]
        p = tp / (tp + fp) if (tp + fp) > 0 else 0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * p * r / (p + r) if (p + r) > 0 else 0
        print(f"{etype:<20} {p:>7.3f} {r:>7.3f} {f1:>7.3f}")