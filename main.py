import sys
from core.graph import create_agent_graph
from core.state import AgentState
from io_modules.audio_input import audio_transcriber

def main():
    print("=============================================")
    print(" AITuber Assistant System - Voice Mode")
    print(" (Ollama + Qwen2.5-7B 検証フェーズ)")
    print("=============================================")

    # LangGraphの初期化
    app = create_agent_graph()

    print("\nシステムが起動しました。「Ctrl+C」を押すと強制終了します。")

    try:
        while True:
            # 1. マイクからの音声入力を取得 (話し終わるまで待機)
            user_input = audio_transcriber.record_and_transcribe()
            
            # 音声が認識されなかった場合（タイムアウト等）は最初に戻る
            if not user_input:
                continue
                
            # 特定のキーワードで終了できるようにする
            if user_input.lower() in ['exit', 'quit', '終了', '終了して']:
                print("システムを終了します。")
                break

            # 2. 視聴者からのコメント入力をシミュレートする
            # （本番運用ではここがAPIからの自動取得に置き換わります）
            chat_input = input("視聴者コメント (カンマ区切りで複数可、なしの場合はそのままEnter) > ")
            
            if chat_input.strip():
                chat_comments = [c.strip() for c in chat_input.split(',')]
            else:
                chat_comments = []

            # 3. 入力情報をAgentStateにセット
            current_state: AgentState = {
                "current_image_base64": None,
                "audio_text": user_input,
                "chat_comments": chat_comments,
                "past_memory": "",
                "inner_monologue": "",
                "response_text": "",
                "error_message": None
            }

            # LangGraphの実行
            result_state = app.invoke(current_state)
            
            # 結果のCUI出力
            print("\n" + "="*50)
            print(f"🧠 【心の声 (Inner Monologue)】\n{result_state.get('inner_monologue')}")
            print("-" * 50)
            print(f"🗣️ 【AIの発話 (Response)】\n{result_state.get('response_text')}")
            print("="*50)

    except KeyboardInterrupt:
        print("\nシステムを強制終了します。")
    except Exception as e:
        print(f"\n予期せぬエラーが発生しました: {e}")

if __name__ == "__main__":
    main()
