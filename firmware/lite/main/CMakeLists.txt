idf_component_register(SRCS "badge.c" "display.c" "motion.c" "media.c" "portal.c"
                       EMBED_TXTFILES "portal.html"
                       PRIV_REQUIRES bootloader_support esp_driver_gpio esp_driver_i2c esp_driver_spi
                                     esp_event esp_http_server esp_lcd esp_netif
                                     esp_partition esp_timer esp_wifi nvs_flash)
