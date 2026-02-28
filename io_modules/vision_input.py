import base64
import numpy as np
import cv2
import mss

def capture_screen_as_base64(monitor_number: int = 1) -> str:
    """
    指定したモニターの画面をキャプチャし、Base64エンコードされたJPEG文字列を返します。
    
    Args:
        monitor_number (int): キャプチャするモニターの番号（1がメインモニター）
        
    Returns:
        str: Base64エンコードされた画像文字列。取得失敗時は空文字を返します。
    """
    try:
        with mss.mss() as sct:
            # モニター情報の取得
            monitors = sct.monitors
            if monitor_number >= len(monitors):
                print(f"[Vision] エラー: モニター番号 {monitor_number} が見つかりません。")
                return ""
                
            monitor = monitors[monitor_number]
            
            # 画面キャプチャの実行
            sct_img = sct.grab(monitor)
            
            # mssの画像をnumpy配列（BGRA）に変換し、BGRに変換（OpenCV用）
            img_np = np.array(sct_img)
            img_bgr = cv2.cvtColor(img_np, cv2.COLOR_BGRA2BGR)
            
            # STEP3-VL-10Bへの入力用に、画像をJPEGにエンコードして圧縮
            # ※解像度が高すぎるとVRAMを逼迫するため、必要に応じてリサイズ処理をここに追加します
            # 例: img_bgr = cv2.resize(img_bgr, (1280, 720))
            
            _, buffer = cv2.imencode('.jpg', img_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
            
            # Base64文字列に変換
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            print("[Vision] 画面キャプチャを正常に取得・エンコードしました。")
            return img_base64
            
    except Exception as e:
        print(f"[Vision] 画面キャプチャ中にエラーが発生しました: {e}")
        return ""

if __name__ == "__main__":
    # テスト実行用
    b64_str = capture_screen_as_base64()
    print(f"取得したBase64文字列の長さ: {len(b64_str)}")
