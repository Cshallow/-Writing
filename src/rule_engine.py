import re

def check_title(text):
    """检查标题是否包含发文机关+事由+文种"""
    errors = []
    # 提取第一行作为标题
    lines = text.strip().split('\n')
    title = lines[0] if lines else ""
    
    if "关于" not in title:
        errors.append({"type": "标题要素残缺", "detail": "标题缺少'关于'引导的事由部分", "severity": "中等"})
    return errors

def check_document_number(text):
    """检查发文字号格式（仅当存在疑似发文字号时才校验）"""
    errors = []
    # 先检测是否存在疑似发文字号
    if re.search(r'发〔|发\s*[\\(（]', text) or re.search(r'〔\d{4}〕', text):
        # 存在疑似文号，校验其格式是否规范
        pattern = r'[\u4e00-\u9fa5]+发〔\d{4}〕\d+号'
        if not re.search(pattern, text):
            errors.append({
                "type": "发文字号格式错误",
                "detail": "发文字号格式不规范，应为：机关代字〔年份〕序号，如XX发〔2024〕1号",
                "severity": "轻微"
            })
    # 如果完全没有疑似文号，则不报警
    return errors

def check_date_format(text):
    """检查成文日期格式（仅当存在疑似日期时才校验）"""
    errors = []
    # 检测是否存在中文日期或阿拉伯数字日期
    has_chinese_date = re.search(r'二[〇零]\d{2}年', text)
    has_digit_date = re.search(r'\d{4}年\d{1,2}月\d{1,2}日', text)
    has_year_only = re.search(r'\d{4}年', text)
    
    if has_chinese_date or has_digit_date:
        # 有日期，格式已正确，不报警
        return errors
    
    if has_year_only:
        # 有年份但无完整日期，提示格式不完整
        errors.append({
            "type": "成文日期格式错误",
            "detail": "成文日期不完整，应使用阿拉伯数字标全年、月、日，如2024年6月20日",
            "severity": "轻微"
        })
    # 如果完全没有日期相关文本，说明文本片段不完整，不报警
    return errors

def check_oral_language(text):
    """检查口语化表达"""
    errors = []
    oral_words = ["咱们", "我们觉得", "大家要", "快点", "啥", "咋"]
    for word in oral_words:
        if word in text:
            errors.append({"type": "用语口语化", "detail": f"发现口语化表达：'{word}'", "severity": "轻微"})
            break  # 只报一次
    return errors

def check_doc_type_mismatch(text):
    """检查文种与内容是否匹配"""
    errors = []
    # 标题中有"请示"但正文出现"报告"式结尾
    if "请示" in text and "特此报告" in text:
        errors.append({"type": "文种误用", "detail": "标题使用'请示'，但正文结尾使用了'特此报告'，文种不一致", "severity": "严重"})
    # "报告"标题但正文出现"请批准"
    if "关于" in text and "报告" in text.split("\n")[0] and "请批准" in text:
        errors.append({"type": "报告夹带请示事项", "detail": "报告类公文不得夹带请示批准事项", "severity": "严重"})
    return errors

def check_multiple_requests(text):
    """检查请示是否一文多事"""
    errors = []
    if "请示" in text.split("\n")[0]:
        # 检测是否有"另外"、"同时"、"此外"等引导的第二事项
        multi_keywords = ["另外", "此外", "同时申请", "一并申请", "并请求"]
        for kw in multi_keywords:
            if kw in text:
                errors.append({"type": "一文多事", "detail": f"发现'{kw}'引导的额外事项，请示应一文一事", "severity": "严重"})
                break
    return errors

def check_main_receiver(text):
    """检查主送机关是否规范"""
    errors = []
    lines = text.strip().split("\n")
    # 第二行通常是主送机关
    if len(lines) >= 2:
        receiver = lines[1].strip()
        if receiver.endswith("：") or receiver.endswith(":"):
            receiver = receiver[:-1]
        # 口语化主送
        if "各位" in receiver or "大家" in receiver:
            errors.append({"type": "主送机关表述不当", "detail": f"主送机关'{receiver}'过于口语化，应使用规范全称或规范化简称", "severity": "中等"})
    return errors

def check_title_elements(text):
    """检查标题是否包含发文机关+事由+文种"""
    errors = []
    lines = text.strip().split("\n")
    title = lines[0] if lines else ""
    
    if "关于" not in title:
        errors.append({"type": "标题要素残缺", "detail": "标题缺少'关于'引导的事由", "severity": "中等"})
    # 检查是否包含文种词
    doc_types = ["通知", "请示", "报告", "批复", "函", "通报", "纪要", "决定", "公告", "通告"]
    has_type = any(dt in title for dt in doc_types)
    if not has_type:
        errors.append({"type": "标题要素残缺", "detail": "标题缺少文种", "severity": "中等"})
    return errors

def check_bypass_reporting(text):
    """检查是否存在越级行文"""
    errors = []
    # 简单规则：检查是否直接向省级机关行文而自身为基层单位
    lines = text.strip().split("\n")
    if len(lines) >= 2:
        receiver = lines[1] if len(lines) > 1 else ""
        # 基层单位直接向省政府/国务院行文
        if ("乡" in text or "镇" in text) and ("省" in receiver or "国务院" in receiver):
            errors.append({"type": "越级行文", "detail": "基层单位可能越级向高级机关行文，应经直接上级转报", "severity": "严重"})
    return errors

def check_improper_terms(text):
    """检查特定表述是否失当"""
    errors = []
    # 滥用"要""必须""应当"等命令语气
    force_words = ["必须要", "一定要", "千万要", "绝对要"]
    for word in force_words:
        if word in text:
            errors.append({"type": "特定表述失当", "detail": f"发现过度强调表达'{word}'，公文中建议使用'应'或'应当'", "severity": "轻微"})
            break
    return errors
def run_all_rules(text):
    """执行所有规则检查"""
    all_errors = []
    all_errors.extend(check_title_elements(text))      # 新增：标题要素
    all_errors.extend(check_doc_type_mismatch(text))    # 新增：文种误用
    all_errors.extend(check_main_receiver(text))        # 新增：主送机关
    all_errors.extend(check_document_number(text))      # 原有
    all_errors.extend(check_date_format(text))          # 原有
    all_errors.extend(check_multiple_requests(text))    # 新增：一文多事
    all_errors.extend(check_bypass_reporting(text))     # 新增：越级行文
    all_errors.extend(check_oral_language(text))        # 原有
    all_errors.extend(check_improper_terms(text))       # 新增：表述失当
    return all_errors