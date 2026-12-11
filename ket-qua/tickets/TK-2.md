# TK-2 · Toàn bộ box Cyclist ở lo3 bị quay ngược hướng 180° (L-YAW)

- **Mã:** TK-2
- **Batch:** lo3
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-YAW (gây lỗi E1 hàng loạt trên class Cyclist)
- **Hiện tượng:** Các box `Cyclist` trong `lo3` bị quay ngược hướng khoảng `180°` (`π rad`) so với chiều di chuyển thực tế và dòng xe `Car` đi song song: trong bán kính `8 m`, có `7/10` (`70,0%`) cặp `Cyclist–Car` song song và `7/17` (`41,2%`) tổng số cặp bị lệch hướng `> 135°` (trung vị góc lệch `107,9°`), cao vượt trội so với các lô không lỗi (`lo2: 0%`, `lo4: 27%`, `lo5: 23%`).
- **Bằng chứng:** `ket-qua/batch_report.json` (rule `batch_rule_yaw` cắm cờ `lo3: L-YAW`, `opposite_rate_parallel = 0.7`, `opposite_rate_all = 0.412`, `median_yaw_diff_deg = 107.9`, `suggested_dyaw_rad = 3.1416`). Xác nhận trực tiếp trên CVAT kèm 7 ảnh camera (P3 kiểm tra trên nhiều frame `s03f14`, `s03f45`, `s05f24`) cho thấy đầu xe máy/xe đạp hướng ngược hoàn toàn với mũi tên hướng của cuboid pre-label.
- **Ví dụ:**
  - `s03f14`, `p17` (`pp_id=101`, `Cyclist`): yaw pre-label gốc `192,7°` → sau sửa `p3`: `13,8°` (đảo ngược `179,0°`).
  - `s03f14`, `p25` (`pp_id=787`, `Cyclist`): yaw pre-label gốc `187,0°` → sau sửa `p2`: `10,9°` (đảo ngược `176,1°`).
  - `s03f45`, `p2` (`pp_id=277`, `Cyclist`): yaw pre-label gốc `173,6°` → sau sửa `p5`: `0,6°` (đảo ngược `173,0°`).
- **Tác động:** Ảnh hưởng toàn bộ class `Cyclist` ở `lo3` (`38` box trong pre-label gốc, `23` box thật sau khi lọc box ma). Nếu Release bản gốc, toàn bộ `Cyclist` đều mắc lỗi hướng nặng `E1` (`> 90°`), gây sai lệch hoàn toàn bài toán dự đoán quỹ đạo và tránh va chạm cho phương tiện hai bánh.
- **Đề nghị:** Đội model kiểm tra lại quy ước góc hướng (`yaw` / `heading_bin`) hoặc phép chuyển đổi hệ trục KITTI ↔ VF riêng cho class `Cyclist` ở nhánh sinh pre-label của `lo3` (đang bị cộng lệch `π rad`), đồng thời kiểm tra chéo hướng `Cyclist` với dòng `Car` lân cận trước khi phát hành lô.
- **Đã làm:** P3 đã xoay chuẩn lại hướng `~180°` cho toàn bộ `Cyclist` trong `lo3`, kết hợp lọc box ma điểm thấp và xuất `ket-qua/lo3_fixed.json` (`92` box). Sau sửa (`ket-qua/batch_report_sau_sua.json`), `lo3` sạch cờ (`L-NONE`), tỷ lệ `Cyclist` ngược hướng song song giảm từ `70,0%` xuống `0,0%`, tỷ lệ `E2` trên `Cyclist` giảm từ `39,0%` xuống `4,0%`.
