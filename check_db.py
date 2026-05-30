from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer
import os

print("当前工作目录:", os.getcwd())
print("chroma_db 绝对路径:", os.path.abspath("./chroma_db"))

try:
    client = PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(name="official_docs")
    count = collection.count()
    print(f"集合 'official_docs' 中文档数量: {count}")
    
    if count > 0:
        # 测试检索
        model = SentenceTransformer("shibing624/text2vec-base-chinese")
        query_emb = model.encode("请示应当一文一事").tolist()
        res = collection.query(query_embeddings=[query_emb], n_results=2)
        print("检索到的文档:", res['documents'])
    else:
        print("集合为空，请重新运行 kb_builder.py")
except Exception as e:
    print("出错:", e)