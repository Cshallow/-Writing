"""公文规范性检查响应时间实验"""
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.llm_client import call_deepseek
from src.checking_pipeline import check_doc

# 少样本检查示例（与 run_baselines.py 保持一致）
FEWSHOT_CHECK_EXAMPLE = """
【错误公文示例】
关于申请经费的报告。局领导：我们想申请一笔经费，大概5万元，请批准。
【分析】
1. 文种错误：请求批准应用"请示"，不是"报告"。
2. 主送机关不当："局领导"应写"XX局"。
3. 用语口语化："我们想"应改为"拟"，"大概"应改为"约"。
4. 缺少落款和成文日期。
"""

def load_samples():
    with open("data/test_samples.txt", "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def test_method(method_name, samples):
    """测试指定检查方法的响应时间"""
    times = []
    print(f"\n{'='*50}")
    print(f"测试方法：{method_name}")
    print(f"{'='*50}")
    
    for i, sample in enumerate(samples, 1):
        start = time.time()
        
        if method_name == "零样本":
            _ = call_deepseek(
                "你是公文审核专家。",
                f"请检查这篇公文存在的问题：{sample}",
                0.1
            )
        elif method_name == "少样本":
            prompt = f"请参考以下错误分析示例，找出下面公文的错误并给出修改建议。\n{FEWSHOT_CHECK_EXAMPLE}\n\n【待检公文】\n{sample}"
            _ = call_deepseek(
                "你是公文审核专家，请参照示例分析方式。",
                prompt,
                0.1
            )
        elif method_name == "完整方法":
            _ = check_doc(sample)
        
        elapsed = time.time() - start
        times.append(elapsed)
        print(f"  样本 {i:2d}/20: {elapsed:.2f} 秒")
    
    avg = sum(times) / len(times)
    min_t = min(times)
    max_t = max(times)
    print(f"\n  {method_name} 统计：")
    print(f"    平均: {avg:.2f} 秒")
    print(f"    最短: {min_t:.2f} 秒")
    print(f"    最长: {max_t:.2f} 秒")
    return avg, min_t, max_t

if __name__ == "__main__":
    samples = load_samples()
    print(f"已加载 {len(samples)} 条检查测试样本\n")
    
    results = {}
    for method in ["零样本", "少样本", "完整方法"]:
        avg, min_t, max_t = test_method(method, samples)
        results[method] = {"avg": avg, "min": min_t, "max": max_t}
    
    print("\n" + "=" * 60)
    print("公文规范性检查响应时间实验结果汇总")
    print("=" * 60)
    print(f"{'方法':<12} {'平均(秒)':<10} {'最短(秒)':<10} {'最长(秒)':<10}")
    print("-" * 40)
    for method in ["零样本", "少样本", "完整方法"]:
        r = results[method]
        print(f"{method:<12} {r['avg']:<10.2f} {r['min']:<10.2f} {r['max']:<10.2f}")