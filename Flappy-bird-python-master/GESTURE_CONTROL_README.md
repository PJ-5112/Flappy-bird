# Flappy Bird với Điều Khiển Bằng Cử Chỉ Tay

Game Flappy Bird được nâng cấp với tính năng nhận diện cử chỉ tay bằng MediaPipe.

## Yêu Cầu

- Python 3.7+
- Webcam (để nhận diện tay)

## Cài Đặt

1. Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

## Cách Chơi

### Điều khiển bằng cử chỉ tay:
- **Pinch (Vuốt)**: Chạm ngón cái và ngón trỏ lại với nhau để làm chim bay lên
- Khoảng cách nhận diện: ~30 pixels
- Webcam sẽ mở ra và hiển thị tay của bạn để giám sát

### Điều khiển bằng bàn phím (vẫn hoạt động):
- **SPACE** hoặc **UP ARROW**: Làm chim bay lên

## Chi Tiết Kỹ Thuật

### File gesture_control.py
- Sử dụng MediaPipe để nhận diện điểm đặc trưng của tay
- Phát hiện cử chỉ pinch (chạm) giữa ngón cái (landmark 4) và ngón trỏ (landmark 8)
- Chỉ kích hoạt nhảy khi phát hiện sự chuyển tiếp từ không pinch sang pinch (không nhảy liên tục)

### Các Điểm Mốc Tay (Hand Landmarks):
- Landmark 4: Đầu ngón cái (Thumb tip)
- Landmark 8: Đầu ngón trỏ (Index finger tip)

## Tùy Chỉnh

Bạn có thể điều chỉnh độ nhạy của cử chỉ pinch trong file `gesture_control.py`:

```python
self.pinch_threshold = 30  # Giảm giá trị này để cứng hơn, tăng để mềm hơn
```

## Ghi Chú

- Đảm bảo đủ ánh sáng khi chơi để webcam có thể nhận diện tay rõ ràng
- Bạn có thể đóng cửa sổ webcam bằng cách nhấn 'q' hoặc đóng từ nút X
- Game sẽ tự động dọn dẹp tài nguyên khi thoát

## Lỗi Thường Gặp

**1. Lỗi "No module named 'mediapipe'"**
- Giải pháp: Cài đặt lại mediapipe
```bash
pip install --upgrade mediapipe
```

**2. Webcam không hoạt động**
- Đảm bảo không có ứng dụng khác đang sử dụng webcam
- Kiểm tra quyền cấp quyền camera cho Python

**3. Cử chỉ không được nhận diện**
- Đảm bảo bàn tay nằm trong khung hình
- Cố gắng có ánh sáng tốt hơn
- Kiểm tra xem MediaPipe có thể nhận diện tay không (xem đầu ra console)
