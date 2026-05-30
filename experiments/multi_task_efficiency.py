"""多任务处理效率实验"""
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.writing_pipeline import generate_doc
from src.checking_pipeline import check_doc

def load_data():
    with open("data/test_instructions.txt", "r", encoding="utf-8") as f:
        instructions = [line.strip() for line in f if line.strip()]
    with open("data/test_samples.txt", "r", encoding="utf-8") as f:
        samples = [line.strip() for line in f if line.strip()]
    return instructions, samples

def run_batch(task_func, data, task_name):
    """连续批量执行任务，返回耗时列表和统计"""
    times = []
    print(f"\n{'='*50}")
    print(f"任务类型：{task_name}，共{len(data)}条")
    print(f"{'='*50}")
    
    for i, item in enumerate(data, 1):
        start = time.time()
        _ = task_func(item)
        elapsed = time.time() - start
        times.append(elapsed)
        print(f"  第{i:2d}条: {elapsed:.2f}s")
    
    total = sum(times)
    avg = total / len(times)
    throughput = len(times) / total
    
    # 性能衰减率（后5条 vs 前5条）
    first5_avg = sum(times[:5]) / 5
    last5_avg = sum(times[-5:]) / 5
    decay_rate = (last5_avg - first5_avg) / first5_avg * 100 if first5_avg > 0 else 0
    
    print(f"\n  {task_name} 统计：")
    print(f"    总耗时: {total:.2f}s")
    print(f"    平均单条: {avg:.2f}s")
    print(f"    吞吐量: {throughput:.4f} 条/秒")
    print(f"    前5条平均: {first5_avg:.2f}s, 后5条平均: {last5_avg:.2f}s")
    print(f"    性能衰减率: {decay_rate:.1f}%")
    
    return total, avg, throughput, decay_rate

if __name__ == "__main__":
    instructions, samples = load_data()
    
    results = {}
    
    # 实验1：连续生成任务
    total, avg, tp, decay = run_batch(generate_doc, instructions, "连续生成任务")
    results["连续生成"] = {"总耗时": total, "平均耗时": avg, "吞吐量": tp, "衰减率": decay}
    
    # 实验2：连续检查任务
    total, avg, tp, decay = run_batch(check_doc, samples, "连续检查任务")
    results["连续检查"] = {"总耗时": total, "平均耗时": avg, "吞吐量": tp, "衰减率": decay}
    
    # 实验3：混合负载任务（交替执行）
    print(f"\n{'='*50}")
    print("任务类型：混合负载任务（生成+检查交替），共20条")
    print(f"{'='*50}")
    mixed_times = []
    for i in range(10):
        start = time.time()
        _ = generate_doc(instructions[i])
        elapsed = time.time() - start
        mixed_times.append(elapsed)
        print(f"  生成第{i+1:2d}条: {elapsed:.2f}s")
        
        start = time.time()
        _ = check_doc(samples[i])
        elapsed = time.time() - start
        mixed_times.append(elapsed)
        print(f"  检查第{i+1:2d}条: {elapsed:.2f}s")
    
    total = sum(mixed_times)
    avg = total / len(mixed_times)
    tp = len(mixed_times) / total
    first5_avg = sum(mixed_times[:5]) / 5
    last5_avg = sum(mixed_times[-5:]) / 5
    decay = (last5_avg - first5_avg) / first5_avg * 100 if first5_avg > 0 else 0
    
    results["混合负载"] = {"总耗时": total, "平均耗时": avg, "吞吐量": tp, "衰减率": decay}
    print(f"\n  混合负载统计：")
    print(f"    总耗时: {total:.2f}s")
    print(f"    平均单条: {avg:.2f}s")
    print(f"    吞吐量: {tp:.4f} 条/秒")
    print(f"    性能衰减率: {decay:.1f}%")
    
    # 汇总
    print("\n" + "=" * 70)
    print("多任务处理效率实验汇总")
    print("=" * 70)
    print(f"{'任务类型':<15} {'总耗时(s)':<10} {'平均耗时(s)':<12} {'吞吐量(条/s)':<12} {'衰减率':<10}")
    print("-" * 50)
    for task, r in results.items():
        print(f"{task:<15} {r['总耗时']:<10.2f} {r['平均耗时']:<12.2f} {r['吞吐量']:<12.4f} {r['衰减率']:<10.1f}%")