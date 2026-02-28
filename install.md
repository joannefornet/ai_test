# AITuber System 開発環境構築ガイド (Windows)

このドキュメントは、AITuberシステムのローカルLLM環境（Ollama）および実行環境のセットアップ手順を説明します。
初期フェーズでは、テキスト対話用の軽量モデルを使用し、将来的に画像認識用モデルへ移行する「2モデル運用」を行います。

## 1. 前提条件
- Windows 10 / 11
- Python 3.10 以上推奨
- VRAM 24GB以上のGPU推奨（テキスト検証のみの場合はより低スペックでも可）

## 2. Ollamaのインストール
1. [Ollama公式サイト](https://ollama.com/download/windows) からWindows版インストーラー (`OllamaSetup.exe`) をダウンロード。
2. インストーラーを実行し、インストールを完了させる。
3. タスクトレイにOllamaアイコンが表示され、常駐していることを確認する。

## 3. GGUFモデルのダウンロード
以下の2つのファイルをHugging Face等からダウンロードし、任意の作業フォルダ（例: `C:\ollama_models`）に配置します。

1. **メイン言語モデル**
   - ファイル名: `Step3-VL-10B-Q4_K_M.gguf`
2. **Vision（画像認識）プロジェクター**
   - ファイル名: `mmproj-Step3-VL-10b-F16.gguf`

## 4. Ollamaへのモデル登録（2モデル運用）
コマンドプロンプトを起動し、モデルを配置したフォルダへ移動します。
```cmd
cd C:\ollama_models

```

### 4.1. テキスト検証用モデル（フェーズ1用）の作成

同じフォルダに `Modelfile_text` という名前のテキストファイルを作成し、以下を記述します。

```dockerfile
FROM ./Step3-VL-10B-Q4_K_M.gguf
PARAMETER temperature 0.7
PARAMETER num_ctx 4096

```

以下のコマンドで登録します。

```cmd
ollama create STEP3-VL-10B-Text -f Modelfile_text

```

### 4.2. マルチモーダル用モデル（フェーズ3以降用）の作成

同じフォルダに `Modelfile_vision` という名前のテキストファイルを作成し、以下を記述します。

```dockerfile
FROM ./Step3-VL-10B-Q4_K_M.gguf
ADAPTER ./mmproj-Step3-VL-10b-F16.gguf
PARAMETER temperature 0.7
PARAMETER num_ctx 4096

```

以下のコマンドで登録します。

```cmd
ollama create STEP3-VL-10B-Vision -f Modelfile_vision

```

## 5. 動作確認

以下のコマンドで、登録したモデルが動作するか確認します（終了時は `/bye`）。

```cmd
ollama run STEP3-VL-10B-Text

```

## 6. Python仮想環境の構築

プロジェクトのルートディレクトリで以下のコマンドを実行し、依存ライブラリをインストールします。

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

```

---

### 2. 言語モデルの追加学習（ファインチューニング）の手順

設計書で言及されていた「内省（心の声）を含んだログを用いたファインチューニング」を行うための全体フローです。GGUF形式のモデルを直接学習させるのではなく、**「ベースモデルを学習させ、再度GGUFに変換する」**というアプローチを取ります。

#### Step 1: 学習データの準備と整形
日々の配信（または検証テスト）を通じて、`data/logs/conversation_logs.jsonl` に「状況・内省・発話」のデータが蓄積されます。
これをUnslothなどの学習ライブラリが読み込める形式（例: AlpacaフォーマットやChatML形式）にPythonスクリプトで変換します。

* **入力（User）:** 過去の記憶 + チャット + 状況
* **出力（Assistant）:** 内省（心の声） + 実際の発話

#### Step 2: Unslothによるファインチューニングの実行
Windows環境で直接Unslothを動かす場合はWSL2（Windows Subsystem for Linux）が必要になります。または、Google ColabやRunPodなどのクラウドGPUを利用するのが一般的です。

1. **ベースモデルのロード:**
   学習にはGGUFではなく、Hugging Face上にある元のPyTorch形式（`safetensors`）のベースモデルをUnslothで読み込みます。
2. **LoRA（Low-Rank Adaptation）の適用:**
   モデル全体を更新するのではなく、追加の重み（LoRAアダプター）のみを学習させることで、VRAM消費を抑えつつ高速に学習します（Unslothの得意領域です）。
3. **学習の実行:**
   Step 1で作ったデータを流し込み、AIの「性格」や「内省から発話に至る思考プロセス」を重みとしてモデルに定着させます。

#### Step 3: GGUFへのエクスポート（Unslothの機能）
学習が完了したら、Unslothに標準搭載されているエクスポート機能を使って、学習済みの重みを反映した新しいGGUFファイルを生成します。
* 例: 16bitで保存するか、再びQ4（4ビット量子化）で軽量化して出力するかをPythonコード内で指定できます。

#### Step 4: Ollamaモデルのアップデート
生成された新しいGGUFファイルをローカル環境の `C:\ollama_models` 等に上書き配置し、再度Ollamaで `ollama create` コマンドを実行してモデルを更新します。これにより、AIがより「あなたらしい」性格を持った状態で再起動します。

---

**専門的な補足:**
`Step3-VL-10B` は独自のアーキテクチャを持つVision-Languageモデルであるため、Unslothが公式サポートしている言語モデル群（Llama, Mistral, Qwenなど）と完全に互換性があるか、学習前に少量のデータでテストスクリプトを回して確認することを強くお勧めします。

まずは作成した `install.md` に沿ってOllama環境を構築し、テキストベースでの検証（フェーズ1）をスタートさせるステップに進んで問題ないでしょうか？

```
