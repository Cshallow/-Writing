import os
from pathlib import Path

def load_and_chunk(docs_dir="docs", chunk_size=300):
    """
    加载docs目录下所有txt文件，按段落分块。
    返回: List[dict], 每个dict包含 "content" 和 "source"
    """
    chunks = []
    for filepath in Path(docs_dir).glob("*.txt"):
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        # 按空行切分为段落块
        paragraphs = text.split("\n\n")
        for i, para in enumerate(paragraphs):
            para = para.strip()
            if len(para) < 10:  # 跳过太短的块
                continue
            chunks.append({
                "content": para,
                "source": f"{filepath.stem}_block{i}"
            })
    return chunks