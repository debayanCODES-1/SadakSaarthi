# Hardware integration boundary

The firmware folder is a source sketch, not a released gateway image. Before any bench use, select and document a specific ESP32-S3 board, transceiver, pin map, silent-mode polarity, power design, enclosure, and fused installation.

For a read-only prototype:

- Keep CAN controller in listen-only mode.
- Assert the transceiver's hardware silent mode before starting CAN reception.
- Physically disconnect or omit the CAN transmit path; do not rely only on software.
- Do not connect to ignition, brake hydraulics, ABS, throttle, motor control, or an immobilizer.
- Validate the installation on a bench fixture and simulated bus before any vehicle integration.
- Never infer safety or readiness from missing, stale, invalid, or uncalibrated measurements.

The GPIO levels in the sketch are placeholders. Transceiver behavior differs by part and must be checked against its datasheet and board schematic. No warranty, homologation, or road-use claim is made.
