import os
from pathlib import Path
from dotenv import load_dotenv

# ==========================================
# システム全体の設定ファイル
# ==========================================

# .envファイルが存在する場合は読み込む（機密情報やローカル設定用）
load_dotenv()

# プロジェクトのルートディレクトリを動的に取得
BASE_DIR = Path(__file__).resolve().parent.parent

# ==========================================
# AIモデル・API設定
# ==========================================
# コアAIモデルの名前（設計書指定: STEP3-VL-10B）
MODEL_NAME = os.getenv("MODEL_NAME", "STEP3-VL-10B")

# 推論サーバー（Ollama等）のAPIエンドポイント
# デフォルトはOllamaのローカル実行を想定
OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434/api/generate")

# ==========================================
# 音声合成 (VOICEVOX) 設定
# ==========================================
VOICEVOX_API_URL = os.getenv("VOICEVOX_API_URL", "http://127.0.0.1:50021")
SPEAKER_ID = int(os.getenv("SPEAKER_ID", "1")) # キャラクターの音声ID（例: 1=ずんだもん等）

# ==========================================
# データディレクトリ設定
# ==========================================
# データ保管用ディレクトリ群
DATA_DIR = BASE_DIR / "data"
CHROMA_DB_DIR = DATA_DIR / "chroma_db"
LOGS_DIR = DATA_DIR / "logs"

# ファインチューニング用ログファイルのパス
LOG_FILE_PATH = LOGS_DIR / "conversation_logs.jsonl"

# アプリケーション起動時に、必要なディレクトリが存在しなければ自動作成する
CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)
