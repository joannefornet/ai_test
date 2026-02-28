import time
from memory.chroma_store import MemoryStore

def summarize_old_memories(days_threshold: int = 1):
    """
    一定期間（デフォルト1日）以上経過した古い記憶を取得し、要約して再保存します。
    ※このスクリプトは配信中ではなく、配信後に単独で実行する想定です。
    """
    print(f"--- 記憶の要約・クリーニング処理を開始します（閾値: {days_threshold}日前） ---")
    
    store = MemoryStore()
    collection = store.collection
    
    if collection.count() == 0:
        print("要約対象の記憶がありません。")
        return

    # 全ドキュメントを取得（件数が多い場合はページネーションが必要になります）
    all_data = collection.get(include=["documents", "metadatas"])
    documents = all_data["documents"]
    metadatas = all_data["metadatas"]
    ids = all_data["ids"]
    
    current_time = time.time()
    threshold_seconds = days_threshold * 24 * 60 * 60
    
    old_docs = []
    old_ids = []
    
    # 閾値より古い記憶を抽出
    for doc, meta, doc_id in zip(documents, metadatas, ids):
        timestamp = meta.get("timestamp", current_time)
        if (current_time - timestamp) > threshold_seconds:
            # 要約済みのタグが付いているものはスキップ
            if not meta.get("is_summarized", False):
                old_docs.append(doc)
                old_ids.append(doc_id)
                
    if not old_docs:
        print("要約対象の古い記憶はありませんでした。")
        return
        
    print(f"{len(old_docs)}件の古い記憶を要約します...")
    
    # TODO: ここでOllama (STEP3-VL-10B等) を呼び出し、old_docsのリストを渡して
    # ひとつの「要約テキスト」を生成させる処理を実装します。
    summarized_text = "（AIによる過去の出来事の要約結果。例：昨日の配信では、〇〇のゲームでボスを倒した。）"
    
    # 古い記憶を削除
    collection.delete(ids=old_ids)
    print(f"{len(old_ids)}件の古い記憶を削除しました。")
    
    # 要約した記憶を新しいメタデータと共に保存
    store.save_memory(
        text=summarized_text, 
        metadata={"is_summarized": True, "type": "summary"}
    )
    print("要約された記憶を保存しました。処理完了。")

if __name__ == "__main__":
    # スクリプトとして直接実行された場合の処理
    summarize_old_memories()
