# Báo cáo cá nhân · Nguyễn Sơn Tùng

- **MSSV:** `202603053`
- **Mã vai:** `P4`
- **Vai trò:** Phụ trách hướng dẫn
- **Lô Vòng 1:** `lo6`
- **Lô Vòng 2:** `lo5`
- **Lô Vòng 3:** `lo3`, `lo4`

## Phần việc đã thực hiện

- Thống nhất hướng giải thích kế hoạch, ngưỡng mã lỗi và luật Release/Hold/Rework.
- Đối chiếu cảnh báo script: `lo6 = L-Z`, `lo1 = L-XY`, `lo3 = L-YAW`, `lo4 = L-SIZE`; `lo2`, `lo5 = L-NONE`.
- Ghi nhận `lo6` có độ cao đáy lệch mặt đất ở `Car` và `Cyclist`, nên cần kiểm camera trước khi kết luận.
- Ghi nhận `lo5` không có cảnh báo script cả lô; mọi kết luận phải dựa trên kiểm trực tiếp và không được biến một lỗi lẻ thành lỗi cả lô.
- Đối chiếu `lo3` và `lo4` sau sửa: script sau sửa không còn cắm cờ `L-YAW` và `L-SIZE`.

## Bằng chứng chính

- `lo6`: `Car`, 117 box có ground_z, median(base-ground_z) = `+0.518 m`, E2 = `77.8%`; `Cyclist`, 56 box, median = `+0.555 m`, E2 = `71.4%`.
- `lo1`: dịch tối ưu `(-0.4, +0.4)` m, alignment_gain = `1.496`, số điểm trong box tăng `28.735 -> 42.977` (`+49.6%`).
- `lo3`: `7/10` cặp song song Cyclist-Car bị lệch yaw >135°, trước sửa.
- `lo4`: `Car` median `3.54 × 1.49 × 1.27 m`, 0% trong Bảng 4.3 và 35.6% E3; sau sửa median `4.00 × 1.85 × 1.48 m`, E3 giảm còn 4%.
- Sau sửa, `batch_report_sau_sua.json` không còn cảnh báo `L-*` ở cả 6 lô (`lo1`–`lo6`).

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| **T1 · Frame đo mốc đối chiếu** | Tại frame `s01f43`, box `lo6` `p10` (`pp_id=185`, `Car`) có đáy `-1.29 m`, mặt đất `-1.81 m`, nên đáy lệch `+0.53 m`; đây là mốc cho phép so với các lô còn lại. | Khung frame này cho thấy box bay cao phía trên mặt đường, chứ không chỉ dựa trên trung vị cả lô. | Tiếp tục mở lại frame có box khác nhau để xác nhận phép sửa không chỉ đúng một box đại diện. |
| **Lô của tôi ở vòng 1 (`lo6`)** | `lo6` có cảnh báo cả lô `L-Z` thực sự ở nhiều class, không nên kết luận từ một box duy nhất. | `Car` 117 box có ground_z, median(base-ground_z) = `+0.518 m`, E2 = `77.8%`; `Cyclist` 56 box, median = `+0.555 m`, E2 = `71.4%`. | Mở lại hai frame có box khác nhau sau sửa để xác nhận độ cao đáy không còn nhô cao so với mặt đất. |
| **Lô của tôi ở vòng 2 (`lo5`)** | Không có lỗi cả lô `L-NONE`; kết luận phụ thuộc kiểm trực tiếp vì script không cắm cờ. | `lo5` không có cảnh báo script cả lô; các sai lệch lẻ phải ghi riêng, không suy rộng thành lỗi cả lô. | P1/P2 kiểm một số box Pedestrian/Car nghi ngờ E2/E6 và ghi phiếu lỗi từng box. |
| **Lô của tôi ở vòng 3 (`lo3`, `lo4`)** | Xác minh sau sửa: `lo3` hết `L-YAW`, `lo4` hết `L-SIZE`; phép sửa đúng có số đo toàn lô cải thiện. | `lo3`: trước sửa `7/10` cặp Cyclist-Car lệch yaw >135°. `lo4`: median Car tăng `3.54 × 1.49 × 1.27 m` thành `4.00 × 1.85 × 1.48 m`, E3 giảm `35.6% -> 4.0%`. | Mở ít nhất hai box khác nhau trên CVAT/BEV và chạy lại script trên bản fixed. |
| **Một cảnh báo của script mà tôi cho là nhầm** | Bản starter `batch_rule_base` báo nhầm `L-Z` ở `lo1`, `lo3`, `lo4`; đó không phải lỗi `L-Z` thật ở các lô này. | Starter so `median(base)` với `REF_BASE` cố định, không trừ `ground_z` tại box, và có thể để class nhỏ (`n=5..7`) kích hoạt cờ. Ví dụ `Car` ở `lo3` có median base `-1.719 m`, ở `lo4` `-1.699 m`, gần mốc tham chiếu `-1.74 m`. | Đo `base - ground_z` và yêu cầu đủ mẫu cùng tỷ lệ E2; `script_note.md` ghi rõ ba cảnh báo nhầm đã hết sau điều chỉnh. |
| **Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa** | Box `lo6/s01f43:p10` (`pp_id=185`, `Car`) ban đầu có thể bị giữ nếu chỉ nhìn box riêng, nhưng số đo cho thấy đáy `-1.29 m` so với mặt đất `-1.81 m`, lệch `+0.53 m`, nên phải hạ xuống. | Trong bản sửa, box tương ứng `p13` có đáy `-1.66 m`, còn lệch `+0.16 m`; dấu hiệu LiDAR/mặt đất cho thấy cần giữ là lỗi bộ hạ độ cao thay vì giữ nguyên. | P1 ghi box, frame, trước/sau và mã `E2` trong nhật ký/phiếu; P4 đối chiếu kết quả thay vì tự báo đã mở CVAT. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**
Ban đầu tôi dự kiến dùng một cờ script làm căn cứ duy nhất cho Release/Hold. Sau đối chiếu dữ liệu, tôi đổi sang quy tắc: cảnh báo cả lô chỉ kết luận khi có mã `L-*` lặp cùng chiều trên class/lô đủ mẫu; lỗi lẻ phải được ghi thành E-* và xử lý từng box. Tôi đã trực tiếp đối chiếu số liệu/script và bản fixed của `lo3`/`lo4`; đối với `lo6_fixed.json`, tôi chưa có bằng chứng mình đã tự mở camera/LiDAR nên chỉ đối chiếu theo báo cáo và mẫu QC của P1/P2/P3. Nhóm giữ **Release** cho `lo6` vì bản fixed sạch cảnh báo cả lô và mã lỗi lặp trong mẫu QC không vượt 30%.

