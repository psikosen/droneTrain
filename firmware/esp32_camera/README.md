# ESP32-CAM Notes

Use the standard ESP32-CAM web server example first. The Pi agent expects an MJPEG stream URL, commonly:

```text
http://192.168.4.1:81/stream
```

For early follow tests, wear or hold one clear target:

- ArUco marker if using `camera.tracker: aruco`
- Bright high-contrast color if using `camera.tracker: color`

Update `configs/hover.yaml` with the stream URL and tracker settings.

The ESP32-CAM should not be the only obstacle-avoidance sensor. Add ToF or depth sensors for wall distance, then pass those distances into `SafetyGate.sanitize`.
