import csv
from collections import defaultdict

def load_truth(truth_file="data/test_samples_truth.csv"):
    """加载标准答案，自动兼容编码和分隔符"""
    truth_dict = defaultdict(list)
    for encoding in ["utf-8-sig", "utf-8", "gbk", "gb2312"]:
        try:
            with open(truth_file, "r", encoding=encoding) as f:
                sample = f.read(2048)
                f.seek(0)
                delimiter = '\t' if '\t' in sample else ','
                reader = csv.DictReader(f, delimiter=delimiter)
                count = 0
                for row in reader:
                    # 清理空白
                    row = {k.strip(): v.strip() for k, v in row.items() if k}
                    sid = row.get("sample_id", "").strip()
                    if not sid:
                        continue
                    try:
                        sample_id = int(sid)
                    except ValueError:
                        continue
                    truth_dict[sample_id].append({
                        "type": row.get("error_type", "").strip(),
                        "location": row.get("location", "").strip(),
                        "severity": row.get("severity", "").strip()
                    })
                    count += 1
                print(f"成功加载标准答案：{len(truth_dict)} 个样本，共 {count} 条标注")
                return truth_dict
        except (UnicodeDecodeError, UnicodeError):
            continue
    print("错误：无法读取标准答案文件，请检查编码")
    return truth_dict


def parse_system_output(text):
    """从检查报告中提取错误列表，兼容自由文本和结构化输出"""
    detected = []
    if not text:
        return detected

    # 1. 尝试解析完整方法的格式化输出（原有逻辑）
    if "【形式规范检查" in text or "【内容规范检查" in text:
        # 解析规则引擎部分
        if "【形式规范检查" in text:
            rule_section = text.split("【内容规范检查")[0] if "【内容规范检查" in text else text
            for line in rule_section.split("\n"):
                line = line.strip()
                if line and line[0].isdigit() and "] " in line:
                    try:
                        error_type = line.split("] ", 1)[1].strip()
                        detected.append({"type": error_type[:50]})
                    except IndexError:
                        pass
        
        # 解析语义诊断部分（表格格式）
        if "【内容规范检查" in text:
            semantic_section = text.split("【内容规范检查", 1)[1]
            in_table = False
            for line in semantic_section.split("\n"):
                line = line.strip()
                if line.startswith("|---"):
                    in_table = True
                    continue
                if in_table and line.startswith("|") and not line.startswith("|---"):
                    cols = [c.strip() for c in line.split("|") if c.strip()]
                    if len(cols) >= 2:
                        detected.append({"type": cols[1][:50]})
                elif in_table and not line.startswith("|"):
                    in_table = False
        
        return detected

    # 2. 解析零样本/少样本的自由文本输出
    import re
    # 匹配常见的错误描述模式
    patterns = [
        r'\d+[\.\、]\s*([^：\n]+?)(?:：|$)',  # 1. 文种使用不当
        r'错误\s*\d+[：:]\s*([^\n]+)',         # 错误1：标题不规范
        r'问题\s*\d+[：:]\s*([^\n]+)',         # 问题1：主送机关
        r'\*\*([^*]+?)\*\*',                   # **文种误用**
        r'第\s*\d+\s*[，,]\s*([^，,\n]+)',      # 第一，标题
    ]
    
    for line in text.split('\n'):
        line = line.strip()
        if not line or len(line) > 200:  # 跳过过长的行
            continue
        for pat in patterns:
            match = re.search(pat, line)
            if match:
                error_desc = match.group(1).strip()
                if error_desc and len(error_desc) > 2:
                    detected.append({"type": error_desc[:50]})
                break  # 一行只匹配一次
    
    # 去重
    seen = set()
    unique_detected = []
    for d in detected:
        key = d["type"]
        if key not in seen:
            seen.add(key)
            unique_detected.append(d)
    
    return unique_detected


def calculate_metrics(system_outputs, truth_dict):
    """计算精确率、召回率、F1值"""
    all_tp, all_fp, all_fn = 0, 0, 0
    
    for item in system_outputs:
        try:
            sample_id = int(item["id"])
        except (ValueError, KeyError):
            continue
        
        true_errors = truth_dict.get(sample_id, [])
        detected_errors = parse_system_output(item.get("output", ""))
        
        true_matched = [False] * len(true_errors)
        detected_matched = [False] * len(detected_errors)
        
        for di, d_err in enumerate(detected_errors):
            for ti, t_err in enumerate(true_errors):
                if not true_matched[ti]:
                    d_type = d_err["type"].lower()
                    t_type = t_err["type"].lower()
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
    # 1. 加载标准答案
    truth_dict = load_truth()
    if not truth_dict:
        exit()
    
    # 2. 加载实验结果
    results_file = "results/experiment_results.csv"
    all_results = []
    for encoding in ["utf-8-sig", "utf-8", "gbk", "gb2312"]:
        try:
            with open(results_file, "r", encoding=encoding) as f:
                all_results = list(csv.DictReader(f))
            print(f"成功加载实验结果：{len(all_results)} 条记录")
            break
        except (UnicodeDecodeError, UnicodeError):
            continue
    
    if not all_results:
        print("错误：无法读取 experiment_results.csv，请检查文件编码")
        exit()
    
    # 3. 筛选检查任务
    check_results = [r for r in all_results if r.get("task") == "检查"]
    
    # 4. 分别计算每种方法
    print("\n" + "=" * 60)
    print("检查任务评估结果")
    print("=" * 60)
    
    for method in ["零样本", "少样本","完整方法"]:
        method_results = [r for r in check_results if r.get("method") == method]
        if method_results:
            p, r, f1, tp, fp, fn = calculate_metrics(method_results, truth_dict)
            print(f"\n{method}：")
            print(f"  精确率: {p:.3f} ({p*100:.1f}%)")
            print(f"  召回率: {r:.3f} ({r*100:.1f}%)")
            print(f"  F1值:   {f1:.3f} ({f1*100:.1f}%)")
            print(f"  真阳性(TP)={tp}, 假阳性(FP)={fp}, 假阴性(FN)={fn}")