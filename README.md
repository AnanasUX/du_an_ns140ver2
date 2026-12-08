# Dự án Loa DIY – Mạch NS-140Ver2 (TPA3156) & Cấu hình Box 5 Lít B&O 2 Coil

Tài liệu kỹ thuật đầy đủ cho mạch khuếch đại DSP Bluetooth **NS-140Ver2 (bản chip TPA3156)** và cấu hình thùng loa **Box 5 lít + Sub B&O 2 coil + Mid 2.75" + Treble ô tô**.

> [!TIP]
> Nếu bạn clone repository này về và mở bằng **Antigravity**, hãy để AI đọc file [`AGENTS.md`](./AGENTS.md) và [`README.md`](./README.md) này — toàn bộ thông số phần cứng, sơ đồ đấu nối, cấu hình DSP `.ini` và hướng dẫn phần mềm đều đã được tổng hợp sẵn tại đây.

---

## 1. Thông tin sản phẩm & Phần cứng mạch NS-140Ver2

* **Nguồn tham khảo sản phẩm:** [diyspeaker.vn – NS-140Ver2 Âm Thanh Thế Hệ Mới (Mã SP: KST-4897)](https://diyspeaker.vn/ns-140ver2-am-thanh-the-he-moi-%E2%80%93-doc-quyen-dang-cap.p4897.html)
* **Phiên bản sử dụng trong dự án:** **Chip TPA3156** (`Stereo 2x70W` / `Mono 140W` – giá tham khảo ~350K).
  * *Các phiên bản khác cùng dòng:* `TPA3118` (`2x30W` / `60W`), `TPA3116` (`2x50W` / `100W`).
* **Chip xử lý DSP & Bluetooth:** **MVSILICON** (giao tiếp USB trên PC hiển thị `Nature Sounds`, `firmware_type = 48`, `firmware_version = 0.3.2`, `effect_version = 3.3.2`).

### Nâng cấp của Ver2 so với Ver1
* **Đổi tên Bluetooth miễn phí** (Ver1 cố định tên `"Blue"`).
* **Đặt Pass DSP** (hỗ trợ thợ mua sỉ).
* **Chống bụp 100%** khi bật/tắt nguồn.
* **Hỗ trợ TWS (True Wireless Stereo):** kết nối không dây 2 mạch.
* **Dynamic EQ & DRC:** tự động cân bằng dải âm theo mức âm lượng và giới hạn quá tải.
* **Đa chế độ phát nhạc:** `2.0` (Stereo), `1.0` (Mono công suất lớn PBTL), `1.1` (1 kênh Sub + 1 kênh Toàn dải/Mid-Treble).

---

## 2. Cấu hình thùng loa (Box 5 Lít) trong dự án

| Thành phần | Thông số | Ghi chú kỹ thuật |
| :--- | :--- | :--- |
| **Thùng loa (Box)** | Thể tích tổng **5 lít**, ống thông hơi `3–6 lít` | Sau khi trừ linh kiện còn `~3.8–4.2 lít` (vừa chuẩn dải `3–6 lít` của ống thông hơi). |
| **Loa Sub / Bass** | **Củ B&O 2 coil (DVC)** | Đấu vào **cổng Trái (Sub)** ở chế độ `1.1`. |
| **Loa Mid** | **AIRS 2.75 inch – `4 Ω`, `15W`** | Đấu vào **cổng Phải**; **bắt buộc làm khoang kín riêng** (không để chung buồng hơi với củ B&O). |
| **Loa Treble** | **Treble ô tô – `4 Ω`, `15W–20W`** | Đấu song song với Mid qua **tụ phân tần** nối tiếp vào cực `+` của treble. |
| **Nguồn cấp** | **`19V – 24V DC`**, dòng **`5A – 8A`** | Pin `5S–6S` hoặc Adapter `24V 5A+` để không bị sụt áp khi đánh bass. |

### Lưu ý phối hợp trở kháng cho củ B&O 2 coil (kênh Trái – chế độ `1.1`)
Chip **TPA3156** hoạt động ổn định và mát nhất ở tải **`4 Ω – 8 Ω`**:
* **Nếu coil `2 Ω + 2 Ω`:** Đấu **nối tiếp** thành **`4 Ω`** *(tối ưu nhất: đủ `70W`, mát chip)*.
* **Nếu coil `4 Ω + 4 Ω`:** Khuyên đấu **nối tiếp** thành **`8 Ω`** *(an toàn, mát mạch, cân đối với Mid `15W`)*.
* **Nếu giữ nguyên tải `2 Ω`:** Khi chạy áp cao (`21V–24V`) và mở lớn, chip TPA3156 sẽ nóng nhanh và có thể **ngắt bảo vệ quá dòng/quá nhiệt**. Nếu bắt buộc chạy `2 Ω`, cần **gắn thêm tản nhiệt lớn/quạt gió** và **bật DRC Limiter** trên DSP.

### Chọn tụ phân tần cho Treble `4 Ω` (kênh Phải)
Theo công thức lọc bậc 1 ($f_c = \frac{1}{2\pi R C}$ với $R = 4\ \Omega$):
* **Tụ `5.6 µF` ($f_c \approx 7.1\text{ kHz}$):** **Khuyên dùng nhất** — nối tiếp mượt với dải trên của Mid `2.75 inch`, tiếng treble sáng và đầy đặn.
* **Tụ `3.3 µF` ($f_c \approx 12.1\text{ kHz}$):** **Phương án dịu tiếng/an toàn hơn** — dùng nếu `5.6 µF` cho cảm giác hơi gắt hoặc treble quá lớn so với Mid.
* **Tụ `2.2 µF` ($f_c \approx 18.1\text{ kHz}$):** Không khuyên dùng — cắt quá cao, bị hụt dải `7–18 kHz`.
* *(Nên dùng tụ không phân cực MKP/audio điện áp `100V` trở lên).*

---

## 3. Hướng dẫn phần cứng mạch NS-140Ver2

### Các chế độ đấu loa (Jumper mặt trên + hàn `J1–J4` mặt sau)
* **Chế độ `1.1` (Dự án này đang dùng):**
  * Cắm jumper vị trí `1.1`; mặt sau các điểm **`J1, J2, J3, J4` KHÔNG hàn nối**.
  * **Cổng Trái:** Nối loa Sub (củ B&O 2 coil).
  * **Cổng Phải:** Nối loa Mid + Treble.
* **Chế độ `2.0` (Stereo `2x70W`):** Cắm jumper `2.0`, `J1–J4` **không hàn**, nối 2 loa vào cổng Trái & Phải.
* **Chế độ `1.0` (Mono `140W` PBTL):** Cắm jumper như `2.0`, mặt sau **hàn nối `J1, J2, J3, J4`**, nối 1 loa vào 2 cọc ngoài cùng **`BPTL+`** và **`BPTL-`**.

### Nút nhấn & Đèn báo
* Tất cả nút nhấn dùng **nút nhấn nhả** (reset/đề), **chung chân `GND`**.
* **Đèn LED:** Chân `LED` là chân mở rộng đưa đèn ra mặt control (dùng LED 3mm/5mm, chung `GND`, loại bỏ đèn trên mạch nếu câu rời).
  * Nháy **nhanh**: chế độ `AUX`.
  * Nháy **chậm**: chế độ `Bluetooth` (phải chuyển sang Bluetooth mới kết nối được).
* **Chức năng nút:**
  * `MODE`: Chuyển `AUX`/`Bluetooth`; nhấn giữ lâu → ngắt Bluetooth từ xa.
  * `NEXT`: Qua bài; nhấn giữ ~2s → bật/tắt `Bass Boost` *(cần bật tính năng này nếu muốn Bass Boost trong DSP có tác dụng)*; nhấn giữ lâu → tăng âm lượng.
  * `PLAY/PAUSE`: Phát/dừng; nhấn giữ ~3s → kích hoạt `TWS`.
  * `BACK`: Lùi bài; nhấn giữ lâu → giảm âm lượng.

### Ghép đôi không dây TWS (2 mạch)
* **Điều kiện:** 2 mạch có **cùng tên Bluetooth** và đều chưa kết nối với thiết bị nào.
* **Thực hiện:** Nhấn giữ nút `PLAY` của 1 mạch trong `3s` → nhấn giữ nút `PLAY` của mạch còn lại đến khi đèn mạch này tắt là thành công.

---

## 4. Phần mềm hỗ trợ & Cấu trúc các file

### Link tải bộ phần mềm gốc từ nhà bán hàng
* **Phần mềm DSP (`ACPWorkbench_V2.39.9-Diyspeaker.zip`):** [Google Drive](https://drive.google.com/file/d/1ClwN3dxhsVQnsea_sLWgzSsNpcQ7MUhS/view?usp=sharing)
* **Phần mềm đổi tên Bluetooth (`Rename.rar`):** [Google Drive](https://drive.google.com/file/d/1oOzHW4jRW6x5cp8CAd4H__FI84w938TI/view?usp=drive_link)
* **File `.ini` gốc (`MS140v2_dynamic_eq.ini`):** [Google Drive](https://drive.google.com/file/d/19pFz0D5cJx09nFn2mCHohDddVTpA3Cof/view?usp=sharing) *(đã lưu sẵn bản sao trong [`configs/MS140v2_dynamic_eq.ini`](./configs/MS140v2_dynamic_eq.ini))*

### Giải thích các file trong gói `ACPWorkbench_V2.39.9-Diyspeaker`
* `ACPWorkbench.exe`: Phần mềm chỉnh DSP qua cổng USB.
* `ACPWorkbench.ini`: File cấu hình mặc định/lưu tạm của phần mềm (`effect_version = 2.42.0`) — **KHÔNG dùng file này để nạp cho NS-140Ver2**. Phải import file [`configs/MS140v2_dynamic_eq.ini`](./configs/MS140v2_dynamic_eq.ini) (`effect_version = 3.3.2`).
* `ACPWorkbench-ENG.pdf` / `ACPWorkbench-CHS.pdf`: Tài liệu hướng dẫn sử dụng chi tiết.
* `eq_lists.xml`: Danh sách preset EQ mẫu.
* `ini_convert_tools.exe`: Công cụ chuyển đổi file `.ini` cũ sang mới.

### Giải thích cấu hình bên trong `MS140v2_dynamic_eq.ini`
* **Đang BẬT (`enable = 1`):**
  * `Music Noise Suppressor` (`0x81`, `threshold = -6500`) & `Mute Gate` (`0x9f`, `gain = 13`): chống sôi/nhiễu nền khi im lặng.
  * `Music VB` (`0x87`, `cutoff = 50`, `intensity = 6`) & `Music VB Classic` (`0x8a`, `cutoff = 50`, `intensity = 8`): tăng trầm ảo *(khi đánh với Sub B&O thùng 5L nên giảm hoặc tắt `VB Classic` nếu bị ù)*.
  * `Dynamic EQ` (`0x90`, `0x91`, `0x92`): tự cân bằng EQ theo âm lượng (`Low = -50`, `Normal = -40`, `High = -10`), nâng nhẹ `97 Hz` khi mở nhỏ.
  * `Music Pre Eq` (`0x95`): `pregain = -1434`, bật 6 filter tại `55 Hz`, `130 Hz`, `1168 Hz`, `2820 Hz`, `5792 Hz`, `10301 Hz`.
  * `Music Out Eq` (`0x96`): `enable = 1` nhưng cả 10 filter đều tắt (`0`). **Lưu ý: Không chỉnh biểu đồ `MUSIC EQ OUT`** vì mạch không có nút `EQ` phần cứng.
* **Đang TẮT (`enable = 0`):** `Music DRC` (`0x93`), `Music Eq Drc` (`0x99`), `3D`, `Delay`, `Exciter`, `Phase`, `ButterWorth EQ`, nhóm `Rec`.

### Quy trình nạp DSP & Lưu cứng vào Flash (Bắt buộc để chạy lâu dài)
1. Cắm cáp USB từ PC vào mạch, mở `ACPWorkbench.exe`.
2. Chọn **File → Import Audio Setting...** → chọn [`configs/MS140v2_dynamic_eq.ini`](./configs/MS140v2_dynamic_eq.ini) → **OK**.
3. Chỉnh thêm cho cấu hình **Box 5L + Sub B&O + Mid 15W**:
   * Đặt cắt tần chế độ `1.1`: **LPF Sub (Trái) ~ `90–120 Hz`**, **HPF Mid/Treble (Phải) ~ `130–160 Hz`**.
   * Hạ **Gain kênh Phải** cho cân bằng với Sub và **bật `Music DRC` (`0x93`)** làm Limiter bảo vệ Mid `15W`.
   * Giảm/tắt `Music VB Classic` nếu tiếng bass có đuôi/ù.
4. **Lưu vào Flash:** Chọn **Downloader → Save Configuration to Flash ...** → bấm **Next / OK**, thực hiện **lưu đủ 3 lần** cho các dòng để lưu vĩnh viễn vào mạch (nếu không lưu Flash, thông số chỉ chạy tạm trên RAM và sẽ mất khi tắt nguồn).

---

## 5. Hướng dẫn đổi tên Bluetooth (`Rename`)

Trong gói `Rename.rar` gồm `MV_AP82xx_BP10xx_PC_Tools_V2.2.11.exe`, `upgrade_flash.exe`, `Flashboot_UpDateFile.bt`, `ResetCLK.MVA`, [`configs/BT_InfoConfig.ini`](./configs/BT_InfoConfig.ini), [`configs/Template_BT_InfoConfig.ini`](./configs/Template_BT_InfoConfig.ini) và ảnh hướng dẫn [`docs/images/Screenshot_7.png`](./docs/images/Screenshot_7.png).

![Hướng dẫn đổi tên Bluetooth](./docs/images/Screenshot_7.png)

1. **Bước 1:** Kết nối mạch DSP với PC qua USB, mở `MV_AP82xx_BP10xx_PC_Tools_V2.2.11.exe`, chờ **đèn tròn góc trên bên trái chuyển màu xanh lá**.
2. **Bước 2:** Tích chọn ô vuông ở **góc dưới bên trái** (`设备信息更新--蓝牙信息|SN序列号|自定义数据`).
3. **Bước 3:** Ở khung bên phải, chọn tab **`B1X烧录蓝牙信息`**:
   * `BT 地址`: điền địa chỉ MAC Bluetooth (ví dụ `89-89-89-89-89-89`).
   * `BT 名称`: nhập tên Bluetooth mong muốn (bỏ tích `BT 名称自增` nếu muốn giữ nguyên tên).
   * Ấn **Enter** hoặc bấm nút xanh **`蓝牙信息【执行烧写】`** để ghi vào mạch.

---

## 6. App điều chỉnh DSP trực tiếp (`app.py` trên PC & `NS140Ver2_DSP.apk` trên Android)

* **Trên Windows (PC):** Nháy đúp `run_app.bat` hoặc chạy `python app.py` (không cần cài thư viện ngoài).
* **Trên Android (USB OTG):** Cài đặt trực tiếp file **[`NS140Ver2_DSP.apk`](./NS140Ver2_DSP.apk)** (Android 7.0+ trở lên), cắm dây `USB/DSP` từ loa qua đầu chuyển **USB OTG** vào điện thoại, bấm **Quét & Kết nối loa qua USB OTG**.
* **Tính năng chính:** Chọn nhanh 1-click các preset trong `configs/` (đã đóng gói sẵn bên trong APK), kéo thanh trượt chỉnh trực tiếp Sub/Kick/Mid/Treble/HPF/Exciter/Gain/DRC (giữ nguyên 100% chiết áp mạch), gửi xuống loa nghe thử ngay hoặc bấm **Lưu vĩnh viễn vào Flash (3 lần)**.

---

## Cấu trúc thư mục Repository

```text
.
├── app.py                                    # Ứng dụng GUI (Tkinter) chỉnh DSP & áp dụng preset trực tiếp qua USB
├── dsp_protocol.py                           # Driver USB HID & giao thức MVSILICON V2.39.3
├── AGENTS.md                                 # Hướng dẫn ngữ cảnh dành cho AI Agent (Antigravity)
├── README.md                          # Tài liệu tổng hợp đầy đủ của dự án
├── configs/
│   ├── MS140v2_dynamic_eq.ini                # File cấu hình DSP gốc (ACPWorkbench V2.39.9)
│   ├── MS140v2_punchy_bass_sweet_vocal.ini   # Preset tùy biến từ bản gốc (Punchy Bass & Sweet Vocal)
│   ├── tba07.12.ini                          # File dump thực tế từ mạch của bạn (07/12/2026)
│   ├── tba07.12_pioneer_bo_master.ini        # ★ Preset TỐT NHẤT cho B&O + Center Pioneer 6Ω 60W + Treble 10W 52mm (tụ 3.3µF)
│   ├── tba07.12_punchy_bass.ini              # Preset Bass căng, đánh chắc, gọn tiếng (giữ nguyên phần cứng tba07.12)
│   ├── tba07.12_deep_bass_edm.ini            # Preset Nhạc Sàn / EDM / Remix (Deep Bass & Treble sáng)
│   ├── tba07.12_bolero_sweet_vocal.ini       # Preset Bolero / Acoustic / Trữ tình (Giọng hát ngọt, êm)
│   ├── tba07.12_chill_night_flat.ini         # Preset Nghe nhỏ ban đêm / Cân bằng tự nhiên
│   ├── BT_InfoConfig.ini                     # File mẫu cấu hình MAC & Tên Bluetooth
│   └── Template_BT_InfoConfig.ini            # File template cấu hình Bluetooth
└── docs/
    └── images/
        └── Screenshot_7.png           # Ảnh hướng dẫn 3 bước đổi tên Bluetooth
```
