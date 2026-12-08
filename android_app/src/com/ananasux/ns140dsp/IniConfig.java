package com.ananasux.ns140dsp;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Parses and updates ACPWorkbench .ini sections while preserving hardware/potentiometer settings.
 */
public class IniConfig {
    public static final Object[][] SAFE_SECTIONS = new Object[][]{
        {"0x81-Noise_Suppressor_Expander", 0x81},
        {"0x82-Low_Level_Compressor", 0x82},
        {"0x83-Compander", 0x83},
        {"0x84-Pitch_Shifter_Pro", 0x84},
        {"0x85-MV3D", 0x85},
        {"0x86-MV3D_Plus", 0x86},
        {"0x87-MVBass", 0x87},
        {"0x88-User-defined_Effect", 0x88},
        {"0x8a-MVBass_Classic", 0x8A},
        {"0x8b-Stereo_Widener", 0x8B},
        {"0x8c-PCM_Delay", 0x8C},
        {"0x8d-Harmonic_Exciter", 0x8D},
        {"0x8e-Phase_Control", 0x8E},
        {"0x8f-User-defined_Effect", 0x8F},
        {"0x90-User-defined_Effect", 0x90},
        {"0x91-EQ", 0x91},
        {"0x92-EQ", 0x92},
        {"0x93-DRC", 0x93},
        {"0x95-EQ", 0x95},
        {"0x99-EQ_DRC", 0x99},
        {"0x9b-Gain_Control", 0x9B},
        {"0x9d-Gain_Control", 0x9D},
        {"0x9f-Gain_Control", 0x9F},
    };

    private final Map<String, List<KeyVal>> sections = new LinkedHashMap<>();

    public static class KeyVal {
        public final String key;
        public String val;
        public KeyVal(String k, String v) {
            this.key = k;
            this.val = v;
        }
    }

    public static IniConfig parse(InputStream is) throws Exception {
        IniConfig cfg = new IniConfig();
        BufferedReader br = new BufferedReader(new InputStreamReader(is, StandardCharsets.UTF_8));
        String curSec = null;
        String line;
        while ((line = br.readLine()) != null) {
            String s = line.trim();
            if (s.isEmpty() || s.startsWith("#") || s.startsWith(";")) continue;
            if (s.startsWith("[") && s.endsWith("]")) {
                curSec = s.substring(1, s.length() - 1);
                if (!cfg.sections.containsKey(curSec)) {
                    cfg.sections.put(curSec, new ArrayList<>());
                }
            } else if (curSec != null && s.contains("=")) {
                int eq = s.indexOf('=');
                String k = s.substring(0, eq).trim();
                String v = s.substring(eq + 1).trim();
                cfg.sections.get(curSec).add(new KeyVal(k, v));
            }
        }
        return cfg;
    }

    public int getInt(String sec, String key, int defVal) {
        List<KeyVal> list = sections.get(sec);
        if (list == null) return defVal;
        for (KeyVal kv : list) {
            if (kv.key.equals(key)) {
                try {
                    return Integer.parseInt(kv.val);
                } catch (Exception ignored) {
                    return defVal;
                }
            }
        }
        return defVal;
    }

    public void setInt(String sec, String key, int val) {
        List<KeyVal> list = sections.get(sec);
        if (list == null) return;
        for (KeyVal kv : list) {
            if (kv.key.equals(key)) {
                kv.val = String.valueOf(val);
                return;
            }
        }
    }

    public List<Integer> getSectionInts(String sec) {
        List<Integer> out = new ArrayList<>();
        List<KeyVal> list = sections.get(sec);
        if (list == null) return out;
        for (KeyVal kv : list) {
            try {
                out.add(Integer.parseInt(kv.val));
            } catch (Exception ignored) {
            }
        }
        return out;
    }
}
