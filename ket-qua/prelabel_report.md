# Pre-label có tiết kiệm công không · Nhóm N009

Frame đo đối chiếu: `s03f14` · bản CSV sau khi sửa: `local/t1_fix_lo3.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre_lo3.csv local/t1_fix_lo3.csv --frame s03f14`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 5 | 8 | 12 | 3 | 10,6 |
| pre-label → mốc chuẩn đối chiếu | 5 | 8 | 12 | 3 | 10,6 |
| bản bạn sửa → mốc chuẩn đối chiếu | 16 | 0 | 0 | 0 | 0,0 |

Vẽ mới toàn bộ tốn `1 × 16 = 16,0`. Sửa pre-label tiết kiệm được: **`5,4` công (`33,8%` so với vẽ từ đầu)**, tuy nhiên gần nửa số box pre-label ban đầu (`12/25`) là box ma điểm tin cậy thấp cần xóa.

Một lỗi `checks.py` bắt được: box có `< 5` điểm LiDAR (`E6`) và box lệch độ cao đáy `> 0,3 m` (`E2`) hoặc sai kích thước ngoài ±15% Bảng 4.3 (`E3`). · Một lỗi nó bỏ sót: box ngược hướng `180°` (`E1`) trên `Cyclist` và box ma đặt trên tường/cây có nhiều hơn 5 điểm LiDAR.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| `s03f14` | `p1` | Car | `0.94` | Điểm tin cậy cao (`>0.9`), cụm điểm LiDAR dày sát 4 mặt xe, kích thước nằm trọn Bảng 4.3, đáy bám mặt đất |
| `s03f14` | `p4` | Car | `0.91` | Xe gần `<20 m`, không bị che khuất, hướng yaw song song trục đường và khớp ảnh camera |
| `s03f14` | `p9` | Car | `0.86` | Cụm điểm chữ L rõ góc cản trước/hông xe, vị trí và độ cao khớp mặt đường |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| `s03f14` | `p17` | Cyclist | `0.58` | Góc yaw `192,7°` quay ngược `179°` so với dòng xe cùng chiều, soi camera thấy đầu xe ngược mũi tên cuboid |
| `s03f14` | `p25` | Cyclist | `0.52` | Quay ngược `176,1°` tương tự `p17`, dấu hiệu lỗi hệ thống `L-YAW` trên `Cyclist` |
| `s03f14` | `p22` | Car | `0.29` | Điểm tin cậy rất thấp (`<0.35`), đặt trên bụi cây/lề đường xa `>35 m`, không có vật thật trên camera (`E6`) |

Tôi tin model ở **class `Car` trong bán kính `< 25 m` có `pp_score >= 0,75`** vì tỷ lệ khớp hình học cao và ít phải chỉnh sửa; ngược lại **không tin** ở các box `pp_score < 0,45`, các vật nhỏ (`Cyclist`/`Pedestrian`) ở xa `> 30 m`, và luôn phải kiểm tra lại hướng `yaw` bằng ảnh camera.
