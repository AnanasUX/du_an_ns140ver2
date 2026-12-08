package com.ananasux.ns140dsp;

import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbDeviceConnection;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;
import android.hardware.usb.UsbManager;

import java.util.List;

/**
 * MVSILICON V2.39.3 USB HID Host driver for Android OTG.
 * Sends 64-byte HID packets with frame: 0xA5 0x5A <CMD> <LEN> <PAYLOAD> 0x16.
 */
public class MVSiliconUsb {
    private UsbDeviceConnection connection;
    private UsbInterface usbInterface;
    private UsbEndpoint outEndpoint;
    private UsbDevice connectedDevice;

    public boolean isConnected() {
        return connection != null && outEndpoint != null;
    }

    public String getDeviceName() {
        if (connectedDevice == null) return "";
        String prod = connectedDevice.getProductName();
        return (prod != null && !prod.isEmpty()) ? prod : connectedDevice.getDeviceName();
    }

    public void connect(UsbManager manager, UsbDevice device) throws Exception {
        disconnect();
        UsbInterface targetIface = null;
        UsbEndpoint targetEp = null;

        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface iface = device.getInterface(i);
            if (iface.getInterfaceClass() == UsbConstants.USB_CLASS_HID) {
                for (int e = 0; e < iface.getEndpointCount(); e++) {
                    UsbEndpoint ep = iface.getEndpoint(e);
                    if (ep.getDirection() == UsbConstants.USB_DIR_OUT) {
                        targetIface = iface;
                        targetEp = ep;
                        break;
                    }
                }
            }
            if (targetEp != null) break;
        }

        if (targetIface == null || targetEp == null) {
            throw new Exception("Thiết bị không có cổng USB HID OUT.");
        }

        UsbDeviceConnection conn = manager.openDevice(device);
        if (conn == null) {
            throw new Exception("Không mở được kết nối USB (chưa cấp quyền).");
        }
        if (!conn.claimInterface(targetIface, true)) {
            conn.close();
            throw new Exception("Không chiếm được quyền giao tiếp USB HID.");
        }

        this.connection = conn;
        this.usbInterface = targetIface;
        this.outEndpoint = targetEp;
        this.connectedDevice = device;
    }

    public void disconnect() {
        if (connection != null) {
            try {
                if (usbInterface != null) {
                    connection.releaseInterface(usbInterface);
                }
                connection.close();
            } catch (Exception ignored) {
            }
        }
        connection = null;
        usbInterface = null;
        outEndpoint = null;
        connectedDevice = null;
    }

    public static byte[] buildFrame(int cmd, byte[] payload) {
        int len = payload == null ? 0 : payload.length;
        byte[] frame = new byte[5 + len];
        frame[0] = (byte) 0xA5;
        frame[1] = (byte) 0x5A;
        frame[2] = (byte) (cmd & 0xFF);
        frame[3] = (byte) (len & 0xFF);
        if (len > 0) {
            System.arraycopy(payload, 0, frame, 4, len);
        }
        frame[4 + len] = (byte) 0x16;
        return frame;
    }

    public static byte[] buildEffectAllFrame(int cmd, List<Integer> values) {
        byte[] payload = new byte[1 + values.size() * 2];
        payload[0] = (byte) 0xFF;
        for (int i = 0; i < values.size(); i++) {
            int v = Math.max(-32768, Math.min(32767, values.get(i)));
            payload[1 + i * 2] = (byte) (v & 0xFF);
            payload[2 + i * 2] = (byte) ((v >> 8) & 0xFF);
        }
        return buildFrame(cmd, payload);
    }

    public void sendFrame(byte[] frame) throws Exception {
        if (!isConnected()) {
            throw new Exception("Chưa kết nối loa qua USB OTG.");
        }
        int pktSize = Math.max(64, outEndpoint.getMaxPacketSize());
        for (int off = 0; off < frame.length; off += pktSize) {
            byte[] pkt = new byte[pktSize];
            int copyLen = Math.min(pktSize, frame.length - off);
            System.arraycopy(frame, off, pkt, 0, copyLen);
            int sent = connection.bulkTransfer(outEndpoint, pkt, pkt.length, 500);
            if (sent < 0) {
                throw new Exception("Lỗi gửi gói tin USB HID xuống mạch DSP.");
            }
            Thread.sleep(8);
        }
    }

    public void saveToFlash(int repeats) throws Exception {
        byte[] frame = buildFrame(0xFD, null);
        for (int i = 0; i < repeats; i++) {
            sendFrame(frame);
            Thread.sleep(150);
        }
    }
}
