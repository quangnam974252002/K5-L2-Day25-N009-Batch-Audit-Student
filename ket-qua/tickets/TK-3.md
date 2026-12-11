# TK-3 · Toàn bộ box ở lo6 bay cao hơn mặt đường khoảng +0,52 m (L-Z)

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-Z (gây lỗi E2 hàng loạt trên mọi class)
- **Hiện tượng:** Toàn bộ box ở `lo6` (192 box trong bán kính 50 m) bị nâng cao hơn mặt đất đồng loạt hơn `0,5 m`: `Car` (`n = 117`) có `median(base - ground_z) = +0,518 m` (`77,8%` dính cờ `E2`), `Cyclist` (`n = 56`) có `+0,555 m` (`71,4%` `E2`), `Pedestrian` (`n = 5`) có `+0,873 m` (`80,0%` `E2`).
- **Bằng chứng:** `ket-qua/batch_report.json` (rule `batch_rule_base` cắm cờ `lo6: L-Z`, `median_base_car = -1.23` so với mốc VF `-1.74`, `median_dz_ground_car = +0.518`, `suggested_dz_car = -0.518`, so với 5 lô còn lại chỉ lệch `+0,05..+0,14 m`); `ket-qua/flags.csv` ghi nhận `135` cờ `E2` ở `lo6` (cao nhất cả 6 lô). Quan sát góc nhìn bên (side view) trên CVAT xác nhận đáy cuboid lơ lửng rõ rệt phía trên mặt đường LiDAR và cắt qua nóc/thân trên của xe.
- **Ví dụ:**
  - `s01f43`, `p10` (`pp_id=185`, `Car`): đáy gốc `-1,29 m` so với mặt đất `-1,81 m` (lệch `+0,53 m`) → bản sửa `p13`: đáy `-1,66 m` (còn `+0,16 m`).
  - `s01f43`, `p11` (`pp_id=81`, `Car`): đáy gốc `-1,21 m` so với mặt đất `-1,79 m` (lệch `+0,58 m`) → bản sửa `p1`: đáy `-1,50 m` (còn `+0,29 m`).
  - `s01f43`, `p19` (`pp_id=996`, `Car`): đáy gốc `-1,30 m` so với mặt đất `-1,86 m` (lệch `+0,56 m`) → bản sửa `p3`: đáy `-1,72 m` (còn `+0,14 m`).
- **Tác động:** Ảnh hưởng toàn bộ 192 box thuộc mọi class (`Car`, `Cyclist`, `Pedestrian`) trong `lo6`. Nếu Release bản gốc, phần lớn box có tâm 3D lệch `> 0,3 m` (và IoU 3D giảm mạnh), bắt buộc phải sửa lại toàn bộ lô.
- **Đề nghị:** Đội model/pipeline kiểm tra lại thông số độ cao cảm biến LiDAR (`z_offset` trong bước tiền xử lý/calibration của `lo6`) đang bị cộng thừa khoảng `+0,5 m`, và thêm bước kiểm tra tự động `|median(base - ground_z)| <= 0,25 m` trước khi đóng gói pre-label.
- **Đã làm:** P1 đã hạ chuẩn độ cao các box về sát mặt đường và làm sạch box ma thành `ket-qua/lo6_fixed.json` (`56` box trong 50 m). Sau sửa (`ket-qua/batch_report_sau_sua.json`), `lo6` sạch cờ (`L-NONE`), `median_dz_ground` của `Car` giảm từ `+0,52 m` xuống `+0,21 m`, `Cyclist` từ `+0,55 m` xuống `+0,05 m`, tỷ lệ `E2` giảm mạnh (`Car: 71% → 28%`, `Cyclist: 68% → 12%`).
