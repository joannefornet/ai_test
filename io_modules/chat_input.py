import pytchat
from typing import List

class YouTubeChatReader:
    """
    pytchatを用いてYouTube Liveのチャット欄からコメントを取得するクラス。
    """
    def __init__(self, video_id: str):
        """
        指定した動画IDのライブチャットに接続します。
        
        Args:
            video_id (str): YouTubeの動画ID (URLの v= に続く文字列)
        """
        self.video_id = video_id
        self.chat = None
        
        try:
            self.chat = pytchat.create(video_id=self.video_id)
            print(f"[Chat] YouTube Live (ID: {self.video_id}) のチャットに接続しました。")
        except Exception as e:
            print(f"[Chat] チャットの接続に失敗しました: {e}")

    def get_latest_comments(self) -> List[str]:
        """
        前回取得時から現在までに溜まった新しいコメントを取得し、リスト形式で返します。
        この関数は定期的に（例: 数秒おきに）呼び出されることを想定しています。
        """
        comments = []
        if not self.chat or not self.chat.is_alive():
            print("[Chat] チャットストリームが切断されているか、終了しています。")
            return comments

        try:
            # 取得可能な新しいコメントを取り出す
            for c in self.chat.get().sync_items():
                # 'ユーザー名: コメント内容' の形式にフォーマット
                formatted_comment = f"{c.author.name}: {c.message}"
                comments.append(formatted_comment)
                
            if comments:
                print(f"[Chat] 新しいコメントを {len(comments)} 件取得しました。")
                
            return comments
            
        except Exception as e:
            print(f"[Chat] コメント取得中にエラーが発生しました: {e}")
            return comments

if __name__ == "__main__":
    # テスト実行用（実際の配信中のVideo IDを指定してください）
    # test_video_id = "YOUR_VIDEO_ID_HERE"
    # reader = YouTubeChatReader(test_video_id)
    # print(reader.get_latest_comments())
    pass
