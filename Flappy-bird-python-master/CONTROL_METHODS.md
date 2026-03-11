# Flappy Bird - Ba Cách Điều Khiển

Game Flappy Bird hỗ trợ **3 cách điều khiển bằng thị giác máy tính**:

## 1️⃣ Điều Khiển Bằng Ánh Mắt (Eye Blink)

**File sử dụng:** `gesture_control.py`

**Cách hoạt động:**
- Nhấp mắt (blink) = Chim bay lên
- Webcam hiển thị 2 mắt với màu sắc khác nhau
- Hiển thị EAR (Eye Aspect Ratio) để giám sát

**Cách sử dụng:**
```python
from gesture_control import detect_jump, close_gesture_control
```

**Ưu điểm:**
- Không cần tay nên phù hợp khi có tay bận
- Tự nhiên và trực quan
- Hiệu quả cao trong điều kiện ánh sáng tốt

---

## 2️⃣ Điều Khiển Bằng Cử Chỉ Tay (Thumb + Index Pinch)

**File sử dụng:** `gesture_control_hand.py`

**Cách hoạt động:**
- Chạm ngón cái và ngón trỏ lại với nhau (pinch/vuốt) = Chim bay lên
- Webcam hiển thị chỉ 2 ngón tay (ngón cái xanh lá, ngón trỏ xanh lam)
- Hiển thị khoảng cách giữa 2 ngón tay

**Cách sử dụng:**
```python
from gesture_control_hand import detect_jump, close_gesture_control
```

**Ưu điểm:**
- Chính xác hơn (phát hiện khoảng cách cụ thể)
- Dễ điều chỉnh độ nhạy
- Hoạt động tốt trong mọi điều kiện ánh sáng

---

## 3️⃣ Điều Khiển Bằng Tư Thế Cơ Thể (Pose Detection)

**File sử dụng:** `gesture_control_pose.py`

**Cách hoạt động:**
- Nâng tay lên trên đầu/vai = Chim bay lên
- Webcam hiển thị toàn bộ tư thế cơ thể với các điểm đặc trưng
- Hiển thị đường ngưỡng để biết khi nào tay được nâng đủ cao

**Cách sử dụng:**
```python
from gesture_control_pose import detect_jump, close_gesture_control
```

**Ưu điểm:**
- Hoạt động từ xa, không cần áp sát camera
- Phù hợp chơi đứng hoặc đi lại
- Cách tương tác tự nhiên nhất

---

## Chuyển Đổi Giữa Ba Cách Điều Khiển

**Trong file `flappy.py`, chỉ cần thay đổi dòng import:**

```python
# Để sử dụng điều khiển bằng ánh mắt
from gesture_control import detect_jump, close_gesture_control

# Hoặc để sử dụng điều khiển bằng cử chỉ tay
from gesture_control_hand import detect_jump, close_gesture_control

# Hoặc để sử dụng điều khiển bằng tư thế cơ thể
from gesture_control_pose import detect_jump, close_gesture_control
```

Phần còn lại của code vẫn giữ nguyên - cả ba file đều có hàm `detect_jump()` và `close_gesture_control()` với cùng cách hoạt động!

---

## Tùy Chỉnh Độ Nhạy

### Cho điều khiển bằng ánh mắt (`gesture_control.py`):
```python
self.eye_aspect_ratio_threshold = 0.28  # Tăng: dễ phát hiện hơn, Giảm: cứng hơn
```

### Cho điều khiển bằng cử chỉ tay (`gesture_control_hand.py`):
```python
self.pinch_threshold = 33  # Giảm: cứng hơn, Tăng: dễ hơn
```

### Cho điều khiển bằng tư thế (`gesture_control_pose.py`):
```python
self.raise_hand_threshold = 0.4  # Khoảng cách tay phải cách vai (0.0 - 1.0)
self.hand_raise_threshold_frames = 3  # Số frame liên tiếp để xác nhận nâng tay
```

---

## Bàn Phím Vẫn Hoạt Động

Bất kể chọn cách nào, bạn vẫn có thể dùng:
- **SPACE** hoặc **UP ARROW** để điều khiển chim

---

## Ghi Chú

✅ Cả ba file đều dùng MediaPipe (không cần download model riêng)
✅ Cả ba hỗ trợ webcam và hiển thị real-time
✅ Tùy chọn linh hoạt - chọn cách phù hợp nhất với bạn

