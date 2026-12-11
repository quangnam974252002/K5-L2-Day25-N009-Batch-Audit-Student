# Báo cáo cá nhân · Nguyễn Sơn Tùng

- **MSSV:** `2A202603053`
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
- Sau sửa, `batch_report_sau_sua.json` không còn cảnh báo ở `lo1`, `lo2`, `lo3`, `lo4`, `lo5`; `lo6` vẫn giữ cảnh báo `L-Z`.

## Exit ticket

1. Lỗi cả lô khác lỗi một box thể hiện qua `lo4/L-SIZE`: 135/135 box `Car` bị thu nhỏ, kích thước trung vị `3.54 × 1.49 × 1.27 m`, 0% trong Bảng 4.3 và E3 = 35.6%. Đây là lỗi lặp cả class nên có bằng chứng cả lô.

2. Khi sửa `lo4`, kích thước trung vị `Car` tăng từ `3.54 × 1.49 × 1.27 m` lên `4.00 × 1.85 × 1.48 m`; E3 giảm từ 35.6% xuống 4.0%. Bằng chứng xác minh là mở lại ít nhất hai box khác nhau sau sửa và đối chiếu script sau sửa cùng box trên CVAT.

3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, theo luật chọn **Hold**, ghi `qc_shortfall` trong `ket-qua/diagnosis.json` cùng với bằng chứng số box thực tế.
