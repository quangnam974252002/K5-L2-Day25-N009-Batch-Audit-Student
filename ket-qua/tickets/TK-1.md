# TK-1 · Toàn bộ box Car ở lo4 bị thu nhỏ đồng loạt cả 3 chiều (L-SIZE)

- **Mã:** TK-1
- **Batch:** lo4
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-SIZE (gây lỗi E3 hàng loạt trên class Car)
- **Hiện tượng:** Toàn bộ 135 box `Car` trong bán kính 50 m ở `lo4` bị thu nhỏ đồng loạt khoảng 13–15% ở cả 3 chiều: kích thước trung vị chỉ còn `3,54 × 1,49 × 1,27 m` (`0,0%` nằm trong Bảng 4.3 `3,8–5,3 × 1,7–2,1 × 1,4–2,1 m`), tỷ lệ cờ `E3` đạt `35,6%` (48/135 box), trong khi `Cyclist` (`n = 30`) cùng lô vẫn bình thường (`96,7%` trong Bảng 4.3, `0%` E3).
- **Bằng chứng:** `ket-qua/batch_report.json` (rule `batch_rule_size` cắm cờ `lo4: L-SIZE`, `median_lwh_car = [3.54, 1.486, 1.274]`, `in_table_43_car = 0.0`, `e3_rate_car = 0.356`, so với 5 lô còn lại trung vị `Car` đạt `3,99–4,39 × 1,72–1,83 × 1,49–1,56 m`); `ket-qua/flags.csv` ghi nhận 49 cờ `E3` ở `lo4` (cao gấp 5–24 lần các lô khác). Soi trực tiếp trên CVAT (cả góc nhìn bên và ảnh camera, P3 kiểm tra) xác nhận thân xe LiDAR tràn ra ngoài 4 mặt và nóc của box pre-label ở các xe ô tô.
- **Ví dụ:**
  - `s03f52`, `p42` (`pp_id=526`, `Car`): pre-label gốc `3,41 × 1,54 × 1,31 m` (nhỏ hơn biên dưới Bảng 4.3 ở cả 3 chiều) → bản sửa `p7`: `3,89 × 1,94 × 1,58 m`.
  - `s04f07`, `p9` (`pp_id=579`, `Car`): pre-label gốc `3,42 × 1,48 × 1,29 m` → bản sửa `p9`: `4,36 × 1,86 × 1,85 m`.
  - `s03f52`, `p3` (`pp_id=741`, `Car`): pre-label gốc `3,37 × 1,46 × 1,26 m` → bản sửa `p1`: `3,37 × 1,74 × 1,49 m`.
- **Tác động:** Ảnh hưởng toàn bộ 135 box `Car` ở `lo4` (chiếm `79,4%` tổng số box trong lô). Nếu Release bản gốc, mọi box `Car` đều lệch cạnh `> 0,2 m` (tính là phải sửa), làm hỏng toàn bộ dữ liệu huấn luyện/đánh giá 3D IoU của class `Car` và kéo chi phí sửa lên rất cao.
- **Đề nghị:** Đội model/pipeline kiểm tra lại hệ số scale kích thước đầu ra (anchor/regression scale) cho class `Car` ở cấu hình sinh pre-label của `lo4` (đang bị nhân hệ số khoảng `~0,85`), đồng thời bổ sung bước kiểm tra tự động tỷ lệ kích thước `Car` theo Bảng 4.3 trước khi xuất lô.
- **Đã làm:** P3 đã sửa hoàn chỉnh toàn bộ `lo4` trong CVAT và xuất thành `ket-qua/lo4_fixed.json` (87 box sạch: phóng chuẩn lại kích thước `Car` với tỉ lệ trung vị `l × 1,10`, `w × 1,21`, `h × 1,14`, xóa box ma điểm thấp, bổ sung xe bị thiếu và phân loại lại `Bus`/`Truck`). Sau sửa (`ket-qua/batch_report_sau_sua.json`), `lo4` sạch cờ (`L-NONE`), trung vị `Car` đạt `4,00 × 1,85 × 1,48 m`, tỷ lệ `E3` giảm mạnh từ `35,6%` xuống `4,0%`, `E2` từ `27,0%` xuống `3,0%`, `E6` từ `7,0%` xuống `0,0%`.
