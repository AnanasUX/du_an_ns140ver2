"""
MVSILICON ACPWorkbench (V2.39.3) USB HID & INI Protocol Driver for NS-140Ver2.
Uses only Python standard library (ctypes + Win32 hid.dll/setupapi.dll).
"""

import configparser
import ctypes
import ctypes.wintypes as wt
import struct
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple


# --- Safe DSP sections to write (never touch 0x00-0x0d hardware/pots, 0x80, 0x96, 0xfc) ---
SAFE_DSP_SECTIONS = [
    ("0x81-Noise_Suppressor_Expander", 0x81),
    ("0x82-Low_Level_Compressor", 0x82),
    ("0x83-Compander", 0x83),
    ("0x84-Pitch_Shifter_Pro", 0x84),
    ("0x85-MV3D", 0x85),
    ("0x86-MV3D_Plus", 0x86),
    ("0x87-MVBass", 0x87),
    ("0x88-User-defined_Effect", 0x88),
    ("0x8a-MVBass_Classic", 0x8A),
    ("0x8b-Stereo_Widener", 0x8B),
    ("0x8c-PCM_Delay", 0x8C),
    ("0x8d-Harmonic_Exciter", 0x8D),
    ("0x8e-Phase_Control", 0x8E),
    ("0x8f-User-defined_Effect", 0x8F),
    ("0x90-User-defined_Effect", 0x90),
    ("0x91-EQ", 0x91),
    ("0x92-EQ", 0x92),
    ("0x93-DRC", 0x93),
    ("0x95-EQ", 0x95),
    ("0x99-EQ_DRC", 0x99),
    ("0x9b-Gain_Control", 0x9B),
    ("0x9d-Gain_Control", 0x9D),
    ("0x9f-Gain_Control", 0x9F),
]


@dataclass
class HidDeviceInfo:
    path: str
    vid: int
    pid: int
    product: str

    @property
    def label(self) -> str:
        name = self.product.strip() or "USB HID Device"
        return f"{name} (VID:{self.vid:04X} PID:{self.pid:04X})"


# --- Win32 HID Bindings (64-bit safe) ---
_setupapi = ctypes.windll.setupapi
_hid = ctypes.windll.hid
_kernel32 = ctypes.windll.kernel32

INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
DIGCF_PRESENT = 0x02
DIGCF_DEVICEINTERFACE = 0x10


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wt.DWORD),
        ("Data2", wt.WORD),
        ("Data3", wt.WORD),
        ("Data4", wt.BYTE * 8),
    ]


class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wt.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wt.DWORD),
        ("Reserved", ctypes.c_void_p),
    ]


class HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Size", wt.ULONG),
        ("VendorID", wt.USHORT),
        ("ProductID", wt.USHORT),
        ("VersionNumber", wt.USHORT),
    ]


class HIDP_CAPS(ctypes.Structure):
    _fields_ = [
        ("Usage", wt.USHORT),
        ("UsagePage", wt.USHORT),
        ("InputReportByteLength", wt.USHORT),
        ("OutputReportByteLength", wt.USHORT),
        ("FeatureReportByteLength", wt.USHORT),
        ("Reserved", wt.USHORT * 17),
        ("NumberLinkCollectionNodes", wt.USHORT),
        ("NumberInputButtonCaps", wt.USHORT),
        ("NumberInputValueCaps", wt.USHORT),
        ("NumberInputDataIndices", wt.USHORT),
        ("NumberOutputButtonCaps", wt.USHORT),
        ("NumberOutputValueCaps", wt.USHORT),
        ("NumberOutputDataIndices", wt.USHORT),
        ("NumberFeatureButtonCaps", wt.USHORT),
        ("NumberFeatureValueCaps", wt.USHORT),
        ("NumberFeatureDataIndices", wt.USHORT),
    ]


_setupapi.SetupDiGetClassDevsW.argtypes = [
    ctypes.POINTER(GUID), wt.LPCWSTR, wt.HWND, wt.DWORD
]
_setupapi.SetupDiGetClassDevsW.restype = ctypes.c_void_p

_setupapi.SetupDiEnumDeviceInterfaces.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(GUID),
    wt.DWORD, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)
]
_setupapi.SetupDiEnumDeviceInterfaces.restype = wt.BOOL

_setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [
    ctypes.c_void_p, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA),
    ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.c_void_p
]
_setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wt.BOOL

_setupapi.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]
_setupapi.SetupDiDestroyDeviceInfoList.restype = wt.BOOL

_kernel32.CreateFileW.argtypes = [
    wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p,
    wt.DWORD, wt.DWORD, ctypes.c_void_p
]
_kernel32.CreateFileW.restype = ctypes.c_void_p

_kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
_kernel32.CloseHandle.restype = wt.BOOL

_kernel32.WriteFile.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p, wt.DWORD,
    ctypes.POINTER(wt.DWORD), ctypes.c_void_p
]
_kernel32.WriteFile.restype = wt.BOOL

_kernel32.ReadFile.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p, wt.DWORD,
    ctypes.POINTER(wt.DWORD), ctypes.c_void_p
]
_kernel32.ReadFile.restype = wt.BOOL

_hid.HidD_GetHidGuid.argtypes = [ctypes.POINTER(GUID)]
_hid.HidD_GetAttributes.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDD_ATTRIBUTES)]
_hid.HidD_GetAttributes.restype = wt.BOOLEAN
_hid.HidD_GetProductString.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wt.ULONG]
_hid.HidD_GetProductString.restype = wt.BOOLEAN
_hid.HidD_GetPreparsedData.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
_hid.HidD_GetPreparsedData.restype = wt.BOOLEAN
_hid.HidD_FreePreparsedData.argtypes = [ctypes.c_void_p]
_hid.HidD_FreePreparsedData.restype = wt.BOOLEAN
_hid.HidP_GetCaps.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDP_CAPS)]
_hid.HidP_GetCaps.restype = wt.LONG


def enumerate_hid_devices() -> List[HidDeviceInfo]:
    """Enumerate connected USB HID devices, prioritizing MVSILICON / Nature Sounds."""
    devices: List[HidDeviceInfo] = []
    hid_guid = GUID()
    _hid.HidD_GetHidGuid(ctypes.byref(hid_guid))

    h_info = _setupapi.SetupDiGetClassDevsW(
        ctypes.byref(hid_guid), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE
    )
    if not h_info or h_info == INVALID_HANDLE_VALUE:
        return devices

    try:
        iface = SP_DEVICE_INTERFACE_DATA()
        iface.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
        idx = 0
        detail_cb_size = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6

        while _setupapi.SetupDiEnumDeviceInterfaces(
            h_info, None, ctypes.byref(hid_guid), idx, ctypes.byref(iface)
        ):
            idx += 1
            req_size = wt.DWORD(0)
            _setupapi.SetupDiGetDeviceInterfaceDetailW(
                h_info, ctypes.byref(iface), None, 0, ctypes.byref(req_size), None
            )
            if req_size.value == 0:
                continue

            buf = ctypes.create_string_buffer(req_size.value)
            ctypes.cast(buf, ctypes.POINTER(wt.DWORD))[0] = detail_cb_size
            if not _setupapi.SetupDiGetDeviceInterfaceDetailW(
                h_info, ctypes.byref(iface), buf, req_size.value, None, None
            ):
                continue

            path = ctypes.wstring_at(ctypes.addressof(buf) + 4)
            h = _kernel32.CreateFileW(
                path, 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None
            )
            if not h or h == INVALID_HANDLE_VALUE:
                continue

            try:
                attr = HIDD_ATTRIBUTES()
                attr.Size = ctypes.sizeof(HIDD_ATTRIBUTES)
                if _hid.HidD_GetAttributes(h, ctypes.byref(attr)):
                    pbuf = ctypes.create_unicode_buffer(128)
                    _hid.HidD_GetProductString(h, pbuf, 256)
                    devices.append(
                        HidDeviceInfo(
                            path=path,
                            vid=attr.VendorID,
                            pid=attr.ProductID,
                            product=pbuf.value,
                        )
                    )
            finally:
                _kernel32.CloseHandle(h)
    finally:
        _setupapi.SetupDiDestroyDeviceInfoList(h_info)

    # Sort Nature Sounds / MVSILICON / Audio devices first
    def _priority(d: HidDeviceInfo) -> Tuple[int, str]:
        p = d.product.lower()
        if "nature" in p or "mvsilicon" in p or "sound" in p:
            return (0, p)
        if "audio" in p or "dsp" in p:
            return (1, p)
        return (2, p)

    devices.sort(key=_priority)
    return devices


def build_frame(cmd: int, payload: bytes = b"") -> bytes:
    """Build MVSILICON V2.39.3 protocol frame: 0xA5 0x5A <CMD> <LEN> <PAYLOAD> 0x16."""
    if len(payload) > 255:
        raise ValueError(f"Payload too long ({len(payload)} > 255)")
    return bytes([0xA5, 0x5A, cmd & 0xFF, len(payload)]) + payload + b"\x16"


def build_effect_all_frame(cmd: int, values: List[int]) -> bytes:
    """Build command 0x81..0xFB frame setting all parameters (param_code = 0xFF)."""
    data = bytearray([0xFF])
    for v in values:
        clamped = max(-32768, min(32767, int(v)))
        data.extend(struct.pack("<h", clamped))
    return build_frame(cmd, bytes(data))


