# Báo cáo nhóm · Day 25 — Nhóm N009

- **Mã nhóm và level:** `N009` · Lớp `K5-L2`
- **Phân công chi tiết:** Xem [TEAM.md](../../TEAM.md)
  - `P1` — Phạm Quang Nam (`202603111`): Phụ trách QC (`qc.csv`, `decision.md`, sửa `lo6`)
  - `P2` — Trần Đức Hải (`202603151`): Phụ trách nhật ký (`audit_log.csv`, `fix_log.csv`, `model_defect_report.md`, sửa `lo1, lo2`)
  - `P3` — Đào Vũ Ngọc Anh (`202603071`): Phụ trách script (`src/batch_checks.py`, `script_note.md`, sửa `lo3, lo4`)
  - `P4` — Nguyễn Sơn Tùng (`202603053`): Phụ trách hướng dẫn (`audit_plan.md`, `diagnosis.json`, sửa `lo5`, tổng hợp slide)

---

## Bảng tổng hợp 6 batch

| Batch | Chẩn đoán ban đầu | Phép sửa giữ lại | Kết quả sau sửa (`batch_report_sau_sua.json`) | Kết quả QC (`seed = "N009"`, 60 box) | Quyết định | Nguyên nhân gốc |
| --- | --- | --- | --- | --- | --- | --- |
| `lo1` | **`L-XY`** (`gain = 1,496` ở `(-0,4; +0,4 m)`) | Chỉnh dịch ngang + tinh chỉnh `dz` & lọc box ma (`lo1_fixed.json`) | **`L-NONE`** (`e2 Car 35%→10%`, `e6 9%→0%`) | 8 box (`1/8` E2 chinh, `12,5%`, `0` nang) | **Release** | `model` |
| `lo2` | **`L-NONE`** | Lọc box ma & tinh chỉnh `dz` (`lo2_fixed.json`) | **`L-NONE`** (`Car in43 51%→65%`, `e2 11%→4%`) | 11 box (`1/11` E2 chinh, `9,1%`, `0` nang) | **Release** | — |
| `lo3` | **`L-YAW`** (`Cyclist` 70% ngược song song 8 m) | Lật `180°` (`dyaw = 3,1416`) trên `Cyclist` + lọc box ma (`lo3_fixed.json`) | **`L-NONE`** (`ngược hướng 70%→0%`, `e2 Cyc 39%→4%`) | 11 box (`1/11` E2 nang, `9,1%`, `0` chinh) | **Release** | `model` |
| `lo4` | **`L-SIZE`** (`Car` thu nhỏ ~`0,85×`, `0%` Bảng 4.3) | Phóng chuẩn `Car` (`l×1,10, w×1,21, h×1,14`) + lọc box ma (`lo4_fixed.json`) | **`L-NONE`** (`Car 4,00×1,85×1,48`, `e3 35,6%→4%`) | 11 box (`1/11` E2 nang, `9,1%`, `0` chinh) | **Release** | `model` |
| `lo5` | **`L-NONE`** | Lọc box ma điểm thấp + chỉnh tay (`lo5_fixed.json`) | **`L-NONE`** (`Car in43 69%→77%`, `e2 29%→10%`) | 9 box (`2/9` E2, `22,2%`) | **Release** | — |
| `lo6` | **`L-Z`** (toàn lô bay cao `+0,52..+0,55 m`) | Hạ chuẩn độ cao `dz ≈ -0,52 m` + lọc box ma (`lo6_fixed.json`) | **`L-NONE`** (`Car dz +0,52→+0,21 m`, `Cyc +0,05 m`) | 10 box (`1` E2 nang + `1` E3 chinh, `20,0%`) | **Release** | `cảm biến` |

---

## Dẫn chứng trong thư mục bài nộp

- Kế hoạch & ngân sách: [audit_plan.md](../../ket-qua/audit_plan.md) · [audit_log.csv](../../ket-qua/audit_log.csv) (`32/40` lượt soi, còn dư 8 lượt)
- Mốc đối chiếu T1: [prelabel_report.md](../../ket-qua/prelabel_report.md)
- Script đo cả lô & ghi chú: [src/batch_checks.py](../../src/batch_checks.py) · [batch_report.json](../../ket-qua/batch_report.json) · [flags.csv](../../ket-qua/flags.csv) · [script_note.md](../../ket-qua/script_note.md)
- Sửa lô & báo cáo sau sửa: [fix_log.csv](../../ket-qua/fix_log.csv) · [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) · `ket-qua/lo1_fixed.json` … `lo6_fixed.json`
- Báo cáo lỗi model & phiếu lỗi: [model_defect_report.md](../../ket-qua/model_defect_report.md) · [TK-1.md](../../ket-qua/tickets/TK-1.md) · [TK-2.md](../../ket-qua/tickets/TK-2.md) · [TK-3.md](../../ket-qua/tickets/TK-3.md)
- QC, Quyết định & Slide: [qc.csv](../../ket-qua/qc.csv) · [decision.md](../../ket-qua/decision.md) · [diagnosis.json](../../ket-qua/diagnosis.json) · [present.pdf](../../ket-qua/present.pdf)

---

## Kết luận sau phản biện và điều nhóm bỏ sót

- **Giữ nguyên quyết định `Release` cho cả 6 lô:** Sau sửa, tổng cờ box giảm từ `516` xuống `67` (`-87%`), `batch_report_sau_sua.json` sạch cờ `6/6` lô, và QC độc lập 60 box (`seed = "N009"`) không có lô nào lặp lỗi chính vượt ngưỡng `30%` (`9,1%–22,2%`).
- **Điều nhóm bỏ sót:**
  1. Ở bước đầu chạy starter `batch_rule_base`, nhóm từng bị nhiễu bởi 3 cảnh báo nhầm `L-Z` (`lo1, lo3, lo4`) do chưa trừ mặt đất thực địa `ctx.ground_z(box)`.
  2. Khi kiểm tra `L-XY`, nếu chỉ dùng độ lệch tâm `points_in` thì bị thiên lệch bởi mặt gần LiDAR trên `Car`; nhóm phải chuyển sang quét độ tăng điểm 2D `alignment_gain` mới tách sạch `lo1` (`gain = 1,496`).
  3. Nhóm chưa kiểm các vật thể ngoài bán kính `50 m` và các class mẫu rất nhỏ (`Bus`, `Truck` có `n <= 5`).
