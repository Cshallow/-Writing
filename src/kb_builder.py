from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer
from src.document_loader import load_and_chunk

# 初始化嵌入模型（768维）
model = SentenceTransformer("shibing624/text2vec-base-chinese")
print(f"嵌入模型输出维度: {model.get_sentence_embedding_dimension()}")

# 加载并分块
chunks = load_and_chunk("docs")
print(f"共加载 {len(chunks)} 个文本块")

# 创建客户端（会新建 chroma_db 目录）
client = PersistentClient(path="./chroma_db")

# 创建或获取集合（因为是全新目录，所以一定会新建一个空集合）
collection = client.get_or_create_collection(
    name="official_docs",
    metadata={"hnsw:space": "cosine"}
)

# 逐块添加文档
for chunk in chunks:
    embedding = model.encode(chunk["content"]).tolist()
    collection.add(
        documents=[chunk["content"]],
        metadatas=[{"source": chunk["source"], "type": chunk["source"].split("_")[0]}],
        ids=[chunk["source"]],
        embeddings=[embedding]
    )
print(f"知识库构建完成！集合中文档数量: {collection.count()}")