import time
import chromadb
from typing import List, Dict, Any
import math
from config.settings import CHROMA_DB_DIR

class MemoryStore:
    """
    ChromaDBを用いて、AITuberの短期・中期記憶（海馬）を管理するクラス。
    """
    def __init__(self, collection_name: str = "aituber_memory"):
        # ChromaDBの永続化クライアントを初期化
        self.client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
        
        # コレクション（テーブルに相当）の取得または作成
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def save_memory(self, text: str, metadata: Dict[str, Any] = None) -> None:
        """
        新しい出来事や会話を記憶として保存します。
        """
        if metadata is None:
            metadata = {}
            
        metadata["timestamp"] = time.time()
        doc_id = f"mem_{metadata['timestamp']}"
        
        self.collection.add(
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )
        print(f"[Memory] 記憶を保存しました: {text[:20]}... (重要度: {metadata.get('importance', 1.0)})")

    def retrieve_memory(self, query: str, n_results: int = 10) -> str:
        """
        関連する過去の記憶を検索します。採用件数をデフォルト10件に増やしました。
        """
        if self.collection.count() == 0:
            return "過去の記憶はまだありません。"

        # 検索範囲を広げるため候補取得数を30件に増加
        fetch_count = min(30, self.collection.count())
        results = self.collection.query(
            query_texts=[query],
            n_results=fetch_count,
            include=["documents", "metadatas", "distances"]
        )
        
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        if not documents:
            return "関連する記憶は見つかりませんでした。"
            
        current_time = time.time()
        scored_memories = []

        for doc, meta, distance in zip(documents, metadatas, distances):
            similarity_score = 1.0 / (1.0 + distance)
            importance = float(meta.get("importance", 1.0))
            
            elapsed_seconds = current_time - meta.get("timestamp", current_time)
            hours_passed = elapsed_seconds / 3600.0
            decay_score = math.exp(-0.01 * hours_passed)
            
            final_score = similarity_score * (importance / 5.0) * decay_score
            scored_memories.append((final_score, doc, elapsed_seconds))

        # スコア順にソートして上位 n_results 件を採用
        scored_memories.sort(key=lambda x: x[0], reverse=True)
        
        top_memories = []
        for memory in scored_memories[:n_results]:
            doc = memory[1]
            elapsed_seconds = memory[2]
            
            if elapsed_seconds < 60:
                time_str = "数秒前"
            elif elapsed_seconds < 3600:
                time_str = f"{int(elapsed_seconds // 60)}分前"
            elif elapsed_seconds < 86400:
                time_str = f"{int(elapsed_seconds // 3600)}時間前"
            else:
                time_str = f"{int(elapsed_seconds // 86400)}日前"
                
            top_memories.append(f"・[{time_str}の記憶] {doc}")
        
        retrieved_text = "\n".join(top_memories)
        print(f"[Memory] 記憶を検索しました（{len(top_memories)}件抽出・時間情報付与済）")
        
        return retrieved_text

# シングルトンとしてインスタンス化
memory_store = MemoryStore()
