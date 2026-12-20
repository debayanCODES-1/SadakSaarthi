#include "driver/gpio.h"
#include "driver/twai.h"
#include "esp_err.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

// Prototype pin assignment only; validate against the chosen board/transceiver.
static constexpr gpio_num_t kCanTx = GPIO_NUM_5;
static constexpr gpio_num_t kCanRx = GPIO_NUM_4;
static constexpr gpio_num_t kTransceiverSilent = GPIO_NUM_6;
static constexpr int kSilentLevel = 1;
static const char *kTag = "raksha_read_only";

extern "C" void app_main() {
  // Hardware silent mode is asserted before initializing the CAN controller.
  ESP_ERROR_CHECK(gpio_set_direction(kTransceiverSilent, GPIO_MODE_OUTPUT));
  ESP_ERROR_CHECK(gpio_set_level(kTransceiverSilent, kSilentLevel));

  twai_general_config_t general = TWAI_GENERAL_CONFIG_DEFAULT(kCanTx, kCanRx, TWAI_MODE_LISTEN_ONLY);
  twai_timing_config_t timing = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config_t filter = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  ESP_ERROR_CHECK(twai_driver_install(&general, &timing, &filter));
  ESP_ERROR_CHECK(twai_start());
  ESP_LOGI(kTag, "CAN listen-only active; no transmit or actuation commands are implemented");

  while (true) {
    twai_message_t frame{};
    if (twai_receive(&frame, pdMS_TO_TICKS(1000)) == ESP_OK) {
      ESP_LOGD(kTag, "Received CAN frame id=%lu dlc=%d", frame.identifier, frame.data_length_code);
    }
  }
}
