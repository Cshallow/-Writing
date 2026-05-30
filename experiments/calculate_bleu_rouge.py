import csv
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import jieba
import difflib
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction


def load_references(ref_file="data/test_references.txt"):
    with open(ref_file, "r", encoding="utf-8") as f:
        refs = [line.strip() for line in f if line.strip()]
    return refs

def tokenize(text):
    """使用jieba进行中文分词，返回词语列表"""
    return list(jieba.cut(text))

def compute_bleu(reference, candidate):
    """计算BLEU-4（平滑处理）"""
    ref_tokens = [tokenize(reference)]
    cand_tokens = tokenize(candidate)
    smoothie = SmoothingFunction().method1
    return sentence_bleu(ref_tokens, cand_tokens,
                         weights=(0.25, 0.25, 0.25, 0.25),
                         smoothing_function=smoothie)

import difflib

def compute_rouge_l(reference, candidate):
    """使用difflib计算ROUGE-L F1，避免递归"""
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)
    
    # 计算最长公共子序列（LCS）长度
    matcher = difflib.SequenceMatcher(None, ref_tokens, cand_tokens)
    match_blocks = matcher.get_matching_blocks()
    lcs = sum(block.size for block in match_blocks)
    
    if len(ref_tokens) == 0 or len(cand_tokens) == 0:
        return 0.0
    
    recall = lcs / len(ref_tokens)
    precision = lcs / len(cand_tokens)
    
    if precision + recall == 0:
        return 0.0
    f1 = 2 * precision * recall / (precision + recall)
    return f1
def main():
    references = load_references()
    print(f"已加载 {len(references)} 篇参考范文")

    results_file = "results/experiment_results.csv"
    with open(results_file, "r", encoding="utf-8-sig") as f:
        all_results = list(csv.DictReader(f))

    gen_results = [r for r in all_results if r["task"] == "生成"]

    for method in ["零样本", "少样本", "完整方法"]:
        method_results = [r for r in gen_results if r["method"] == method]
        bleu_sum, rouge_sum, count = 0, 0, 0

        for item in method_results:
            sample_id = int(item["id"]) - 1
            if sample_id >= len(references):
                continue
            ref = references[sample_id]
            cand = item["output"]
            if not cand or len(cand) < 10:
                continue

            bleu = compute_bleu(ref, cand)
            rouge = compute_rouge_l(ref, cand)
            bleu_sum += bleu
            rouge_sum += rouge
            count += 1

        if count > 0:
            print(f"\n{method}（共{count}条）：")
            print(f"  BLEU-4: {bleu_sum/count:.4f}")
            print(f"  ROUGE-L: {rouge_sum/count:.4f}")

if __name__ == "__main__":
    main()