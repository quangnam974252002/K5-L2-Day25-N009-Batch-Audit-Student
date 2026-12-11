# Kế hoạch kiểm định · Nhóm N009

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z` — sai độ cao cả lô):** Có ít nhất một lô bị dịch độ cao đáy box đồng loạt trên các class chính do sai hiệu chỉnh trục z. **Bác bỏ nếu** mọi lô đều có `|median(base - ground_z)| <= 0,20 m` và tỷ lệ cờ `E2 < 50%` trên mọi class có `n_ground >= 12`.
- **H2 (`L-SIZE` — sai kích thước cả lô):** Có ít nhất một lô bị co giãn kích thước `(l, w, h)` đồng loạt trên class `Car` (hoặc class có `n >= 12`). **Bác bỏ nếu** mọi lô đều có tỷ lệ `Car` nằm trong Bảng 4.3 ≥ `25%` và tỷ lệ cờ `E3 < 25%`.
- **H3 (`L-XY` — lệch vị trí ngang cả lô):** Có ít nhất một lô bị dịch mặt bằng `(x, y)` giữa tâm box và cụm điểm LiDAR vật thể. **Bác bỏ nếu** quét dịch chuyển 2D `(dx, dy)` trên mọi lô đều cho độ dịch `< 0,35 m` hoặc mức tăng điểm LiDAR trong box `alignment_gain < 1,25`.
- **H4 (`L-YAW` — ngược hướng cả lô):** Có ít nhất một lô bị quay ngược hướng `180°` trên class `Cyclist`. **Bác bỏ nếu** tỷ lệ `Cyclist` lệch yaw `> 135°` so với `Car` gần nhất trong `8 m` (xét các cặp song song cùng trục đường, `n_parallel >= 5`) ở mọi lô đều `< 60%` và xác nhận camera không thấy quay ngược hàng loạt.

## 2. Thống kê sẽ tính (script `src/batch_checks.py`)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box `z − h/2` và `median(base - ground_z)`, tỷ lệ `E2` | Car, Cyclist, Pedestrian, Truck, Bus (`n >= 5`) | `REF_BASE` trong README và `ctx.ground_z(box)` | `n_ground >= 12`, `|median_dz_ground| > 0,30 m` và `e2_rate >= 50%` (hoặc ≥ 2 class cùng chiều) → `L-Z` |
| Trung vị `(l, w, h)`, tỷ lệ trong Bảng 4.3, tỷ lệ `E3` | Car, Cyclist, Pedestrian, Truck, Bus (`n >= 5`) | Bảng 4.3 (`SIZES`) và `Car` chuẩn VF (`4,42×1,80×1,55 m`) | `n >= 12` và (`in_table_43 < 25%` & `e3_rate >= 25%`) hoặc `e3_rate >= 35%` → `L-SIZE` |
| Trung vị `(dx, dy)` với `ctx.points_in` và mức tăng điểm quét 2D `alignment_gain` | Car, Cyclist, Pedestrian + toàn lô | Điểm LiDAR trên mặt đất (`z >= ground + 0,25 m`) & 6 lô chéo nhau | `shift_norm >= 0,35 m` và `alignment_gain >= 1,25` → `L-XY` |
| Tỷ lệ `Cyclist` lệch yaw `> 135°` so với `Car` gần nhất trong `8 m` | Cyclist (`ctx.neighbors(8 m)`) | Hướng `Car` song song gần nhất + đối chiếu ảnh camera ≥ 2 lần | `n_parallel >= 5`, `opposite_rate_parallel >= 60%`, `opposite_rate_all >= 35%` → `L-YAW` |
| Tỷ lệ cờ box theo mã `E2`, `E3`, `E6` | Toàn lô & từng class | Đối chiếu chéo 6 lô | `n >= 20` và `e6_rate >= 60%` → `L-OTHER` |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 1 | 6 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 2 | 7 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

Cách rút box: Với lô bị script cắm cờ, mở 2 box bị cảnh báo nặng nhất + 1 box điển hình trong bán kính 50 m ở Vòng 2, và mở thêm 2 box khác ở Vòng 3 để xác minh sau sửa. Với lô `L-NONE`, mở 2 box ngẫu nhiên/nghi ngờ để tránh bỏ sót lỗi script không bắt được (như `L-YAW` Car hoặc `E4`).

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa **3 box**, xem đủ BEV, góc nhìn bên (side view) và 7 ảnh camera để xác nhận trước khi sửa cả batch.
- Coi batch không có lỗi hàng loạt khi không có rule nào vượt ngưỡng so với mặt đất/Bảng 4.3/các lô còn lại; vẫn mở ngẫu nhiên **2 box** để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi: (1) script lệch rõ trên class có đủ mẫu (`n >= 12` hoặc `n_parallel >= 5`) so với chuẩn & các lô khác, **VÀ** (2) soi trực quan xác nhận ≥ 2/3 hoặc 3/3 box cùng mắc một lỗi cùng chiều.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- Thay đổi 16:15: Giảm lượt mở ở 2 lô sạch `lo2`, `lo5` xuống 4 lượt/lô (2 Vòng 2 + 2 Vòng 3) và dùng 6 lượt/lô cho 4 lô có lỗi cả lô (`lo1`, `lo3`, `lo4`, `lo6`, tổng thực dùng 32/40 lượt) vì `batch_checks.py` phân tách rõ 4 lô lỗi và 2 lô sạch.