def build_effect_param_frame(cmd: int, param_idx: int, value: int) -> bytes:
    """Build command 0x81..0xFB frame setting a single 2-byte parameter."""
    clamped = max(-32768, min(32767, int(value)))
    payload = bytes([param_idx & 0xFF]) + struct.pack("<h", clamped)
    return build_frame(cmd, payload)


def build_save_flash_frame() -> bytes:
    """Build command 0xFD (Save Configuration to Flash)."""
    return build_frame(0xFD, b"")


def load_ini(path: Path) -> configparser.ConfigParser:
    cp = configparser.ConfigParser(strict=False)
    cp.optionxform = str
    cp.read(path, encoding="utf-8")
    return cp


def save_ini(cp: configparser.ConfigParser, path: Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        cp.write(f, space_around_delimiters=True)


def extract_section_ints(cp: configparser.ConfigParser, section: str) -> List[int]:
    if section not in cp:
        return []
    vals: List[int] = []
    for k, v in cp[section].items():
        if k.startswith("reserved"):
            vals.append(int(v))
        else:
            vals.append(int(v))
    return vals


class MVSiliconHidClient:
    """USB HID client for NS-140Ver2 (MVSILICON protocol V2.39.3)."""

    def __init__(self) -> None:
        self.handle: Optional[int] = None
        self.out_report_len: int = 65
        self.in_report_len: int = 65
        self.device_info: Optional[HidDeviceInfo] = None

    @property
    def is_connected(self) -> bool:
        return self.handle is not None

    def connect(self, dev: HidDeviceInfo) -> None:
        self.disconnect()
        h = _kernel32.CreateFileW(
            dev.path,
            GENERIC_READ | GENERIC_WRITE,
            FILE_SHARE_READ | FILE_SHARE_WRITE,
            None,
            OPEN_EXISTING,
            0,
            None,
        )
        if not h or h == INVALID_HANDLE_VALUE:
            raise OSError(f"Không mở được cổng USB HID: {dev.label}. Hãy đóng ACPWorkbench.exe nếu đang mở.")

        pp_data = ctypes.c_void_p()
        if _hid.HidD_GetPreparsedData(h, ctypes.byref(pp_data)):
            try:
                caps = HIDP_CAPS()
                if _hid.HidP_GetCaps(pp_data, ctypes.byref(caps)) >= 0:
                    self.out_report_len = max(65, caps.OutputReportByteLength or 65)
                    self.in_report_len = max(65, caps.InputReportByteLength or 65)
            finally:
                _hid.HidD_FreePreparsedData(pp_data)

        self.handle = h
        self.device_info = dev

    def disconnect(self) -> None:
        if self.handle is not None:
            _kernel32.CloseHandle(self.handle)
            self.handle = None
            self.device_info = None

    def send_frame(self, frame: bytes) -> None:
        if self.handle is None:
            raise RuntimeError("Chưa kết nối mạch loa qua USB.")

        chunk_size = self.out_report_len - 1  # Exclude Report ID byte 0x00
        for offset in range(0, len(frame), chunk_size):
            chunk = frame[offset : offset + chunk_size]
            report = bytes([0x00]) + chunk + bytes(chunk_size - len(chunk))
            buf = ctypes.create_string_buffer(report, self.out_report_len)
            written = wt.DWORD(0)
            ok = _kernel32.WriteFile(
                self.handle, buf, self.out_report_len, ctypes.byref(written), None
            )
            if not ok:
                raise OSError("Lỗi ghi dữ liệu USB HID xuống mạch DSP.")
            time.sleep(0.008)

    def apply_ini(
        self,
        cp: configparser.ConfigParser,
        log_cb: Optional[Callable[[str], None]] = None,
    ) -> int:
        """Send all safe DSP effect & gain sections from INI to the board RAM."""
        sent = 0
        for sec_name, cmd in SAFE_DSP_SECTIONS:
            if sec_name not in cp:
                continue
            vals = extract_section_ints(cp, sec_name)
            if not vals:
                continue
            frame = build_effect_all_frame(cmd, vals)
            self.send_frame(frame)
            sent += 1
            if log_cb:
                log_cb(f"Đã gửi {sec_name} (0x{cmd:02X}, {len(vals)} tham số)")
            time.sleep(0.015)
        return sent

    def save_to_flash(self, repeats: int = 3) -> None:
        """Send Save to Flash command (0xFD)."""
        frame = build_save_flash_frame()
        for _ in range(repeats):
            self.send_frame(frame)
            time.sleep(0.15)
