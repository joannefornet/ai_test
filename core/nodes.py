import json
import yaml
import requests
import re
from typing import Dict, Any

from core.state import AgentState
from config.settings import LOG_FILE_PATH, BASE_DIR, OLLAMA_API_URL, MODEL_NAME
from memory.chroma_store import memory_store
from io_modules.tts_output import tts_output 

# プロンプト定義の読み込み
PROMPTS_PATH = BASE_DIR / "config" / "prompts.yaml"
with open(PROMPTS_PATH, "r", encoding="utf-8") as f:
    PROMPTS = yaml.safe_load(f)

def generate_text_from_ollama(prompt: str, system_prompt: str = "") -> str:
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False
    }
    
    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=None, proxies={"http": None, "https": None})
        response.raise_for_status()
        return response.json().get("message", {}).get("content", "").strip()
    except requests.exceptions.RequestException as e:
        print(f"\n[Error] Ollama APIとの通信に失敗しました: {e}")
        return "（エラーによりテキスト生成失敗）"

def input_node(state: AgentState) -> Dict[str, Any]:
    print("--- [Node] Input: 情報収集 ---")
    return {
        "current_image_base64": state.get("current_image_base64", ""),
        "audio_text": state.get("audio_text", ""),
        "chat_comments": state.get("chat_comments", [])
    }

def retrieve_node(state: AgentState) -> Dict[str, Any]:
    print("--- [Node] Retrieve: 記憶の検索 ---")
    query_text = state.get("audio_text", "")
    past_memory = memory_store.retrieve_memory(query_text, n_results=10)
    return {"past_memory": past_memory}

# 🌟 修正ポイント：通信を削って爆速化
def inner_monologue_node(state: AgentState) -> Dict[str, Any]:
    print("--- [Node] Inner Monologue: 内省（API通信をスキップし、Step3の自己思考に委ねます） ---")
    comments = state.get("chat_comments", [])
    chat_comments_str = "\n".join([f"・{c}" for c in comments]) if comments else "（現在新しいコメントはありません）"

    # OllamaへのAPI通信を丸ごと削除し、状況のまとめだけを文字列として渡すことでラグを半減させます
    situation_summary = f"【現在の状況】コメント: {chat_comments_str}"
    
    return {"inner_monologue": situation_summary}

def response_generation_node(state: AgentState) -> Dict[str, Any]:
    print("--- [Node] Response Generation: 発話テキスト生成 ---")
    prompt = PROMPTS["response_generation"].format(
        audio_text=state.get("audio_text", "発言なし"),
        past_memory=state.get("past_memory", "記憶なし"),
        inner_monologue=state.get("inner_monologue", "")
    )
    response_text = generate_text_from_ollama(prompt, system_prompt=PROMPTS.get("system_persona", ""))
    return {"response_text": response_text}

def output_node(state: AgentState) -> Dict[str, Any]:
    print("--- [Node] Output: ログ保存と記憶の定着 ---")
    audio_text = state.get("audio_text", "")
    inner_monologue = state.get("inner_monologue", "")
    response_text = state.get("response_text", "")
    
    # ログファイルへの保存
    log_data = {
        "audio_input": audio_text, 
        "inner_monologue": inner_monologue, 
        "response_text": response_text
    }
    with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_data, ensure_ascii=False) + "\n")
            
    # 記憶の重要度評価と保存（裏で走る軽い処理なので現状維持）
    eval_prompt = PROMPTS["memory_evaluation"].format(
        audio_text=audio_text, 
        response_text=response_text, 
        inner_monologue=inner_monologue
    )
    importance_str = generate_text_from_ollama(eval_prompt)
    
    importance = 5.0
    match = re.search(r'\d+', importance_str)
    if match:
        importance = float(match.group())
        importance = max(1.0, min(10.0, importance))
        
    memory_text = f"ユーザー: {audio_text} | AI: {response_text}"
    memory_store.save_memory(memory_text, metadata={"importance": importance})
    
    # --- 🌟 音声出力の処理 ---
    # 推論モデル特有の <think>...</think> ブロックを正規表現で綺麗に削除
    clean_response = re.sub(r'<think>.*?</think>', '', response_text, flags=re.DOTALL).strip()
    
    # エラーメッセージ以外で、かつ文字が存在する場合のみVOICEVOXで喋らせる
    if clean_response and "エラー" not in clean_response:
        print(f"[Output] 読み上げテキスト: {clean_response}")
        tts_output.speak(clean_response)
        
    # 次のノード（状態）へ渡すために、掃除済みのテキストで上書きしておく
    state["response_text"] = clean_response
    
    return state
