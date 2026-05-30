"""
RAG 检索模块
支持真实向量检索，同时保留写死知识库作为后备
"""
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer

# 写死知识库（后备方案）
from knowledge_base.regulations import REGULATIONS
from knowledge_base.templates import TEMPLATES
from knowledge_base.terms import STANDARD_TERMS

# ---------- 向量检索初始化 ----------
# 与 kb_builder.py 保持相同的路径和集合名
_client = PersistentClient(path="./chroma_db")
_collection = _client.get_or_create_collection(name="official_docs")
_model = SentenceTransformer("shibing624/text2vec-base-chinese")


def retrieve(query: str, top_k: int = 3) -> str:
    """
    从向量知识库检索与 query 最相关的文本块
    返回拼接好的检索结果字符串，若失败或结果为空则返回空字符串
    """
    try:
        query_embedding = _model.encode(query).tolist()
        results = _collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        docs = results.get('documents')
        if docs and docs[0]:
            return "\n\n".join(docs[0])
    except Exception as e:
        print(f"[RAG] 检索出错，将使用写死知识库: {e}")
    return ""


def get_all_knowledge(query: str = "") -> str:
    """
    获取知识库上下文（用于生成和检查）
    优先使用向量检索结果，若失败则自动回退到写死知识库
    """
    # 尝试真实检索
    if query:
        retrieved_text = retrieve(query)
        if retrieved_text:
            return f"【检索到的相关知识】\n{retrieved_text}\n"

    # 回退到写死的知识库
    knowledge = ""
    knowledge += "【法规依据】\n" + REGULATIONS + "\n\n"
    knowledge += "【参考范文】\n" + TEMPLATES + "\n\n"
    knowledge += "【规范用语】\n"
    knowledge += "正式用语：" + "、".join(STANDARD_TERMS["正式用语"]) + "\n"
    knowledge += "禁用口语：" + "、".join(STANDARD_TERMS["禁用口语"]) + "\n"
    return knowledge


# 保留原来的函数名，方便 writing_pipeline 和 checking_pipeline 调用
# 如果需要针对特定文种检索，可以在这里扩展
def retrieve_regulations(query: str = "公文 法规") -> str:
    return retrieve(query)

def retrieve_templates(doc_type=None):
    query = f"{doc_type} 范文" if doc_type else "公文 范文"
    return retrieve(query)

def retrieve_terms():
    return "正式用语：" + "、".join(STANDARD_TERMS["正式用语"]) + "\n禁用口语：" + "、".join(STANDARD_TERMS["禁用口语"])