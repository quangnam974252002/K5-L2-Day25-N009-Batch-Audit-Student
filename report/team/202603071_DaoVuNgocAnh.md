# Báo cáo cá nhân · Day 25 — Đào Vũ Ngọc Anh (P3)


- **MSSV:** 603071\n- **Họ và tên:** Đào Vũ Ngọc Anh
- **Mã vai:** `P3` (Phụ trách script: `src/batch_checks.py`, `scripts/fix_lot.py`, `ket-qua/script_note.md`)
- **Nhóm:** `N009` · **Lớp:** `K5-L2`

---

## 1. Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| **T1 · Frame đo mốc đối chiếu** | Pre-label giúp giảm công vẽ mới trên các xe `Car` gần rõ điểm, nhưng tốn công xóa box ma điểm thấp và chỉnh hướng/kích thước. | Box `score >= 0,7` thường bám đúng cụm điểm xe; box `score < 0,4` xuất hiện nhiều trên bụi cây, tường, vật cản. | Kiểm tra thêm các đối tượng nhỏ (`Pedestrian`, `Cyclist`) ở khoảng cách > 30 m nơi model dễ bỏ sót. |
| **Lô của tôi ở vòng 1 (`lo5`)** | Không có lỗi cả lô (`L-NONE`), chỉ có lỗi lẻ ở một vài box `Pedestrian` và box ma. | `Car` (`n=123`) có `dz_ground=+0,14 m`, `in_table_43=69%`, `e3=0%`; `gain=1,000`; `Cyclist` ngược hướng song song chỉ `23%`. Riêng `Pedestrian` (`n=10`) có `dz=+0,49 m` nhưng mẫu quá nhỏ. | Bàn giao 2–3 box `Pedestrian` & `Car` bị cờ `E2/E6` của `lo5` cho P4 kiểm tra ở Vòng 2 để xác nhận không sót lỗi ẩn. |
| **Lô của tôi ở vòng 2 (`lo3`, `lo4`)** | `lo3` bị lỗi cả lô **`L-YAW`** trên `Cyclist` (lật `180°`); `lo4` bị lỗi cả lô **`L-SIZE`** trên `Car` (thu nhỏ ~`0,85×`). | `lo3`: `7/10` (`70%`) cặp `Cyclist–Car` song song ngược hướng `>135°`, camera xác nhận đầu xe ngược mũi tên cuboid (`s03f14:p17` lệch `179°`). `lo4`: `Car` trung vị `3,54×1,49×1,27 m`, `0%` trong Bảng 4.3, `e3=35,6%`, LiDAR thân xe tràn ra ngoài hộp. | Đã sửa hoàn chỉnh `lo3_fixed.json` (`92` box) & `lo4_fixed.json` (`87` box); chạy `batch_report_sau_sua.json` xác nhận cả hai về `L-NONE` và chuyển P4 xác minh Vòng 3. |
| **Lô của tôi ở vòng 3 (`lo1`, `lo2`)** | Sau sửa, `lo1_fixed.json` đã hết lệch ngang `L-XY` và `lo2_fixed.json` giữ ổn định `L-NONE`, đủ điều kiện QC & `Release`. | `lo1` trước sửa có `alignment_gain=1,496` ở `(-0,4; +0,4 m)`, `e2 Car=35%`; sau sửa sạch cờ `L-NONE`, `e2 Car` giảm còn `10%`, `e6=0%`. `lo2` giữ `L-NONE`, `Car in_table_43` tăng `51% → 65%`. | Đưa cả 6 lô vào rút mẫu QC độc lập (`seed = N009`, 60 box) để chốt quyết định trước `lock-d25`. |
| **Một cảnh báo của script mà tôi cho là nhầm** | Rule starter `batch_rule_base` cắm cờ nhầm `L-Z` cho `lo1`, `lo3`, `lo4` (chỉ có `lo6` là `L-Z` thật). | Starter so cứng `median(base)` với `REF_BASE` mà không trừ mặt đất thực địa `ctx.ground_z(box)`, lại cho 1 class nhỏ (`n=5..7`) kích hoạt cờ dù `Car` bình thường (`lo3: -1,719 m`, `lo4: -1,699 m`). | Đã nâng cấp `batch_rule_base` dùng `median(base - ground_z)` kèm ngưỡng `n_ground >= 12` và `e2_rate >= 50%`, loại sạch 3 cảnh báo nhầm. |
| **Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa** | Một số box `Car` ở `lo4` nằm trong vùng biên Bảng 4.3 (chưa bị cờ `E3`) nhưng khi soi LiDAR + camera vẫn bị bóp ngắn/hẹp so với thân xe thật, và một vài xe lớn bị gắn nhầm `Car` thay vì `Bus`/`Truck`. | Ví dụ ở `lo4` (`s03f52:p42`, `s04f07:p9`), cụm điểm cản trước/sau và nóc xe vượt ra ngoài khung box pre-label `0,3–0,5 m`. | Phóng lại kích thước sát cụm điểm LiDAR, phân loại lại `Bus`/`Truck` và ghi vào phiếu lỗi `TK-1.md`. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**
Ban đầu tôi dự định chỉ đo `L-XY` bằng trung vị `x - median(points_in)`, nhưng khi đối chiếu 6 lô phát hiện tia LiDAR chỉ chiếu mặt gần xe nên `Car` ở cả lô sạch (`lo2`, `lo6`) cũng bị lệch tâm `+0,55..+0,67 m`. Tôi đã đổi sang quét độ tăng điểm LiDAR trong box (`alignment_gain`), giúp bắt chính xác duy nhất `lo1` (`gain=1,496`) mà không báo nhầm lô nào.

