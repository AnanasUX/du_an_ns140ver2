"""
NS-140Ver2 (TPA3156) DSP Control App
Kết nối trực tiếp mạch loa qua USB HID (giao thức MVSILICON V2.39.3),
chuyển preset 1-click, chỉnh thông số trực tiếp và lưu vào Flash.
"""

import configparser
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional

import dsp_protocol as dp

BASE_DIR = Path(__file__).resolve().parent
CONFIGS_DIR = BASE_DIR / "configs"

PRESET_LABELS: Dict[str, str] = {
    "tba07.12_pioneer_bo_master.ini": "★ Master: B&O + Center Pioneer + Treble 3.3µF",
    "tba07.12_punchy_bass.ini": "Bass Căng – Đánh Chắc (Đa dụng)",
    "tba07.12_deep_bass_edm.ini": "EDM / Remix – Bass Sâu & Sáng",
    "tba07.12_bolero_sweet_vocal.ini": "Bolero / Acoustic – Giọng Hát Ngọt",
    "tba07.12_chill_night_flat.ini": "Nghe Nhỏ Ban Đêm – Tự Nhiên",
    "tba07.12.ini": "Gốc Thực Tế Mạch (tba07.12)",
    "MS140v2_dynamic_eq.ini": "Gốc NS-140Ver2 (Dynamic EQ)",
}


def db_to_raw(db: float) -> int:
    return int(round(db * 256.0))


def raw_to_db(raw: int) -> float:
    return round(raw / 256.0, 2)


