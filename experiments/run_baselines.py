"""基线对比实验脚本（完整版：零样本/少样本/完整方法）"""
import csv
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.writing_pipeline import generate_doc
from src.checking_pipeline import check_doc
from src.llm_client import call_deepseek


def load_test_data():
    with open("data/test_instructions.txt", "r", encoding="utf-8") as f:
        instructions = [line.strip() for line in f if line.strip()]
    with open("data/test_samples.txt", "r", encoding="utf-8") as f:
        samples = [line.strip() for line in f if line.strip()]
    return instructions, samples


# 少样本示例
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

FEWSHOT_CHECK_EXAMPLE = """
【错误公文示例】
关于申请经费的报告。局领导：我们想申请一笔经费，大概5万元，请批准。
【分析】
1. 文种错误：请求批准应用“请示”，不是“报告”。
2. 主送机关不当：“局领导”应写“XX局”。
3. 用语口语化：“我们想”应改为“拟”，“大概”应改为“约”。
4. 缺少落款和成文日期。
"""


def run_experiment():
    instructions, samples = load_test_data()
    print(f"已加载 {len(instructions)} 条生成指令，{len(samples)} 条检查样本")
    results = []

    # ------------------- 基线1：零样本生成 -------------------
    print("\n>>> 基线1：零样本生成...")
    for i, inst in enumerate(instructions, 1):
        try:
            result = call_deepseek("你是公文写作者。", f"请撰写公文：{inst}", 0.3)
        except Exception as e:
            result = f"[生成失败] {e}"
        results.append({"method": "零样本", "task": "生成", "id": i,
                        "input": inst[:80], "output": result})
        print(f"  生成 {i}/{len(instructions)}")

    # ------------------- 基线2：少样本生成 -------------------
    print("\n>>> 基线2：少样本生成...")
    for i, inst in enumerate(instructions, 1):
        prompt = f"请参考以下公文范例，按照同样的格式和语言风格撰写公文。\n{FEWSHOT_GEN_EXAMPLE}\n\n【写作要求】\n{inst}"
        try:
            result = call_deepseek("你是公文写作者，请严格参照范例格式。", prompt, 0.3)
        except Exception as e:
            result = f"[生成失败] {e}"
        results.append({"method": "少样本", "task": "生成", "id": i,
                        "input": inst[:80], "output": result})
        print(f"  生成 {i}/{len(instructions)}")

    # ------------------- 完整方法生成 -------------------
    print("\n>>> 完整方法：RAG+规则生成...")
    for i, inst in enumerate(instructions, 1):
        try:
            result = generate_doc(inst)
        except Exception as e:
            result = f"[生成失败] {e}"
        results.append({"method": "完整方法", "task": "生成", "id": i,
                        "input": inst[:80], "output": result})
        print(f"  生成 {i}/{len(instructions)}")

    # ------------------- 基线1：零样本检查 -------------------
    print("\n>>> 基线1：零样本检查...")
    for i, sample in enumerate(samples, 1):
        try:
            result = call_deepseek("你是公文审核专家。", f"检查这篇公文的问题：{sample}", 0.1)
        except Exception as e:
            result = f"[检查失败] {e}"
        results.append({"method": "零样本", "task": "检查", "id": i,
                        "input": sample[:80], "output": result})
        print(f"  检查 {i}/{len(samples)}")

    # ------------------- 基线2：少样本检查 -------------------
    print("\n>>> 基线2：少样本检查...")
    for i, sample in enumerate(samples, 1):
        prompt = f"请参考以下错误分析示例，找出下面公文的错误并给出修改建议。\n{FEWSHOT_CHECK_EXAMPLE}\n\n【待检公文】\n{sample}"
        try:
            result = call_deepseek("你是公文审核专家，请参照示例分析方式。", prompt, 0.1)
        except Exception as e:
            result = f"[检查失败] {e}"
        results.append({"method": "少样本", "task": "检查", "id": i,
                        "input": sample[:80], "output": result})
        print(f"  检查 {i}/{len(samples)}")

    # ------------------- 完整方法检查 -------------------
    print("\n>>> 完整方法：RAG+规则检查...")
    for i, sample in enumerate(samples, 1):
        try:
            result = check_doc(sample)
        except Exception as e:
            result = f"[检查失败] {e}"
        results.append({"method": "完整方法", "task": "检查", "id": i,
                        "input": sample[:80], "output": result})
        print(f"  检查 {i}/{len(samples)}")

    # ------------------- 保存结果 -------------------
    os.makedirs("results", exist_ok=True)
    csv_path = "results/experiment_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "task", "id", "input", "output"])
        writer.writeheader()
        writer.writerows(results)
    print(f"\n实验完成！共 {len(results)} 条记录，已保存至 {csv_path}")


if __name__ == "__main__":
    run_experiment()