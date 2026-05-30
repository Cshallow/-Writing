from src.llm_client import call_deepseek
from src.rule_engine import run_all_rules
from src.rag_retriever import get_all_knowledge
from config import TEMPERATURE_CHECK

SYSTEM_PROMPT = """你是一位公文规范性审核专家。
你的任务是检查公文中存在的行文规则、内容合规和语言规范问题。
请逐条分析，指出具体错误位置、错误类型、严重等级和修改建议。"""

def check_doc(text):
    """公文检查主函数"""
    # 1. 规则引擎检查
    rule_errors = run_all_rules(text)
    
    # 2. 获取知识库
    knowledge = get_all_knowledge()
    
    # 3. RAG增强语义检查
    user_prompt = f"""请根据以下法规和规范，检查这篇公文是否存在问题。

{knowledge}

【待检公文】
{text}

请输出结构化的检查结果，包含：
- 错误类型
- 错误位置（引用原文片段）
- 严重等级（严重/中等/轻微）
- 修改建议"""
    
    semantic_result = call_deepseek(SYSTEM_PROMPT, user_prompt, TEMPERATURE_CHECK)
    
    # 4. 合并结果
    report = "=" * 50 + "\n"
    report += "           公文规范性检查报告\n"
    report += "=" * 50 + "\n\n"
    
    if rule_errors:
        report += "【形式规范检查（规则引擎）】\n"
        for i, err in enumerate(rule_errors, 1):
            report += f"  {i}. [{err['severity']}] {err['type']}\n"
            report += f"     详情：{err['detail']}\n\n"
    
    report += "【内容规范检查（语义诊断）】\n"
    report += semantic_result
    
    return report