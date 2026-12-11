# Báo cáo cá nhân · Day 25 — Trần Đức Hải (P2)

- **MSSV:** `202603151`
- **Họ và tên:** Trần Đức Hải
- **Vai trò:** Phụ trách nhật ký mở box và sửa, ngân sách mở box, báo cáo lỗi model, phiếu lỗi
- **Mã vai:** `P2` (Phụ trách nhật ký: `audit_log.csv`, `fix_log.csv`, `model_defect_report.md`)
- **Nhóm:** `N009` · **Lớp:** `K5-L2`

---

## 1. Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| **T1 · Frame đo mốc đối chiếu** | Pre-label tiết kiệm khoảng `33,8%` công (`10,6` so với `16,0`) nhưng phải lọc gần nửa số box là box ma điểm tin cậy thấp (`score < 0,4`). | Các box `Car` gần có `score >= 0,85` khớp tốt; box xa `>35 m` hoặc `score < 0,35` hay đặt nhầm lên vật cản. | So sánh tiếp tỷ lệ lỗi theo 3 khoảng cách `<15 m`, `15–30 m`, `30–50 m` ở T5. |
| **Lô của tôi ở vòng 1 (`lo3`, `lo4`)** | `lo3` nghi `L-YAW` trên `Cyclist` (`70%` cặp song song ngược hướng); `lo4` rõ ràng `L-SIZE` trên `Car` (`0%` trong Bảng 4.3, `e3=35,6%`). | `batch_report.json` và `flags.csv` chỉ ra `lo4` có tới 49 cờ `E3`, còn `lo3` có tỷ lệ `Cyclist` ngược hướng vượt trội các lô khác. | Chuyển danh sách box ưu tiên kèm `pp_id` của `lo3, lo4` cho P3 mở xác nhận và sửa ở Vòng 2. |
| **Lô của tôi ở vòng 2 (`lo1`, `lo2`)** | `lo1` bị lỗi cả lô **`L-XY`** (lệch ngang `~(+0,4; -0,4 m)`); `lo2` không có lỗi cả lô (**`L-NONE`**). | Ở `lo1`, cả `Car` và `Cyclist` đều trượt khỏi cụm điểm LiDAR cùng một chiều (`alignment_gain=1,496` khi dịch `(-0,4; +0,4 m)`). Ở `lo2`, box khớp LiDAR và camera tốt. | Đã sửa `lo1_fixed.json`, làm sạch thêm `lo2_fixed.json` và tinh chỉnh `dz` về mốc tham chiếu, ghi đầy đủ vào `fix_log.csv`. |
| **Lô của tôi ở vòng 3 (`lo6`)** | Sau sửa, `lo6_fixed.json` đã hạ đáy box sát mặt đất, hết lỗi cả lô `L-Z` (`L-NONE`). | Trước sửa `Car dz_ground=+0,52 m` (`e2=77,8%`), `Cyclist +0,55 m`; sau sửa `lo6_fixed.json` giảm còn `+0,21 m` và `+0,05 m`, view bên trên CVAT khớp mặt đường. | Đưa `lo6_fixed.json` vào rút mẫu QC độc lập 60 box (`seed = N009`). |
| **Một cảnh báo của script mà tôi cho là nhầm** | Cảnh báo `L-Z` của bản starter trên `lo1` (`Cyclist -1,18 m`), thực chất `lo1` bị lệch ngang `L-XY` khiến vòng lấy mặt đất cục bộ bị ảnh hưởng. | Khi soi trực tiếp `lo1` ở Vòng 2 thấy box bị dịch ngang trên mặt bằng chứ không bay lơ lửng như `lo6`. | Dùng `batch_checks.py` bản nâng cấp (đo `base - ground_z` + `alignment_gain`) đã tách rõ `lo1: L-XY` và `lo6: L-Z`. |
| **Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa** | Một số box `Car` ở `lo4` nằm trong vùng biên Bảng 4.3 (chưa bị cờ `E3`) nhưng khi soi LiDAR + camera vẫn bị bóp ngắn/hẹp so với thân xe thật, và một vài xe lớn bị gắn nhầm `Car` thay vì `Bus`/`Truck`. | Ví dụ ở `lo4` (`s03f52:p42`, `s04f07:p9`), cụm điểm cản trước/sau và nóc xe vượt ra ngoài khung box pre-label `0,3–0,5 m`. | Phóng lại kích thước sát cụm điểm LiDAR, phân loại lại `Bus`/`Truck` và ghi vào phiếu lỗi `TK-1.md`. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**
Sau khi tổng hợp `audit_log.csv` (`32/40` lượt) và đối chiếu Day 24, tôi nhận ra nếu không ghi log ngay lúc mở box thì rất dễ mất kiểm soát ngân sách; việc khóa quy trình ghi `audit_log.csv` + `fix_log.csv` song song từng vòng giúp đối chiếu ngược mọi quyết định rất minh bạch.

