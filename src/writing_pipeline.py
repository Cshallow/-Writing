from src.llm_client import call_deepseek
from src.rag_retriever import get_all_knowledge
from config import TEMPERATURE_GENERATION

SYSTEM_PROMPT = """你是一位在党政机关工作20年的资深文秘，精通《党政机关公文处理工作条例》和《党政机关公文格式》(GB/T 9704-2012)。

你的写作原则：
1. 格式绝对规范：标题必须是"发文机关+关于+事由+文种"，缺一不可
2. 用语严肃庄重：使用书面语，严禁口语、网络用语、情绪化表达
3. 内容紧扣要点：正文分条列项，每条以"一、二、三、"开头，逻辑清晰
4. 要素完整：必须包含标题、主送机关、正文、发文机关署名、成文日期
5. 直接输出：只输出公文正文，不添加任何开头语、结束语或解释

你的禁用行为：
- 禁止使用"好的""以下是""让我们来"等对话式开头
- 禁止使用"咱们""大家要""快点""啥""咋""吧""啊""哦"
- 禁止使用"必须要""一定要""千万要"（应使用"应当""务必"）
- 禁止在公文末尾添加"以上是生成的公文"等元说明
- 禁止使用"各位同事""各位领导"作为主送机关（应使用规范全称或"各有关单位"）
"""
def generate_doc(instruction):
    """公文生成主函数"""
    # 1. 获取知识库内容
    knowledge = get_all_knowledge()
    
    # 2. 构建用户提示
    user_prompt = f"""请根据以下参考资料和指令，撰写一份规范的公文。

{knowledge}

【写作指令】
{instruction}"""
    
    # 3. 调用API生成
    result = call_deepseek(SYSTEM_PROMPT, user_prompt, TEMPERATURE_GENERATION)
    return result

if __name__ == "__main__":
    test_instruction = "请以XX大学名义，写一份关于加强实验室安全管理的通知"
    result = generate_doc(test_instruction)
    print("生成的公文：\n")
    print(result)