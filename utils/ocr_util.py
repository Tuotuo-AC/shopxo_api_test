import io
import pytesseract
from PIL import Image, ImageFilter

# ========== 指定tesseract路径 ==========
pytesseract.pytesseract.tesseract_cmd = r'D:\Tesseract-OCR\tesseract.exe'

class OcrUtil:
    @staticmethod
    def _preprocess_image(img):
        """灰度、二值化、中值滤波去噪"""
        img = img.convert('L')
        threshold = 150
        img = img.point(lambda p: p > threshold and 255)
        img = img.filter(ImageFilter.MedianFilter(size=3))
        return img

    @staticmethod
    def recognize_code(img_bytes, max_retries=3):
        """
        识别验证码图片二进制流
        :param img_bytes: 验证码图片 bytes
        :param max_retries: 重试次数
        :return: 4 位数字验证码字符串
        """
        for attempt in range(max_retries):
            img = Image.open(io.BytesIO(img_bytes))
            processed_img = OcrUtil._preprocess_image(img)
            code = pytesseract.image_to_string(
                processed_img,
                config='--psm 8 -c tessedit_char_whitelist=0123456789'
            ).strip()
            if len(code) >= 4:
                return code[:4]
        return ""
