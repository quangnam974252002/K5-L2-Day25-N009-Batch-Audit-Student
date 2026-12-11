# Báo cáo lỗi model · Nhóm N009

## 1. Tóm tắt

Qua kiểm định 6 lô pre-label 3D (`lo1`–`lo6`, 1.060 box trong bán kính 50 m), nhóm phát hiện **4 lô bị lỗi cả lô** rõ rệt: **`lo1` (`L-XY`)** lệch ngang `(+0,4; -0,4 m)`, **`lo3` (`L-YAW`)** quay ngược `180°` trên `Cyclist`, **`lo4` (`L-SIZE`)** thu nhỏ `Car` khoảng `0,85×`, và **`lo6` (`L-Z`)** nâng toàn bộ box bay cao `+0,52 m`. Hai lô **`lo2`** và **`lo5`** không có lỗi cả lô (`L-NONE`), chỉ tồn tại lỗi lẻ tự nhiên của model (box ma `E6` điểm tin cậy thấp, thiếu vật nhỏ ở xa `E5`, vài box `E2/E3`). Nhóm đã sửa toàn bộ 6 lô thành `lo1_fixed.json` … `lo6_fixed.json`; sau sửa, tổng cờ box giảm từ `516` xuống `67` và **6/6 lô đều sạch cờ (`L-NONE`)** trong `batch_report_sau_sua.json`.

## 2. Lỗi theo class × khoảng cách × batch

*(Tỷ lệ box dính ít nhất một cờ `E2/E3/E6` trên tổng số box trong bán kính 50 m trước khi sửa)*

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (34%) | 22/55 (40%) | 24/57 (42%) | flags.csv / prelabel.json |
| lo1 | Cyclist | 7/9 (78%) | 23/35 (66%) | 8/25 (32%) | flags.csv / prelabel.json |
| lo1 | Pedestrian | 0/1 (0%) | 2/3 (67%) | 4/5 (80%) | flags.csv / prelabel.json |
| lo2 | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | flags.csv / prelabel.json |
| lo2 | Cyclist | 0/3 (0%) | 5/16 (31%) | 4/11 (36%) | flags.csv / prelabel.json |
| lo2 | Pedestrian | 1/3 (33%) | 0/5 (0%) | 1/5 (20%) | flags.csv / prelabel.json |
| lo2 | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | flags.csv / prelabel.json |
| lo2 | Bus | - | - | 1/2 (50%) | flags.csv / prelabel.json |
| lo3 | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | flags.csv / prelabel.json |
| lo3 | Cyclist | 4/9 (44%) | 5/15 (33%) | 6/14 (43%) | flags.csv / prelabel.json |
| lo3 | Pedestrian | - | 1/3 (33%) | 2/4 (50%) | flags.csv / prelabel.json |
| lo4 | Car | 17/28 (61%) | 24/51 (47%) | 24/56 (43%) | flags.csv / prelabel.json |
| lo4 | Cyclist | 3/4 (75%) | 10/16 (62%) | 1/10 (10%) | flags.csv / prelabel.json |
| lo4 | Pedestrian | - | 0/2 (0%) | 2/3 (67%) | flags.csv / prelabel.json |
| lo5 | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | flags.csv / prelabel.json |
| lo5 | Cyclist | 3/4 (75%) | 9/24 (38%) | 6/21 (29%) | flags.csv / prelabel.json |
| lo5 | Pedestrian | 2/2 (100%) | 3/6 (50%) | 2/2 (100%) | flags.csv / prelabel.json |
| lo6 | Car | 29/32 (91%) | 32/51 (63%) | 32/45 (71%) | flags.csv / prelabel.json |
| lo6 | Cyclist | 9/9 (100%) | 25/31 (81%) | 6/19 (32%) | flags.csv / prelabel.json |
| lo6 | Pedestrian | - | 2/3 (67%) | 2/2 (100%) | flags.csv / prelabel.json |

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | `model` | Lệch ngang `L-XY` đồng đều `(+0,4; -0,4 m)` trên mọi class (`alignment_gain = 1,496` khi dịch `(-0,4; +0,4 m)`), xuất phát từ sai lệch tọa độ gốc đầu ra của bước suy luận pre-label |
| lo2 | `model` | Không có lỗi cả lô (`L-NONE`); nguồn pre-label không xuất `pp_score`, chỉ còn ít lỗi lẻ `E2/E3` ở `15–50 m` |
| lo3 | `model` | Toàn bộ `Cyclist` bị ngược hướng `180°` (`L-YAW`: `7/10` cặp song song trong `8 m` lệch `> 135°`, xác nhận camera `s03f14:p17, p25`), do sai quy ước hướng riêng nhánh `Cyclist` |
| lo4 | `model` | Toàn bộ `Car` bị thu nhỏ ~`0,85×` (`L-SIZE`: `0%` trong Bảng 4.3, `e3 = 35,6%`), do sai hệ số scale kích thước riêng cho class `Car` |
| lo5 | `model` | Không có lỗi cả lô (`L-NONE`); còn nhiều box ma điểm tin cậy thấp (`score < 0,45`) ở khoảng cách `15–50 m` |
| lo6 | `cảm biến` | Toàn bộ 3 class bay cao `+0,52..+0,55 m` trên mặt đất (`L-Z`: `Car e2 = 77,8%`, `Cyclist e2 = 71,4%`), đặc trưng của sai lệch `z_offset` độ cao gắn LiDAR |

