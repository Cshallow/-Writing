"""公文生成响应时间实验"""
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.llm_client import call_deepseek
from src.writing_pipeline import generate_doc

# 少样本示例（与 run_baselines.py 保持一致）
FEWSHOT_GEN_EXAMPLE = """
【公文范例】
XX大学关于加强学生宿舍安全管理的通知
校内各有关单位：
为进一步加强学生宿舍安全管理，保障学生人身财产安全，现将有关事项通知如下：
一、严禁在宿舍内使用违规电器……
二、严禁私拉乱接电线……
特此通知。
XX大学
2024年6月10日
"""

def load_instructions():
    with open("data/test_instructions.txt", "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def test_method(method_name, instructions):
    """测试指定方法的响应时间"""
    times = []
    print(f"\n{'='*50}")
    print(f"测试方法：{method_name}")
    print(f"{'='*50}")
    
    for i, inst in enumerate(instructions, 1):
        start = time.time()
        
        if method_name == "零样本":
            _ = call_deepseek(
                "你是一位公文写作者。",
                f"请撰写公文：{inst}",
                0.3
            )
        elif method_name == "少样本":
            prompt = f"请参考以下公文范例，按照同样的格式和语言风格撰写公文。\n{FEWSHOT_GEN_EXAMPLE}\n\n【写作要求】\n{inst}"
            _ = call_deepseek(
                "你是公文写作者，请严格参照范例格式。",
                prompt,
                0.3
            )
        elif method_name == "完整方法":
            _ = generate_doc(inst)
        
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
    instructions = load_instructions()
    print(f"已加载 {len(instructions)} 条测试指令\n")
    
    results = {}
    for method in ["零样本", "少样本", "完整方法"]:
        avg, min_t, max_t = test_method(method, instructions)
        results[method] = {"avg": avg, "min": min_t, "max": max_t}
    
    print("\n" + "=" * 60)
    print("响应时间实验结果汇总")
    print("=" * 60)
    print(f"{'方法':<12} {'平均(秒)':<10} {'最短(秒)':<10} {'最长(秒)':<10}")
    print("-" * 40)
    for method in ["零样本", "少样本", "完整方法"]:
        r = results[method]
        print(f"{method:<12} {r['avg']:<10.2f} {r['min']:<10.2f} {r['max']:<10.2f}")