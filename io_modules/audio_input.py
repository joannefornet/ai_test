import os
import tempfile
import speech_recognition as sr
from faster_whisper import WhisperModel

class AudioTranscriber:
    """
    faster-whisperを用いて音声データをテキストに変換するクラス。
    マイクからの自動録音と無音検出に対応しています。
    """
    def __init__(self, model_size: str = "base", device: str = "cpu", compute_type: str = "int8"):
        print(f"[Audio] faster-whisperモデル({model_size})をCPUモードでロード中...")
        try:
            self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
            self.recognizer = sr.Recognizer()
            print("[Audio] モデルのロードが完了しました。")
            
            # デバッグ用：認識されているマイク一覧を表示
            print("\n[Audio] --- 認識可能なマイクデバイス一覧 ---")
            try:
                for index, name in enumerate(sr.Microphone.list_microphone_names()):
                    print(f"  [{index}] {name}")
            except Exception as e:
                print(f"  マイクの取得に失敗しました: {e}")
            print("------------------------------------------")
            
        except Exception as e:
            print(f"[Audio] モデルのロードに失敗しました: {e}")
            self.model = None

    def record_and_transcribe(self) -> str:
        if not self.model:
            return ""

        # マイクを音声ソースとして使用
        try:
            # 別のマイクを使いたい場合は、sr.Microphone(device_index=1) のようにインデックスを指定します
            with sr.Microphone(device_index=10) as source:
                print("\n[Audio] 周囲のノイズレベルを調整中... (静かにしてください)")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                
                # 感度の閾値を表示（この数値が高いほど、より大きな声を出さないと拾ってくれません）
                print(f"[Audio] 現在の感度閾値: {self.recognizer.energy_threshold} (低いほど小さな音を拾います)")
                
                # もし上の閾値が「1000」等を超えていて声を拾ってくれない場合、
                # 以下のコメントアウトを外して強制的に感度を高く（数値を低く）設定できます。
                # self.recognizer.energy_threshold = 300 
                
                print("[Audio] 🎤 話しかけてください... (話し終わると自動で認識します)")
                
                # timeout: 何秒間無音が続いたら諦めるか(発話開始までの待機時間)
                audio = self.recognizer.listen(source, timeout=10.0, phrase_time_limit=30.0)
                print("[Audio] 録音完了。文字起こしを開始します...")
                
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
                    temp_audio.write(audio.get_wav_data())
                    temp_audio_path = temp_audio.name
                
                segments, info = self.model.transcribe(temp_audio_path, beam_size=5, language="ja")
                
                result_text = ""
                for segment in segments:
                    result_text += segment.text
                    
                if os.path.exists(temp_audio_path):
                    os.remove(temp_audio_path)
                    
                if result_text:
                    print(f"[Audio] 認識結果: {result_text.strip()}")
                    
                return result_text.strip()
                
        except sr.WaitTimeoutError:
            print("[Audio] 音声が検出されませんでした（タイムアウト）。感度が低いか、マイクがミュートの可能性があります。")
            return ""
        except OSError as e:
            print(f"[Audio] マイクへのアクセスエラーが発生しました。デバイスが接続されているか確認してください: {e}")
            return ""
        except Exception as e:
            print(f"[Audio] 音声認識中にエラーが発生しました: {e}")
            return ""

# シングルトンとしてインスタンス化
audio_transcriber = AudioTranscriber()
