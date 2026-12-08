package com.ananasux.ns140dsp;

import android.app.Activity;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Color;
import android.graphics.Typeface;
import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbManager;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.Spinner;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public class MainActivity extends Activity {
    private static final String ACTION_USB_PERMISSION = "com.ananasux.ns140dsp.USB_PERMISSION";

    private UsbManager usbManager;
    private final MVSiliconUsb usbClient = new MVSiliconUsb();
    private IniConfig currentCfg;

    private TextView statusTxt;
    private TextView logTxt;
    private Button btnConnect;
    private Spinner presetSpinner;

    private SeekBar sbOutGain, sbSub58, sbKick88, sbMud170, sbMid1250, sbTreb10k, sbTreb14k, sbHpf;
    private TextView tvOutGain, tvSub58, tvKick88, tvMud170, tvMid1250, tvTreb10k, tvTreb14k, tvHpf;
    private Switch swHpf, swVbc, swExc, swDeq, swDrc;

    private final String[] presetFiles = new String[]{
        "tba07.12_pioneer_bo_master.ini",
        "tba07.12_punchy_bass.ini",
        "tba07.12_deep_bass_edm.ini",
        "tba07.12_bolero_sweet_vocal.ini",
        "tba07.12_chill_night_flat.ini",
        "tba07.12.ini",
        "MS140v2_dynamic_eq.ini"
    };

    private final String[] presetLabels = new String[]{
        "★ Master: B&O + Pioneer + Treble 3.3µF",
        "Bass Căng – Đánh Chắc (Đa dụng)",
        "EDM / Remix – Bass Sâu & Sáng",
        "Bolero / Acoustic – Giọng Hát Ngọt",
        "Nghe Nhỏ Ban Đêm – Tự Nhiên",
        "Gốc Thực Tế Mạch (tba07.12)",
        "Gốc NS-140Ver2 (Dynamic EQ)"
    };

    private final BroadcastReceiver usbReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            if (ACTION_USB_PERMISSION.equals(intent.getAction())) {
                UsbDevice device = intent.getParcelableExtra(UsbManager.EXTRA_DEVICE);
                if (intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false) && device != null) {
                    openUsbDevice(device);
                } else {
                    appendLog("Người dùng từ chối cấp quyền USB OTG.");
                }
            }
        }
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        usbManager = (UsbManager) getSystemService(Context.USB_SERVICE);

        IntentFilter filter = new IntentFilter(ACTION_USB_PERMISSION);
        if (Build.VERSION.SDK_INT >= 33) {
            registerReceiver(usbReceiver, filter, Context.RECEIVER_NOT_EXPORTED);
        } else {
            registerReceiver(usbReceiver, filter);
        }

        buildLayout();
        loadPresetAsset(presetFiles[0]);
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        try {
            unregisterReceiver(usbReceiver);
        } catch (Exception ignored) {
        }
        usbClient.disconnect();
    }

    private int dp(int v) {
        return (int) (v * getResources().getDisplayMetrics().density);
    }

    private void buildLayout() {
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(14), dp(12), dp(14), dp(20));
        scroll.addView(root);

        // Header status
        statusTxt = new TextView(this);
        statusTxt.setText("● Chưa kết nối USB OTG");
        statusTxt.setTextColor(Color.parseColor("#B91C1C"));
        statusTxt.setTextSize(15);
        statusTxt.setTypeface(null, Typeface.BOLD);
        root.addView(statusTxt);

        btnConnect = new Button(this);
        btnConnect.setText("Quét & Kết nối loa qua USB OTG");
        btnConnect.setOnClickListener(v -> onConnectClick());
        root.addView(btnConnect);

        // Preset selector
        TextView lblPreset = new TextView(this);
        lblPreset.setText("Chọn nhanh Preset (.ini):");
        lblPreset.setTypeface(null, Typeface.BOLD);
        lblPreset.setPadding(0, dp(10), 0, dp(4));
        root.addView(lblPreset);

        presetSpinner = new Spinner(this);
        ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_dropdown_item, presetLabels);
        presetSpinner.setAdapter(adapter);
        presetSpinner.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            @Override
            public void onItemSelected(AdapterView<?> parent, View view, int pos, long id) {
                loadPresetAsset(presetFiles[pos]);
            }
            @Override
            public void onNothingSelected(AdapterView<?> parent) {}
        });
        root.addView(presetSpinner);

        // Sliders
        TextView lblTune = new TextView(this);
        lblTune.setText("Tinh chỉnh trực tiếp (Giữ nguyên chiết áp mạch):");
        lblTune.setTypeface(null, Typeface.BOLD);
        lblTune.setPadding(0, dp(12), 0, dp(4));
        root.addView(lblTune);

        tvOutGain = new TextView(this);
        sbOutGain = addSlider(root, "Âm lượng tổng (Out Gain)", 3096, tvOutGain);

        tvSub58 = new TextView(this);
        sbSub58 = addSlider(root, "Lực Sub Bass (58 Hz)", 28, tvSub58);

        tvKick88 = new TextView(this);
        sbKick88 = addSlider(root, "Độ căng trống Kick (88 Hz)", 28, tvKick88);

        tvMud170 = new TextView(this);
        sbMud170 = addSlider(root, "Giảm ù thùng 5L (170 Hz)", 20, tvMud170);

        tvMid1250 = new TextView(this);
        sbMid1250 = addSlider(root, "Độ ngọt Mid / Vocal (1250 Hz)", 20, tvMid1250);

        tvTreb10k = new TextView(this);
        sbTreb10k = addSlider(root, "Độ sáng Treble (10.5 kHz)", 20, tvTreb10k);

        tvTreb14k = new TextView(this);
        sbTreb14k = addSlider(root, "Tí tách Siêu cao (14.5 kHz)", 20, tvTreb14k);

        tvHpf = new TextView(this);
        sbHpf = addSlider(root, "Cắt siêu trầm HPF (20–80 Hz)", 60, tvHpf);

        // Switches
        swHpf = addSwitch(root, "Bật HPF Subsonic (ButterWorth)");
        swVbc = addSwitch(root, "Bật Virtual Bass Classic");
        swExc = addSwitch(root, "Bật Harmonic Exciter");
        swDeq = addSwitch(root, "Bật Dynamic EQ");
        swDrc = addSwitch(root, "Bật DRC Bảo vệ loa");

        // Action buttons
        Button btnApply = new Button(this);
        btnApply.setText("▶ ÁP DỤNG NGAY XUỐNG LOA (NGHE THỬ)");
        btnApply.setOnClickListener(v -> applyToBoard());
        root.addView(btnApply);

        Button btnFlash = new Button(this);
        btnFlash.setText("💾 LƯU VĨNH VIỄN VÀO FLASH (3 LẦN)");
        btnFlash.setOnClickListener(v -> saveFlash());
        root.addView(btnFlash);

        // Log
        logTxt = new TextView(this);
        logTxt.setTextSize(12);
        logTxt.setTextColor(Color.DKGRAY);
        logTxt.setPadding(0, dp(8), 0, 0);
        root.addView(logTxt);

        setContentView(scroll);
    }

    private SeekBar addSlider(LinearLayout parent, String title, int max, TextView valView) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(0, dp(6), 0, 0);
        TextView t = new TextView(this);
        t.setText(title);
        t.setLayoutParams(new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        row.addView(t);
        row.addView(valView);
        parent.addView(row);

        SeekBar sb = new SeekBar(this);
        sb.setMax(max);
        sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int p, boolean fromUser) {
                updateSliderLabels();
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        parent.addView(sb);
        return sb;
    }

    private Switch addSwitch(LinearLayout parent, String title) {
        Switch sw = new Switch(this);
        sw.setText(title);
        sw.setPadding(0, dp(6), 0, dp(6));
        parent.addView(sw);
        return sw;
    }

    private void updateSliderLabels() {
        tvOutGain.setText(String.valueOf(1000 + sbOutGain.getProgress()));
        tvSub58.setText(String.format("%+.1f dB", (sbSub58.getProgress() - 12) * 0.5));
        tvKick88.setText(String.format("%+.1f dB", (sbKick88.getProgress() - 12) * 0.5));
        tvMud170.setText(String.format("%+.1f dB", (sbMud170.getProgress() - 12) * 0.5));
        tvMid1250.setText(String.format("%+.1f dB", (sbMid1250.getProgress() - 8) * 0.5));
        tvTreb10k.setText(String.format("%+.1f dB", (sbTreb10k.getProgress() - 8) * 0.5));
        tvTreb14k.setText(String.format("%+.1f dB", (sbTreb14k.getProgress() - 8) * 0.5));
        tvHpf.setText((20 + sbHpf.getProgress()) + " Hz");
    }

    private void loadPresetAsset(String fileName) {
        try (InputStream is = getAssets().open("configs/" + fileName)) {
            currentCfg = IniConfig.parse(is);
            syncUiFromCfg();
            appendLog("Đã nạp preset: " + fileName);
        } catch (Exception e) {
            appendLog("Lỗi đọc preset: " + e.getMessage());
        }
    }

    private int dbToProgress(int raw, int zeroOffset) {
        double db = raw / 256.0;
        int p = (int) Math.round(db / 0.5) + zeroOffset;
        return Math.max(0, p);
    }

    private int progressToRaw(int progress, int zeroOffset) {
        double db = (progress - zeroOffset) * 0.5;
        return (int) Math.round(db * 256.0);
    }

    private void syncUiFromCfg() {
        if (currentCfg == null) return;
        int og = currentCfg.getInt("0x9b-Gain_Control", "gain", 4049);
        sbOutGain.setProgress(Math.max(0, Math.min(3096, og - 1000)));
        sbSub58.setProgress(Math.min(28, dbToProgress(currentCfg.getInt("0x95-EQ", "filter1_gain", 0), 12)));
        sbKick88.setProgress(Math.min(28, dbToProgress(currentCfg.getInt("0x95-EQ", "filter2_gain", 0), 12)));
        sbMud170.setProgress(Math.min(20, dbToProgress(currentCfg.getInt("0x95-EQ", "filter3_gain", 0), 12)));
        sbMid1250.setProgress(Math.min(20, dbToProgress(currentCfg.getInt("0x95-EQ", "filter5_gain", 0), 8)));
        sbTreb10k.setProgress(Math.min(20, dbToProgress(currentCfg.getInt("0x95-EQ", "filter8_gain", 0), 8)));
        sbTreb14k.setProgress(Math.min(20, dbToProgress(currentCfg.getInt("0x95-EQ", "filter9_gain", 0), 8)));
        int hpf = currentCfg.getInt("0x8f-User-defined_Effect", "Cut Freq", 40);
        sbHpf.setProgress(Math.max(0, Math.min(60, hpf - 20)));

        swHpf.setChecked(currentCfg.getInt("0x8f-User-defined_Effect", "enable", 0) == 1);
        swVbc.setChecked(currentCfg.getInt("0x8a-MVBass_Classic", "enable", 0) == 1);
        swExc.setChecked(currentCfg.getInt("0x8d-Harmonic_Exciter", "enable", 0) == 1);
        swDeq.setChecked(currentCfg.getInt("0x90-User-defined_Effect", "enable", 0) == 1);
        swDrc.setChecked(currentCfg.getInt("0x93-DRC", "enable", 0) == 1);
        updateSliderLabels();
    }

    private void syncCfgFromUi() {
        if (currentCfg == null) return;
        int gain = 1000 + sbOutGain.getProgress();
        currentCfg.setInt("0x9b-Gain_Control", "gain", gain);
        currentCfg.setInt("0x9d-Gain_Control", "gain", gain);
        currentCfg.setInt("0x95-EQ", "filter1_gain", progressToRaw(sbSub58.getProgress(), 12));
        currentCfg.setInt("0x95-EQ", "filter2_gain", progressToRaw(sbKick88.getProgress(), 12));
        currentCfg.setInt("0x95-EQ", "filter3_gain", progressToRaw(sbMud170.getProgress(), 12));
        currentCfg.setInt("0x95-EQ", "filter5_gain", progressToRaw(sbMid1250.getProgress(), 8));
        currentCfg.setInt("0x95-EQ", "filter8_gain", progressToRaw(sbTreb10k.getProgress(), 8));
        currentCfg.setInt("0x95-EQ", "filter9_gain", progressToRaw(sbTreb14k.getProgress(), 8));
        currentCfg.setInt("0x8f-User-defined_Effect", "enable", swHpf.isChecked() ? 1 : 0);
        currentCfg.setInt("0x8f-User-defined_Effect", "Cut Freq", 20 + sbHpf.getProgress());
        currentCfg.setInt("0x8a-MVBass_Classic", "enable", swVbc.isChecked() ? 1 : 0);
        currentCfg.setInt("0x8d-Harmonic_Exciter", "enable", swExc.isChecked() ? 1 : 0);
        currentCfg.setInt("0x90-User-defined_Effect", "enable", swDeq.isChecked() ? 1 : 0);
        currentCfg.setInt("0x93-DRC", "enable", swDrc.isChecked() ? 1 : 0);
    }

    private void onConnectClick() {
        if (usbClient.isConnected()) {
            usbClient.disconnect();
            statusTxt.setText("● Đã ngắt kết nối");
            statusTxt.setTextColor(Color.parseColor("#B91C1C"));
            btnConnect.setText("Quét & Kết nối loa qua USB OTG");
            appendLog("Đã ngắt kết nối USB.");
            return;
        }
        Map<String, UsbDevice> map = usbManager.getDeviceList();
        UsbDevice chosen = null;
        for (UsbDevice d : map.values()) {
            for (int i = 0; i < d.getInterfaceCount(); i++) {
                if (d.getInterface(i).getInterfaceClass() == UsbConstants.USB_CLASS_HID) {
                    chosen = d;
                    String p = d.getProductName();
                    if (p != null && p.toLowerCase().contains("nature")) break;
                }
            }
        }
        if (chosen == null) {
            Toast.makeText(this, "Không tìm thấy mạch loa qua USB OTG.", Toast.LENGTH_LONG).show();
            appendLog("Không thấy thiết bị USB HID. Hãy kiểm tra cáp OTG và bật nguồn loa.");
            return;
        }
        if (usbManager.hasPermission(chosen)) {
            openUsbDevice(chosen);
        } else {
            PendingIntent pi = PendingIntent.getBroadcast(
                this, 0, new Intent(ACTION_USB_PERMISSION),
                PendingIntent.FLAG_IMMUTABLE
            );
            usbManager.requestPermission(chosen, pi);
        }
    }

    private void openUsbDevice(UsbDevice device) {
        try {
            usbClient.connect(usbManager, device);
            statusTxt.setText("● Đã kết nối: " + usbClient.getDeviceName());
            statusTxt.setTextColor(Color.parseColor("#15803D"));
            btnConnect.setText("Ngắt kết nối USB");
            appendLog("Kết nối thành công: " + usbClient.getDeviceName());
        } catch (Exception e) {
            appendLog("Lỗi kết nối: " + e.getMessage());
            Toast.makeText(this, e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }

    private void applyToBoard() {
        if (!usbClient.isConnected()) {
            Toast.makeText(this, "Hãy kết nối USB OTG với mạch loa trước.", Toast.LENGTH_SHORT).show();
            return;
        }
        syncCfgFromUi();
        new Thread(() -> {
            try {
                int count = 0;
                for (Object[] item : IniConfig.SAFE_SECTIONS) {
                    String sec = (String) item[0];
                    int cmd = (Integer) item[1];
                    List<Integer> vals = currentCfg.getSectionInts(sec);
                    if (!vals.isEmpty()) {
                        usbClient.sendFrame(MVSiliconUsb.buildEffectAllFrame(cmd, vals));
                        count++;
                        Thread.sleep(15);
                    }
                }
                final int total = count;
                runOnUiThread(() -> {
                    appendLog("✔ Đã gửi " + total + " khối DSP xuống loa!");
                    Toast.makeText(this, "Đã áp dụng xuống loa!", Toast.LENGTH_SHORT).show();
                });
            } catch (Exception e) {
                runOnUiThread(() -> appendLog("✘ Lỗi gửi DSP: " + e.getMessage()));
            }
        }).start();
    }

    private void saveFlash() {
        if (!usbClient.isConnected()) {
            Toast.makeText(this, "Hãy kết nối USB OTG trước khi lưu Flash.", Toast.LENGTH_SHORT).show();
            return;
        }
        new Thread(() -> {
            try {
                usbClient.saveToFlash(3);
                runOnUiThread(() -> {
                    appendLog("✔ Đã lưu vĩnh viễn vào Flash (3 lần)!");
                    Toast.makeText(this, "Đã lưu vào Flash thành công!", Toast.LENGTH_SHORT).show();
                });
            } catch (Exception e) {
                runOnUiThread(() -> appendLog("✘ Lỗi lưu Flash: " + e.getMessage()));
            }
        }).start();
    }

    private void appendLog(String msg) {
        String cur = logTxt.getText().toString();
        List<String> lines = new ArrayList<>();
        if (!cur.isEmpty()) {
            for (String l : cur.split("\n")) lines.add(l);
        }
        lines.add(msg);
        while (lines.size() > 8) lines.remove(0);
        StringBuilder sb = new StringBuilder();
        for (String l : lines) sb.append(l).append("\n");
        logTxt.setText(sb.toString().trim());
    }
}