## Exit ticket

### Câu 1: Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận.

**Lỗi một box** là sai lệch riêng trên một frame/đối tượng, trong khi **lỗi cả lô** là cùng một độ lệch lặp có hệ thống trên phần lớn box của một class hoặc cả lô. Ở `lo4`, mã **`L-SIZE`** trên class `Car` có bằng chứng định lượng: trong 135 box, kích thước trung vị trước sửa là `3.54 × 1.49 × 1.27 m`, `0.0%` nằm trong Bảng 4.3 và `48/135` (`35.6%`) dính `E3`. Có thể đối chiếu `ket-qua/batch_report.json` và `ket-qua/batch_report_sau_sua.json` để xác minh kết quả trước/sau.

### Câu 2: Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước/sau và cách xác minh trên box khác.

Ví dụ `lo4`: kích thước trung vị `Car` tăng từ `3.54 × 1.49 × 1.27 m` lên `4.00 × 1.85 × 1.48 m`, tỷ lệ `E3` giảm từ `35.6%` xuống `4.0%`, đồng thời báo cáo sau sửa không còn cờ `L-SIZE` hay cờ `L-*` mới. Đây là bằng chứng **giữ phép sửa** nếu số đo cả lô cải thiện và kiểm tra box độc lập không cho thấy sai lệch mới. Bằng chứng box khác được ghi ở `TK-1`: `s03f52:p7` và `s04f07:p9` trong `lo4_fixed.json`; nếu kiểm tra cho thấy box sửa lệch thêm hoặc số đo sau sửa xấu hơn, cần hoàn tác phần sửa đó.

### Câu 3: Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?

Nhóm chọn **Hold** vì lô không đủ điều kiện QC tối thiểu. Lệnh rút mẫu vẫn có thể bù box từ các lô khác, nhưng số lượng thực tế của lô đó phải được ghi trung thực. Trong mục `lo<n>` của `ket-qua/diagnosis.json`, ghi `"qc_shortfall": "Còn 7 box đủ điều kiện QC trong bán kính 50 m sau sửa"` cùng `root_cause`; nếu tổng 6 lô cũng dưới 60 box, ghi số tổng thực tế ở `ket-qua/decision.md`. Quyết định sửa `Hold` không được đổi thành `Release` chỉ vì đã bù mẫu.