class NS140App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("NS-140Ver2 (TPA3156) — Điều Chỉnh DSP Trực Tiếp")
        self.geometry("920x720")
        self.minsize(840, 650)

        self.client = dp.MVSiliconHidClient()
        self.devices: List[dp.HidDeviceInfo] = []
        self.current_cp: Optional[configparser.ConfigParser] = None
        self.current_ini_path: Optional[Path] = None

        self._build_ui()
        self.refresh_devices()
        self.load_default_preset()

    def _build_ui(self) -> None:
        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")

        # --- Top: USB Connection Frame ---
        conn_frame = ttk.LabelFrame(self, text="1. Kết nối USB với mạch loa (Nature Sounds)", padding=10)
        conn_frame.pack(fill="x", padx=12, pady=(10, 6))

        self.device_var = tk.StringVar()
        self.device_combo = ttk.Combobox(
            conn_frame, textvariable=self.device_var, state="readonly", width=52
        )
        self.device_combo.pack(side="left", padx=(0, 8), fill="x", expand=True)

        ttk.Button(conn_frame, text="Quét USB", command=self.refresh_devices).pack(
            side="left", padx=4
        )
        self.btn_connect = ttk.Button(
            conn_frame, text="Kết nối", command=self.toggle_connect
        )
        self.btn_connect.pack(side="left", padx=4)

        self.status_lbl = ttk.Label(
            conn_frame, text="● Chưa kết nối (Chế độ chỉnh INI)", foreground="#b91c1c"
        )
        self.status_lbl.pack(side="left", padx=(10, 0))

        # --- Middle: Two Columns (Presets Left, Live Sliders Right) ---
        mid_pane = ttk.PanedWindow(self, orient="horizontal")
        mid_pane.pack(fill="both", expand=True, padx=12, pady=6)

        # Left: Presets
        preset_frame = ttk.LabelFrame(mid_pane, text="2. Chọn nhanh cấu hình (.ini)", padding=10)
        mid_pane.add(preset_frame, weight=1)

        self.preset_listbox = tk.Listbox(
            preset_frame, height=12, activestyle="dotbox", font=("Segoe UI", 9)
        )
        self.preset_listbox.pack(fill="both", expand=True)
        self.preset_listbox.bind("<<ListboxSelect>>", self.on_preset_select)

        self.preset_files: List[Path] = []
        self._populate_presets()

        btn_preset_row = ttk.Frame(preset_frame)
        btn_preset_row.pack(fill="x", pady=(8, 0))
        ttk.Button(
            btn_preset_row, text="Áp dụng Preset xuống loa", command=self.apply_current_to_board
        ).pack(fill="x", pady=2)
        ttk.Button(
            btn_preset_row, text="Mở file .ini khác...", command=self.open_custom_ini
        ).pack(fill="x", pady=2)

        # Right: Live Sliders
        tune_frame = ttk.LabelFrame(
            mid_pane, text="3. Tinh chỉnh thông số trực tiếp (Giữ nguyên chiết áp mạch)", padding=10
        )
        mid_pane.add(tune_frame, weight=2)

        self._build_sliders(tune_frame)

        # --- Bottom: Action Buttons & Log ---
        act_frame = ttk.Frame(self, padding=(12, 4))
        act_frame.pack(fill="x")

        ttk.Button(
            act_frame,
            text="▶ Gửi thay đổi xuống loa (Nghe thử ngay)",
            command=self.apply_current_to_board,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            act_frame,
            text="💾 Lưu vĩnh viễn vào Flash (3 lần)",
            command=self.save_flash,
        ).pack(side="left", padx=4)

        ttk.Button(
            act_frame,
            text="📄 Lưu thành file .ini mới...",
            command=self.export_ini,
        ).pack(side="right")

        log_frame = ttk.LabelFrame(self, text="Nhật ký hoạt động", padding=6)
        log_frame.pack(fill="both", expand=False, padx=12, pady=(4, 10))
        self.log_text = tk.Text(log_frame, height=6, state="disabled", font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True)

    def _build_sliders(self, parent: ttk.Frame) -> None:
        self.vars: Dict[str, tk.Variable] = {}

        def add_slider(
            row: int,
            key: str,
            label: str,
            from_: float,
            to_: float,
            res: float = 0.5,
            unit: str = "dB",
        ) -> None:
            ttk.Label(parent, text=label, width=28).grid(row=row, column=0, sticky="w", pady=3)
            var = tk.DoubleVar(value=0.0)
            self.vars[key] = var
            val_lbl = ttk.Label(parent, text=f"0 {unit}", width=9, anchor="e")
            val_lbl.grid(row=row, column=2, sticky="e", padx=(6, 0))

            def _on_move(_v: str, k=key, lbl=val_lbl, u=unit, r=res) -> None:
                v = var.get()
                if r >= 1:
                    lbl.config(text=f"{int(round(v))} {u}")
                else:
                    lbl.config(text=f"{v:+.1f} {u}")

            scale = tk.Scale(
                parent,
                variable=var,
                from_=from_,
                to=to_,
                resolution=res,
                orient="horizontal",
                showvalue=False,
                command=_on_move,
            )
            scale.grid(row=row, column=1, sticky="ew", padx=6)
            self.vars[f"{key}_lbl"] = val_lbl  # type: ignore[assignment]

        parent.columnconfigure(1, weight=1)

        add_slider(0, "out_gain", "Âm lượng tổng (Out Gain)", 1000, 4096, 32, "")
        add_slider(1, "bt_gain", "Bluetooth In Gain", 1000, 4096, 32, "")
        add_slider(2, "sub_58", "Lực Sub Bass (58–62 Hz)", -6.0, 8.0, 0.5, "dB")
        add_slider(3, "kick_88", "Độ căng trống Kick (85–88 Hz)", -6.0, 8.0, 0.5, "dB")
        add_slider(4, "mud_170", "Giảm ù thùng 5L (165–170 Hz)", -6.0, 4.0, 0.5, "dB")
        add_slider(5, "mid_1250", "Độ ngọt Mid / Vocal (1250 Hz)", -4.0, 6.0, 0.5, "dB")
        add_slider(6, "treb_10k", "Độ sáng Treble (10.5 kHz)", -4.0, 6.0, 0.5, "dB")
        add_slider(7, "treb_14k", "Tí tách Siêu cao (14.5 kHz)", -4.0, 6.0, 0.5, "dB")
        add_slider(8, "hpf_freq", "Cắt siêu trầm HPF (ButterWorth)", 20, 80, 2, "Hz")
        add_slider(9, "vbc_int", "Virtual Bass Classic (Độ dày)", 0, 30, 1, "")
        add_slider(10, "exc_wet", "Harmonic Exciter (Độ mượt)", 0, 80, 2, "%")

        # Toggles row
        tog_frame = ttk.Frame(parent)
        tog_frame.grid(row=11, column=0, columnspan=3, sticky="w", pady=(8, 2))
        for key, text in [
            ("en_hpf", "Bật HPF Subsonic"),
            ("en_vbc", "Bật VB Classic"),
            ("en_exc", "Bật Exciter"),
            ("en_deq", "Bật Dynamic EQ"),
            ("en_drc", "Bật DRC Bảo vệ loa"),
        ]:
            bvar = tk.BooleanVar(value=True)
            self.vars[key] = bvar
            ttk.Checkbutton(tog_frame, text=text, variable=bvar).pack(side="left", padx=(0, 10))

    def _populate_presets(self) -> None:
        self.preset_listbox.delete(0, "end")
        self.preset_files.clear()
        if not CONFIGS_DIR.exists():
            return
        all_inis = sorted(CONFIGS_DIR.glob("*.ini"))
        # Order known presets first
        ordered: List[Path] = []
        for name in PRESET_LABELS:
            p = CONFIGS_DIR / name
            if p.exists():
                ordered.append(p)
        for p in all_inis:
            if p not in ordered:
                ordered.append(p)

        for p in ordered:
            self.preset_files.append(p)
            label = PRESET_LABELS.get(p.name, p.name)
            self.preset_listbox.insert("end", label)

    def log(self, msg: str) -> None:
        self.log_text.configure(state="normal")
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def refresh_devices(self) -> None:
        self.devices = dp.enumerate_hid_devices()
        labels = [d.label for d in self.devices]
        self.device_combo["values"] = labels
        if labels:
            self.device_combo.current(0)
            self.log(f"Tìm thấy {len(labels)} thiết bị USB HID. Ưu tiên: {labels[0]}")
        else:
            self.device_var.set("")
            self.log("Không tìm thấy thiết bị USB HID nào.")

    def toggle_connect(self) -> None:
        if self.client.is_connected:
            self.client.disconnect()
            self.btn_connect.config(text="Kết nối")
            self.status_lbl.config(text="● Đã ngắt kết nối", foreground="#b91c1c")
            self.log("Đã ngắt kết nối USB.")
            return

        idx = self.device_combo.current()
        if idx < 0 or idx >= len(self.devices):
            messagebox.showwarning("Chưa có thiết bị", "Hãy cắm cáp USB/DSP vào mạch loa và bấm 'Quét USB'.")
            return
        dev = self.devices[idx]
        try:
            self.client.connect(dev)
            self.btn_connect.config(text="Ngắt kết nối")
            self.status_lbl.config(text=f"● Đã kết nối: {dev.product or 'USB HID'}", foreground="#15803d")
            self.log(f"Kết nối thành công tới {dev.label}")
        except Exception as e:
            messagebox.showerror("Lỗi kết nối", str(e))
            self.log(f"Lỗi kết nối: {e}")

    def load_default_preset(self) -> None:
        if self.preset_files:
            self.preset_listbox.selection_set(0)
            self.load_preset_file(self.preset_files[0])

    def on_preset_select(self, _evt: object) -> None:
        sel = self.preset_listbox.curselection()
        if sel:
            self.load_preset_file(self.preset_files[sel[0]])

    def open_custom_ini(self) -> None:
        f = filedialog.askopenfilename(
            initialdir=str(CONFIGS_DIR),
            filetypes=[("INI files", "*.ini"), ("All files", "*.*")],
        )
        if f:
            self.load_preset_file(Path(f))

    def load_preset_file(self, path: Path) -> None:
        try:
            cp = dp.load_ini(path)
        except Exception as e:
            messagebox.showerror("Lỗi đọc file INI", str(e))
            return
        self.current_cp = cp
        self.current_ini_path = path
        self._sync_ui_from_cp(cp)
        self.log(f"Đã nạp cấu hình từ: {path.name}")

    def _sync_ui_from_cp(self, cp: configparser.ConfigParser) -> None:
        def get_int(sec: str, key: str, default: int = 0) -> int:
            try:
                return int(cp[sec][key])
            except Exception:
                return default

        self.vars["out_gain"].set(get_int("0x9b-Gain_Control", "gain", 4049))
        self.vars["bt_gain"].set(get_int("0x9d-Gain_Control", "gain", 4049))
        self.vars["sub_58"].set(raw_to_db(get_int("0x95-EQ", "filter1_gain", 0)))
        self.vars["kick_88"].set(raw_to_db(get_int("0x95-EQ", "filter2_gain", 0)))
        self.vars["mud_170"].set(raw_to_db(get_int("0x95-EQ", "filter3_gain", 0)))
        self.vars["mid_1250"].set(raw_to_db(get_int("0x95-EQ", "filter5_gain", 0)))
        self.vars["treb_10k"].set(raw_to_db(get_int("0x95-EQ", "filter8_gain", 0)))
        self.vars["treb_14k"].set(raw_to_db(get_int("0x95-EQ", "filter9_gain", 0)))
        self.vars["hpf_freq"].set(get_int("0x8f-User-defined_Effect", "Cut Freq", 40))
        self.vars["vbc_int"].set(get_int("0x8a-MVBass_Classic", "intensity", 14))
        self.vars["exc_wet"].set(get_int("0x8d-Harmonic_Exciter", "wet", 32))

        self.vars["en_hpf"].set(get_int("0x8f-User-defined_Effect", "enable", 0) == 1)
        self.vars["en_vbc"].set(get_int("0x8a-MVBass_Classic", "enable", 0) == 1)
        self.vars["en_exc"].set(get_int("0x8d-Harmonic_Exciter", "enable", 0) == 1)
        self.vars["en_deq"].set(get_int("0x90-User-defined_Effect", "enable", 0) == 1)
        self.vars["en_drc"].set(get_int("0x93-DRC", "enable", 0) == 1)

        # Trigger label refresh
        for key, unit, is_int in [
            ("out_gain", "", True),
            ("bt_gain", "", True),
            ("sub_58", "dB", False),
            ("kick_88", "dB", False),
            ("mud_170", "dB", False),
            ("mid_1250", "dB", False),
            ("treb_10k", "dB", False),
            ("treb_14k", "dB", False),
            ("hpf_freq", "Hz", True),
            ("vbc_int", "", True),
            ("exc_wet", "%", True),
        ]:
            val = float(self.vars[key].get())
            lbl: ttk.Label = self.vars[f"{key}_lbl"]  # type: ignore[assignment]
            lbl.config(text=f"{int(round(val))} {unit}" if is_int else f"{val:+.1f} {unit}")

    def _sync_cp_from_ui(self) -> configparser.ConfigParser:
        if self.current_cp is None:
            raise RuntimeError("Chưa có cấu hình INI nào được nạp.")
        cp = self.current_cp

        def set_val(sec: str, key: str, val: int) -> None:
            if sec in cp and key in cp[sec]:
                cp[sec][key] = str(val)

        set_val("0x9b-Gain_Control", "gain", int(round(float(self.vars["out_gain"].get()))))
        set_val("0x9d-Gain_Control", "gain", int(round(float(self.vars["bt_gain"].get()))))
        set_val("0x95-EQ", "filter1_gain", db_to_raw(float(self.vars["sub_58"].get())))
        set_val("0x95-EQ", "filter2_gain", db_to_raw(float(self.vars["kick_88"].get())))
        set_val("0x95-EQ", "filter3_gain", db_to_raw(float(self.vars["mud_170"].get())))
        set_val("0x95-EQ", "filter5_gain", db_to_raw(float(self.vars["mid_1250"].get())))
        set_val("0x95-EQ", "filter8_gain", db_to_raw(float(self.vars["treb_10k"].get())))
        set_val("0x95-EQ", "filter9_gain", db_to_raw(float(self.vars["treb_14k"].get())))

        set_val("0x8f-User-defined_Effect", "enable", 1 if self.vars["en_hpf"].get() else 0)
        set_val("0x8f-User-defined_Effect", "Cut Freq", int(round(float(self.vars["hpf_freq"].get()))))
        set_val("0x8a-MVBass_Classic", "enable", 1 if self.vars["en_vbc"].get() else 0)
        set_val("0x8a-MVBass_Classic", "intensity", int(round(float(self.vars["vbc_int"].get()))))
        set_val("0x8d-Harmonic_Exciter", "enable", 1 if self.vars["en_exc"].get() else 0)
        set_val("0x8d-Harmonic_Exciter", "wet", int(round(float(self.vars["exc_wet"].get()))))
        set_val("0x90-User-defined_Effect", "enable", 1 if self.vars["en_deq"].get() else 0)
        set_val("0x93-DRC", "enable", 1 if self.vars["en_drc"].get() else 0)
        return cp

    def apply_current_to_board(self) -> None:
        cp = self._sync_cp_from_ui()
        if not self.client.is_connected:
            messagebox.showinfo(
                "Chưa kết nối USB",
                "Bạn chưa kết nối USB với mạch loa.\n\n"
                "Hãy cắm cáp USB/DSP → bấm 'Quét USB' → 'Kết nối', hoặc bấm 'Lưu thành file .ini mới...' để nạp qua ACPWorkbench.exe.",
            )
            return

        def _worker() -> None:
            try:
                count = self.client.apply_ini(cp, log_cb=lambda m: self.after(0, self.log, m))
                self.after(0, self.log, f"✔ Đã áp dụng xong {count} khối DSP xuống RAM mạch loa!")
            except Exception as e:
                self.after(0, messagebox.showerror, "Lỗi gửi dữ liệu", str(e))
                self.after(0, self.log, f"✘ Lỗi: {e}")

        threading.Thread(target=_worker, daemon=True).start()

    def save_flash(self) -> None:
        if not self.client.is_connected:
            messagebox.showwarning("Chưa kết nối", "Hãy kết nối USB với mạch loa trước khi lưu Flash.")
            return

        def _worker() -> None:
            try:
                self.client.save_to_flash(repeats=3)
                self.after(0, self.log, "✔ Đã lưu cấu hình vĩnh viễn vào Flash (3 lần)!")
                self.after(0, messagebox.showinfo, "Thành công", "Đã lưu cấu hình vĩnh viễn vào Flash của mạch!")
            except Exception as e:
                self.after(0, messagebox.showerror, "Lỗi lưu Flash", str(e))
                self.after(0, self.log, f"✘ Lỗi lưu Flash: {e}")

        threading.Thread(target=_worker, daemon=True).start()

    def export_ini(self) -> None:
        cp = self._sync_cp_from_ui()
        out = filedialog.asksaveasfilename(
            initialdir=str(CONFIGS_DIR),
            defaultextension=".ini",
            initialfile="custom_ns140v2.ini",
            filetypes=[("INI files", "*.ini")],
        )
        if out:
            dp.save_ini(cp, Path(out))
            self.log(f"✔ Đã xuất file cấu hình mới: {out}")
            self._populate_presets()


if __name__ == "__main__":
    app = NS140App()
    app.mainloop()
