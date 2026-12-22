# Gateway firmware prototype

This ESP-IDF component is intentionally a receive-only skeleton. It selects `TWAI_MODE_LISTEN_ONLY` and asserts the transceiver's hardware silent pin before starting the controller. No transmit API, relay output, or vehicle actuation command exists.

The GPIO numbers and silent-level polarity are board placeholders, not approved wiring guidance. Confirm the transceiver datasheet and board schematic; physical CAN TX disconnection remains required for a read-only prototype. This source has not been built against a pinned ESP-IDF board target and is not road-ready firmware.
