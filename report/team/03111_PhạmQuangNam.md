# Báo cáo cá nhân · Day 25

- MSSV: 03111 (mã đầy đủ 2A202603111)
- Họ và tên: Phạm Quang Nam
- Mã vai: P1 · Phụ trách QC
- Nhóm: 009 (nhóm 4 người)

## Phần việc của tôi

| Việc | Tệp | Kết quả |
| --- | --- | --- |
| Chuyển bản sửa tay trong CVAT của 6 lô sang định dạng lô | `ket-qua/lo1_fixed.json` … `lo6_fixed.json` | 6 tệp, đủ 6 frame mỗi lô; soát ánh xạ trường trên các box không bị di chuyển (0 box lệch kích thước) |
| Rút mẫu QC và chấm | `ket-qua/qc.csv` | 60 box với seed `"009"`: lo1 14, lo2 8, lo3 8, lo4 12, lo5 10, lo6 8. Mỗi box đo trên LiDAR (số điểm, đáy so với mặt đất, kích thước so với Bảng 4.3, tỉ lệ điểm nằm trong box), số đo ghi ở cột `note` |
| Quyết định 6 lô | `ket-qua/decision.md`, `ket-qua/diagnosis.json` | Cả 6 lô Release; không lô nào có một mã lặp trên > 30% mẫu QC |
| Vòng 1 · Đọc báo cáo script | lo1, lo2 | Xem bảng phiếu cá nhân bên dưới |
| Vòng 2 · Mở box và sửa | lo6 | |
| Vòng 3 · Xác minh sau sửa | lo5 | |

Kết quả QC theo lô (`qc_sample.py summary`):

| Lô | Số box | `nang` | `chinh` | Mã lặp nhiều nhất | Gợi ý |
| --- | ---: | ---: | ---: | --- | --- |
| lo1 | 14 | 0 | 1 | E3 1/14 | Release |
| lo2 | 8 | 2 | 1 | E3 1/8 | Release |
| lo3 | 8 | 0 | 1 | E3 1/8 | Release |
| lo4 | 12 | 0 | 0 | - | Release |
| lo5 | 10 | 1 | 0 | E2 1/10 | Release |
| lo6 | 8 | 1 | 2 | E2 2/8 | Release |

Điều tôi chưa kiểm: lượt QC dựa trên số đo LiDAR nên chưa bắt được E1 (ngược đầu–đuôi), E4 (sai class), E5 (thiếu box) và E8 (occluded). Các box `nang` cần mở lại trên CVAT: lo2 `s05f28 p16`, lo2 `s05f28 p26`, lo5 `s02f33 p11`, lo6 `s01f56 p7`.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | <điền: frame đã đo ở T1 và kết luận> | <điền> | <điền> |
| Lô của tôi ở vòng 1 (lo1, lo2) | lo1 có L-Z trên Cyclist; lo2 không có lỗi cả lô | lo1: đáy Cyclist trung vị −1,18 m (n=69) so với −1,55/−1,58 m ở lo3/lo5 và −1,56 m tham chiếu. lo2: script không cảnh báo, Car −1,75 m (n=61) khớp −1,74 m | lo1: xem thêm Pedestrian (−1,14 m nhưng chỉ n=9). lo2: Cyclist thấp hơn các lô khác (h 1,48 m so với ≈ 1,75 m), ghi phiếu lỗi |
| Lô của tôi ở vòng 2 (lo6) | L-Z trên mọi class, đã sửa | Đáy trung vị Car −1,23 m (n=128), cao hơn mặt đất quanh box +0,52 m; Cyclist −0,89 m (+0,55 m); Pedestrian −0,85 m | Sau sửa Car còn +0,21 m so với mặt đất (các lô khác +0,03 đến +0,06 m): cần soát thêm xem phép sửa đã gỡ hết chưa |
| Lô của tôi ở vòng 3 (lo5) | Không có lỗi cả lô, Release | Script không cảnh báo trước và sau sửa; QC 10 box: 1 `nang`, 0 `chinh` | Box `s02f33 p11` (Cyclist, đáy cao hơn mặt đất 1,29 m) là lỗi lẻ, ghi phiếu lỗi |
| Một cảnh báo của script mà tôi cho là nhầm | Cảnh báo L-Z ở lo3 | Chỉ dựa trên Pedestrian n=7 (−1,73 m); Car −1,72 m (n=138) và Cyclist −1,55 m (n=38) khớp tham chiếu | Script cần số box tối thiểu theo class trước khi cảnh báo lỗi cả lô |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo2 `s05f28 p16` (Car) | Box vẫn nằm trong tệp sau sửa nhưng đáy −1,99 m, thấp hơn mặt đất quanh box 1,19 m | Mở trên CVAT xem mặt đất ở đó là đường hay vật nhô lên, rồi sửa z |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: lo6 đang ghi Release vì E2 chỉ lặp 2/8 box (25%, dưới ngưỡng 30%) và `batch_report_sau_sua` không còn cảnh báo, nhưng Car sau sửa vẫn cao hơn mặt đất +0,21 m. Nếu phản biện cho thấy độ lệch này lặp trên nhiều box, tôi sẽ đề nghị đổi sang Hold.

## Exit ticket

**1. Lỗi cả lô khác lỗi một box thế nào?**
Lỗi cả lô là cùng một độ lệch lặp trên gần như mọi box của một class, nên thấy được ở trung vị của cả lô và lệch rõ so với các lô khác. Ví dụ `L-Z` ở lo6: đáy Car trung vị −1,23 m trên 128 box, cao hơn mặt đất quanh box +0,52 m, trong khi các lô khác chỉ +0,03 đến +0,09 m; Cyclist và Pedestrian cũng lệch cùng chiều. Lỗi một box chỉ xuất hiện riêng lẻ, ví dụ lo5 `s02f33 p11` đáy cao 1,29 m nhưng trung vị Cyclist lo5 vẫn −1,58 m (n=49), khớp tham chiếu −1,56 m. Lỗi lẻ ghi phiếu lỗi, không kết luận cả lô hỏng.

**2. Sau một phép sửa, bằng chứng nào cho tôi giữ hay hoàn tác?**
Tôi so chỉ số trước và sau sửa với tham chiếu. Ở lo4, kích thước Car trung vị từ 3,54 × 1,49 × 1,27 m (n=135) thành 4,00 × 1,85 × 1,48 m (n=72), về đúng mức các lô khác (≈ 4,0 × 1,73 × 1,50 m) và nằm trong Bảng 4.3, nên giữ. Để xác minh trên box khác, tôi dùng mẫu QC rút ngẫu nhiên: 12 box của lo4 không có lỗi `chinh` hay `nang`, và `batch_report_sau_sua` không còn cảnh báo Car. Nếu sau sửa chỉ số đi xa tham chiếu hơn, hoặc QC thấy một mã lặp trên > 30% mẫu, thì hoàn tác.

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC?**
Nhóm xem hết 7 box, chọn **Hold** và giữ Hold đến lúc nộp. Ghi `qc_shortfall` trong `ket-qua/diagnosis.json`, ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`, kèm `root_cause`. Lệnh rút mẫu tự bù box từ lô khác cho đủ 60, và số box thực tế ghi trong `decision.md`.

## Ghi chú dùng AI

Tôi dùng AI để viết script đo LiDAR cho QC (`local/qc_measure.py`) và soạn nháp các tệp quyết định. Tôi kiểm lại bằng cách đối chiếu ngưỡng với Bảng 4.3 và mã lỗi trong README, chạy `qc_sample.py summary` và `labkit`. Các box `nang` cần được mở lại trên CVAT trước khi nộp.