## 4. So với Day 24

Đối chiếu trực tiếp với hai điểm yếu nổi bật nhất trong nhật ký kiểm định Day 24 của nhóm (`audit_log_r1.csv` & `audit_log_r2.csv`):
1. **Lỗi box ma (`E6`) và sai kích thước (`E3`) ở Day 24 (`r1: E6 = 24, E3 = 19`; `r2: E6 = 14, E3 = 4`):** Ở Day 24, lỗi `E3` và `E6` xuất hiện rải rác do thao tác vẽ tay thiếu chặt chẽ của từng người gán. Sang Day 25, model PointPillars cũng sinh rất nhiều box ma điểm tin cậy thấp (`score` trung vị `0,37–0,40` ở `lo3, lo4`) ở khoảng cách `30–50 m`, nhưng đặc biệt hơn là model tạo ra lỗi **`E3` mang tính hệ thống cả lô (`L-SIZE` ở `lo4`, 49 cờ `E3`)** mà người gán ở Day 24 không mắc đồng loạt.
2. **Lỗi lệch độ cao đáy box (`E2`) ở Day 24 (`r1: E2 = 5`, `r2: E2 = 16`):** Ở Day 24, người gán hay bỏ quên góc nhìn bên (side view) khiến một số box bị lơ lửng hoặc cắm đất cục bộ. Ở Day 25, lỗi này bùng phát ở quy mô cả lô tại `lo6` (`L-Z`, 135 cờ `E2`, bay cao đồng loạt `+0,52 m`) — cho thấy kiểm tra góc nhìn bên và đo `base - ground_z` tự động là tuyến phòng thủ bắt buộc cho cả người gán lẫn model.

## 5. Chưa xem

- **Các box ngoài bán kính `50 m`:** Toàn bộ script, chi phí sửa và QC chỉ xét trong bán kính ngang `50 m`, nên các vật thể ở `> 50 m` chưa được kiểm định.
- **Class mẫu rất nhỏ (`Bus`, `Truck` ở `lo2` và `Pedestrian` ở `lo4, lo6` có `n <= 5`):** Số lượng mẫu quá ít để kết luận thống kê ở cấp cả lô bằng script; nhóm chỉ kiểm chứng qua các box lọt vào mẫu QC 60 box.
- **Trường hợp thiếu box (`E5`) trên toàn bộ frame của các lô sạch:** Với ngân sách 40 lượt soi, nhóm tập trung xác minh lỗi cả lô và box bị cờ, chưa rà soát từng mét vuông mặt đường ở mọi frame của `lo2`, `lo5` ngoài các khung hình đã mở.
