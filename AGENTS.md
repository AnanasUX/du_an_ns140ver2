# AGENTS.md — Ngữ cảnh dự án NS-140Ver2 (TPA3156)

Khi người dùng mở repository này trong **Antigravity** và hỏi về mạch, đấu nối loa, cấu hình DSP hoặc phần mềm, hãy đọc kỹ các thông tin cốt lõi dưới đây trước khi trả lời:

## 1. Phần cứng đang sử dụng
- **Mạch khuếch đại:** NS-140Ver2 (mã SP `KST-4897`, chip DSP/Bluetooth **MVSILICON** giao tiếp USB tên `Nature Sounds`, firmware `0.3.2`, effect `3.3.2`) + chip công suất **TPA3156** (`Stereo 2x70W`, `Mono 140W`).
- **Thùng loa (Box):** Thể tích tổng **5 lít**, sử dụng ống thông hơi dải `3–6 lít` (thể tích rỗng thực tế sau khi trừ linh kiện khoảng `3.8–4.2 lít`).
- **Hệ thống loa chế độ `1.1` (`J1–J4` mặt sau không hàn):**
  - **Kênh Trái (Sub):** 1 củ **B&O 2 coil (DVC)**. Khuyên đấu về `4 Ω` (coil `2+2 Ω` nối tiếp) hoặc `8 Ω` (coil `4+4 Ω` nối tiếp — ưu tiên hơn `2 Ω` vì TPA3156 ít bị bóp dòng, bass căng gọn hơn).
  - **Kênh Phải (Mid/Treble):** 1 loa **Center Pioneer (`6 Ω, 60W`)** *(nâng cấp từ Mid AIRS 2.75" 4Ω 15W)* đặt trong **khoang kín riêng** + 1 **Treble ô tô (`4 Ω, 15W–20W`)** đấu song song qua **tụ phân tần `3.3 µF`** (~12.1 kHz).
- **Preset khuyến nghị nhất:** [`configs/tba07.12_pioneer_bo_master.ini`](configs/tba07.12_pioneer_bo_master.ini) (xây dựng từ file thực tế [`configs/tba07.12.ini`](configs/tba07.12.ini), giữ nguyên 100% phần cứng/chiết áp mạch).
- **Nguồn cấp:** `19V–24V DC`, dòng `5A–8A`.

## 2. Quy tắc DSP & Phần mềm (quan trọng)
- Luôn dùng [`configs/MS140v2_dynamic_eq.ini`](configs/MS140v2_dynamic_eq.ini) (preset gốc) hoặc [`configs/MS140v2_punchy_bass_sweet_vocal.ini`](configs/MS140v2_punchy_bass_sweet_vocal.ini) (preset tùy biến Punchy Bass – Sweet Vocal, `effect_version = 3.3.2`) để import vào `ACPWorkbench.exe` (`V2.39.9`). **Không** dùng file `ACPWorkbench.ini` đi kèm trong bộ cài (`effect_version = 2.42.0`).
- **Tuyệt đối không** sửa các phần phần cứng/chiết áp/cổng (`0x00–0x0d`, `0x80`, `0x9b–0x9f`, `0xfc`) khi chuyển preset từ mạch khác sang.
- **Không chỉnh biểu đồ `MUSIC EQ OUT`** (`0x96`) vì mạch không có nút `EQ` phần cứng.
- Với cấu hình `1.1` (Sub B&O + Mid `15W`), cần hướng dẫn người dùng:
  1. Đặt **LPF Sub ~ `90–120 Hz`** (kênh Trái) và **HPF Mid/Treble ~ `130–160 Hz`** (kênh Phải).
  2. Hạ **Gain kênh Phải** và bật **`Music DRC` (`0x93`)** để bảo vệ loa Mid `15W`.
  3. Giảm hoặc tắt **`Music VB Classic` (`0x8a`)** nếu tiếng Sub trong box 5L bị ù.
  4. Luôn thực hiện **`Downloader -> Save Configuration to Flash ...` (lưu đủ 3 lần)** để lưu vĩnh viễn vào chip, tránh chỉ chạy tạm trên RAM.
- Đổi tên Bluetooth bằng `MV_AP82xx_BP10xx_PC_Tools_V2.2.11.exe` theo hướng dẫn ở [`docs/images/Screenshot_7.png`](docs/images/Screenshot_7.png). Nếu dùng TWS, 2 mạch phải đặt cùng tên Bluetooth.

## 3. Tài liệu đầy đủ
Xem chi tiết toàn bộ thông số, bảng phân tích file và link tải phần mềm gốc tại [`README.md`](README.md).
