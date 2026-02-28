import os
import tempfile
import requests
import wave
import pyaudio

class TTSOutput:
    """
    VOICEVOXを利用してテキストを音声に合成し、再生するクラス。
    """
    def __init__(self, host="127.0.0.1", port=50021, speaker_id=8):
        # 春日部つむぎ（ノーマル）のデフォルトIDは8
        self.base_url = f"http://{host}:{port}"
        self.speaker_id = speaker_id

    def speak(self, text: str):
        if not text:
            return

        print(f"[TTS] 音声合成中... (VOICEVOX 春日部つむぎ / 話者ID: {self.speaker_id})")
        
        # 1. 音声合成用のクエリを作成
        query_payload = {"text": text, "speaker": self.speaker_id}
        try:
            query_res = requests.post(f"{self.base_url}/audio_query", params=query_payload)
            query_res.raise_for_status()
            audio_query = query_res.json()
        except Exception as e:
            print(f"[TTS] VOICEVOXとの通信エラー(audio_query): {e}")
            print("[TTS] ※ 警告: バックグラウンドで「VOICEVOX」アプリが起動しているか確認してください！")
            return

        # 2. クエリを元に音声データ(WAV)を合成
        synth_payload = {"speaker": self.speaker_id}
        try:
            synth_res = requests.post(
                f"{self.base_url}/synthesis",
                params=synth_payload,
                json=audio_query
            )
            synth_res.raise_for_status()
            audio_data = synth_res.content
        except Exception as e:
            print(f"[TTS] VOICEVOXとの通信エラー(synthesis): {e}")
            return

        # 3. 合成した音声データの再生
        self._play_audio(audio_data)

    def _play_audio(self, audio_data: bytes):
        # PyAudioで再生するために、一時的にWAVファイルとして保存
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_wav:
            temp_wav.write(audio_data)
            temp_wav_path = temp_wav.name

        try:
            # 使い終わったら自動でファイルを閉じるように with 構文を使用 (WinError 32 対策)
            with wave.open(temp_wav_path, 'rb') as wf:
                p = pyaudio.PyAudio()

                # 出力ストリームを開く
                stream = p.open(format=p.get_format_from_width(wf.getsampwidth()),
                                channels=wf.getnchannels(),
                                rate=wf.getframerate(),
                                output=True)

                # 音声を再生
                chunk = 1024
                data = wf.readframes(chunk)
                while data:
                    stream.write(data)
                    data = wf.readframes(chunk)

                # ストリームを閉じる
                stream.stop_stream()
                stream.close()
                p.terminate()
        except Exception as e:
            print(f"[TTS] 音声再生エラー: {e}")
        finally:
            # 使い終わった一時ファイルを安全に削除
            try:
                if os.path.exists(temp_wav_path):
                    os.remove(temp_wav_path)
            except OSError as e:
                # 万が一Windowsの機嫌が悪くて消せなくても、動作が止まらないように無視する
                # print(f"[TTS] 一時ファイルの削除をスキップしました: {e}") # デバッグ用
                pass

# シングルトンとしてインスタンス化（アプリ全体で共有）
tts_output = TTSOutput()
