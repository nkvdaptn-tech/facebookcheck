# FacebookBox V1
Python 3.10+. Bot thử nghiệm cho Reel/video công khai, không đăng nhập Facebook.

1. Upload các file vào thư mục gốc repository.
2. Đặt biến môi trường BOT_TOKEN bằng token mới từ BotFather (revoke token cũ).
3. Cài: `python -m pip install -r requirements.txt`
4. Chạy: `python bot.py`
5. Tùy chọn trình duyệt: `python -m playwright install chromium` (máy chủ cần thư viện hệ thống Chromium); đặt USE_BROWSER=1. Mặc định tắt để tiết kiệm RAM.

Không tải video. Không đoán số liệu thiếu. yt-dlp có thể không trả followers, username, views hoặc ngày đăng. Trình duyệt chỉ thử đóng hộp thoại có nút đóng và đọc metadata ngày đăng hoặc dòng followers trên trang người đăng nếu có URL rõ ràng; không đảm bảo lấy được views khi yt-dlp thất bại. Không vượt qua yêu cầu đăng nhập bắt buộc. Chưa kiểm thử mạng Facebook/Telegram trên Instabox. Mốc 30 ngày tính theo timestamp chính xác; nếu chỉ có ngày thì chưa kết luận. Không dùng chung token với bot Instagram.