---

## 2. Exit ticket

### Câu 1: Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.
- **Khác biệt:** Lỗi một box (`E1`–`E8`) xảy ra cục bộ, rời rạc trên từng đối tượng riêng lẻ; còn **lỗi cả lô** (`L-XY`, `L-Z`, `L-SIZE`, `L-YAW`, `L-OTHER`) lặp đồng loạt theo cùng một hướng/hệ số trên cả một class hoặc toàn bộ lô, thể hiện rõ qua chỉ số thống kê toàn lô và sửa được bằng phép biến đổi chung.
- **Ví dụ xác minh được:** Mã **`L-XY`** ở **`lo1`**. Khi dịch toàn bộ box trong `data/lo1/prelabel.json` theo vector `(-0,4 m; +0,4 m)`, số điểm LiDAR trên mặt đất lọt vào bên trong các box tăng từ `28.735` lên `42.977` (**`+49,6%`**, `alignment_gain = 1,496`), trong khi `lo2, lo3, lo5, lo6` đều đạt cực đại ngay tại `(0,0; 0,0)` (`gain = 1,000`).

### Câu 2: Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.
- **Bằng chứng giữ hay hoàn tác:** Giữ phép sửa khi (1) chạy lại `src/batch_checks.py --fixed` cho thấy hết cờ `L-*`, các chỉ số lỗi `E2/E3/E6` cải thiện rõ rệt và không làm phát sinh lỗi mới; (2) người phụ trách Vòng 3 mở xác minh độc lập ít nhất **2 box khác** (chưa mở ở Vòng 2) trên CVAT thấy box ôm sát cụm điểm LiDAR và khớp ảnh camera. Nếu chỉ số tệ hơn bản gốc thì hoàn tác ngay.
- **Chỉ số trước và sau sửa (`lo1` — `L-XY`):** Trước sửa `lo1` bị cờ `L-XY` (`alignment_gain = 1,496`), `Car e2 = 35%`, `e6 = 9%`, `in_table_43 = 57%`. Sau sửa (`lo1_fixed.json`), `lo1` hết cờ (`L-NONE`), `Car e2` giảm xuống `10%`, `e6 = 0%`, `in_table_43` tăng lên `68%`, được P3 xác minh độc lập trên `s04f15:p2` và `s05f10:p3`.

### Câu 3: Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?
- Nhóm phải xem hết cả 7 box đó, **bắt buộc chọn và giữ quyết định `Hold`** (không đổi sang Release/Rework ở `verdict_revised.json`), điền `root_cause` hợp lệ và **ghi trường `"qc_shortfall"`** giải thích rõ lý do thiếu mẫu (ví dụ `"Còn 7 box đủ điều kiện trong bán kính 50 m sau sửa"`) trong **`ket-qua/diagnosis.json`** (và ghi tổng số box thực tế vào `ket-qua/decision.md` nếu tổng cả 6 lô < 60).
