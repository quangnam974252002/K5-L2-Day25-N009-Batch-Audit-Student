# Quyết định cho 6 batch · Nhóm N009

Seed QC: `random.seed("N009")` · lệnh: `python scripts/qc_sample.py draw data --group N009 --fixed ket-qua --out ket-qua/qc.csv` · số box: 60

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---|---:|---|---|
| lo1 | Release | L-XY (đã sửa trong `lo1_fixed.json`) | 1 | 0 | model | QC 8 box (`1/8` E2 chinh, `12,5%`, `0` nang); `batch_report_sau_sua.json`: `L-NONE` (`e2 Car 35%→10%`) |
| lo2 | Release | L-NONE (đã làm sạch trong `lo2_fixed.json`) | 1 | 0 | — | QC 11 box (`1/11` E2 chinh, `9,1%`, `0` nang); `batch_report_sau_sua.json`: `L-NONE` (`Car in43 51%→65%`) |
| lo3 | Release | L-YAW Cyclist (đã sửa trong `lo3_fixed.json`) | 0 | 1 | model | QC 11 box (`1/11` E2 nang, `9,1%`, `0` chinh); `batch_report_sau_sua.json`: `L-NONE` (`ngược hướng 70%→0%`) |
| lo4 | Release | L-SIZE Car (đã sửa trong `lo4_fixed.json`) | 0 | 1 | model | QC 11 box (`1/11` E2 nang, `9,1%`, `0` chinh); `batch_report_sau_sua.json`: `L-NONE` (`e3 Car 35,6%→4%`) |
| lo5 | Release | L-NONE (đã làm sạch trong `lo5_fixed.json`) | 1 | 1 | — | QC 9 box (`2/9` E2, `22,2%`); `batch_report_sau_sua.json`: `L-NONE` (`Car in43 69%→77%`, `e2 29%→10%`) |
| lo6 | Release | L-Z toàn lô (đã sửa trong `lo6_fixed.json`) | 1 | 1 | cảm biến | QC 10 box (`1` E2 nang + `1` E3 chinh, `20,0%`); `batch_report_sau_sua.json`: `L-NONE` (`dz Car +0,52→+0,21 m`) |

Luật quyết định nhóm dùng: Giữ đúng luật trong `README.md` và `scripts/qc_sample.py`: xét trên bản **sau khi sửa** (`lo1_fixed.json` … `lo6_fixed.json`). Cả 6 lô đều có `n >= 8` box đủ điều kiện QC, không còn lô nào bị cờ trong `batch_report_sau_sua.json`, và không có mã lỗi chính nào lặp vượt ngưỡng `30%` trong mẫu QC (`9,1%–22,2%`), nên cả 6 lô đều chọn **Release** (các lỗi lẻ còn lại đã ghi vào phiếu lỗi `TK-1`–`TK-3`).
