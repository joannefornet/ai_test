import chromadb
from config.settings import BASE_DIR

# ChromaDBの保存先パスを指定
db_path = str(BASE_DIR / "data" / "chroma_db")

print(f"--- ChromaDB ({db_path}) の中身を確認します ---")

try:
    # データベースに接続
    client = chromadb.PersistentClient(path=db_path)
    
    # コレクション（テーブルのようなもの）を取得
    # ※ settings.py や chroma_store.py で定義しているコレクション名に合わせています
    # 一般的にデフォルト設定で動かしているなら以下のような名前で取得できます
    collections = client.list_collections()
    if not collections:
        print("データベースは空です（コレクションが存在しません）。")
        exit()
        
    for collection_info in collections:
        collection_name = collection_info.name
        print(f"\n▼ コレクション名: {collection_name}")
        
        collection = client.get_collection(name=collection_name)
        
        # 中身を全件取得
        results = collection.get()
        documents = results.get('documents', [])
        
        total_count = len(documents)
        print(f"▼ 保存されている記憶の数: {total_count} 件")
        print("-" * 50)
        
        if total_count == 0:
            print("記憶は保存されていません。")
        else:
            # 1件ずつ中身を表示
            for i, doc in enumerate(documents):
                print(f"[記憶 {i+1}]")
                print(doc)
                print("-" * 50)
                
except Exception as e:
    print(f"データベースの読み込みに失敗しました: {e}")
