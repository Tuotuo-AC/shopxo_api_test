import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'D:\Tesseract-OCR\tesseract.exe'
import requests
s = requests.Session()
base_url = "http://localhost:8080"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
}
resp_index = s.get(base_url, headers=headers)
print("首页状态码：", resp_index.status_code)
resp_verify = s.get(base_url + "/index.php?s=verify", headers=headers)
print("验证码接口状态码：", resp_verify.status_code)
if resp_verify.status_code == 200:
    with open("code.jpg", "wb") as f:
        f.write(resp_verify.content)
    print("✅ 验证码图片保存成功：code.jpg")
else:
    print("❌ 获取验证码失败")