---

## 2. Exit ticket

### Câu 1: Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.
- **Khác biệt:** **Lỗi một box** (`E1`–`E8`) xuất hiện rải rác, ngẫu nhiên trên từng đối tượng riêng lẻ (ví dụ một xe bị che khuất sinh box ma `E6` hoặc lệch tâm cục bộ `E7`), không cùng chiều trên cả lô và phải sửa từng box. Ngược lại, **lỗi cả lô** (`L-Z`, `L-SIZE`, `L-XY`, `L-YAW`, `L-OTHER`) lặp có hệ thống theo **cùng một kiểu và cùng một chiều** trên phần lớn hoặc toàn bộ một class (hoặc cả lô), làm lệch hẳn phân bố thống kê so với chuẩn vật lý/các lô còn lại và thường khắc phục được bằng một phép biến đổi hình học chung cho cả lô.
- **Ví dụ minh họa có thể xác minh độc lập:** Mã **`L-SIZE`** trên class `Car` ở **`lo4`**. Trong `data/lo4/prelabel.json` (`n = 135` box `Car` trong bán kính `50 m`), trung vị kích thước `(l, w, h)` chỉ là **`3,54 × 1,49 × 1,27 m`**, tỷ lệ box nằm trong Bảng 4.3 (`3,8–5,3 × 1,7–2,1 × 1,4–2,1 m`) bằng **`0,0%`** và tỷ lệ dính cờ `E3` là **`35,6%`** (trong khi 5 lô còn lại trung vị `Car` đạt `3,99–4,39 × 1,72–1,83 × 1,49–1,56 m`, `e3 <= 2%`). Bất kỳ ai chạy lại `python src/batch_checks.py data` đều tái lập được đúng các số đo này.

### Câu 2: Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.
- **Điều kiện giữ hay hoàn tác:** Chỉ **giữ** bản sửa khi đồng thời đạt hai bằng chứng:
  1. **Chỉ số định lượng trên toàn lô cải thiện rõ rệt** khi chạy lại `src/batch_checks.py --fixed` (hết cờ `L-*`, các tỷ lệ lỗi `E2/E3/E6` giảm mạnh và không làm phát sinh cờ lỗi mới hay đẩy công sửa vượt bản gốc). Nếu chỉ số xấu đi hoặc công sửa tăng, bắt buộc **hoàn tác** (xóa `lo<n>_fixed.json` khỏi `ket-qua/`).
  2. **Xác minh trực quan độc lập trên ít nhất 2 box KHÁC** (chưa từng mở ở Vòng 2) bởi người phụ trách Vòng 3: đẩy `lo<n>_fixed.json` lên CVAT, kiểm tra cả góc nhìn từ trên xuống (BEV), góc nhìn bên (side view) và 7 ảnh camera để chắc chắn phép sửa không chỉ khớp vài box mẫu mà đúng trên toàn bộ lô.
- **Chỉ số trước và sau sửa cụ thể (`lo4` — `L-SIZE` trên `Car`):**
  - **Trước sửa:** trung vị `Car` = `3,54 × 1,49 × 1,27 m`, `in_table_43 = 0,0%`, `e3_rate = 35,6%`, `e2_rate = 27,0%`, bị cờ **`lo4: L-SIZE`**.
  - **Sau sửa (`lo4_fixed.json`):** trung vị `Car` = `4,00 × 1,85 × 1,48 m`, `in_table_43 = 40,0%`, `e3_rate = 4,0%`, `e2_rate = 3,0%`, sạch cờ **`L-NONE`**, và được xác minh trực quan trên các box khác (`s03f52:p7`, `s04f07:p9`).

### Câu 3: Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?
- Vì lô có **dưới 8 box** đủ điều kiện QC trong bán kính `50 m`, lệnh `qc_sample.py draw` sẽ rút toàn bộ 7 box đó (và bù thêm từ lô khác cho đủ 60).
- Nhóm phải xem hết cả 7 box đó, **bắt buộc chọn quyết định `Hold`** (và giữ nguyên `Hold` đến lúc nộp `submit-d25`, không đổi trong `verdict_revised.json`), điền `root_cause` hợp lệ, đồng thời **ghi rõ trường `"qc_shortfall"`** (ví dụ: `"qc_shortfall": "Còn 7 box đủ điều kiện QC trong bán kính 50 m sau sửa"`) ngay trong mục của lô đó ở tệp **`ket-qua/diagnosis.json`** (nếu tổng cả 6 lô cộng lại < 60 box thì ghi thêm số thực tế vào **`ket-qua/decision.md`**).
