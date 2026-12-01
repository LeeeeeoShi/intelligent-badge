#include "portal.h"

#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#include <sys/time.h>

#include "bootloader_random.h"
#include "esp_event.h"
#include "esp_http_server.h"
#include "esp_netif.h"
#include "esp_random.h"
#include "esp_timer.h"
#include "esp_wifi.h"

#include "media.h"

extern const char page[] asm("_binary_portal_html_start");
static httpd_handle_t server;
static char pin[11];
static char network_id[5];
static int64_t expires;
static _Atomic int time_offset_minutes;

typedef struct {
    httpd_req_t *request;
    int64_t deadline;
} upload_t;

static esp_err_t page_handler(httpd_req_t *request)
{
    httpd_resp_set_type(request, "text/html; charset=utf-8");
    httpd_resp_set_hdr(request, "Cache-Control", "no-store");
    return httpd_resp_sendstr(request, page);
}

static bool portal_request(httpd_req_t *request)
{
    char token[5];
    return httpd_req_get_hdr_value_str(request, "X-Badge", token, sizeof(token)) == ESP_OK &&
           strcmp(token, "lite") == 0;
}

static int receive_upload(void *context, uint8_t *bytes, size_t size)
{
    upload_t *upload = context;
    if (esp_timer_get_time() >= upload->deadline) {
        return -1;
    }
    return httpd_req_recv(upload->request, (char *)bytes, size);
}

static esp_err_t upload_handler(httpd_req_t *request)
{
    if (!portal_request(request)) {
        return httpd_resp_send_err(request, HTTPD_403_FORBIDDEN, "Use the badge portal");
    }
    char query[16], value[2];
    if (httpd_req_get_url_query_str(request, query, sizeof(query)) != ESP_OK ||
        httpd_query_key_value(query, "slot", value, sizeof(value)) != ESP_OK ||
        value[0] < '0' || value[0] >= '0' + MEDIA_SLOT_COUNT || value[1]) {
        return httpd_resp_send_err(request, HTTPD_400_BAD_REQUEST, "Invalid slot");
    }
    upload_t upload = {.request = request, .deadline = expires};
    esp_err_t result = badge_media_replace(value[0] - '0', request->content_len,
                                          receive_upload, &upload);
    if (result == ESP_OK) {
        return httpd_resp_sendstr(request, "Saved");
    }
    if (result == ESP_ERR_INVALID_ARG || result == ESP_ERR_INVALID_CRC ||
        result == ESP_ERR_INVALID_SIZE || result == ESP_ERR_TIMEOUT) {
        return httpd_resp_send_err(request, HTTPD_400_BAD_REQUEST,
                                   "Incomplete transfer or invalid media");
    }
    return httpd_resp_send_err(request, HTTPD_500_INTERNAL_SERVER_ERROR, "Flash write failed");
}

static esp_err_t time_handler(httpd_req_t *request)
{
    if (!portal_request(request)) {
        return httpd_resp_send_err(request, HTTPD_403_FORBIDDEN, "Use the badge portal");
    }
    char query[48], extra;
    long long epoch;
    int offset;
    if (httpd_req_get_url_query_str(request, query, sizeof(query)) != ESP_OK ||
        sscanf(query, "epoch=%12lld&offset=%5d%c", &epoch, &offset, &extra) != 2 ||
        epoch < 1704067200 || epoch > 4102444800LL || offset < -720 || offset > 840) {
        return httpd_resp_send_err(request, HTTPD_400_BAD_REQUEST, "Invalid time");
    }
    const struct timeval time = {.tv_sec = epoch};
    if (settimeofday(&time, NULL) != 0) {
        return httpd_resp_send_err(request, HTTPD_500_INTERNAL_SERVER_ERROR, "Clock update failed");
    }
    atomic_store(&time_offset_minutes, offset);
    return httpd_resp_sendstr(request, "Clock synced");
}

void badge_portal_init(void)
{
    ESP_ERROR_CHECK(esp_netif_init());
    ESP_ERROR_CHECK(esp_event_loop_create_default());
    ESP_ERROR_CHECK(esp_netif_create_default_wifi_ap() ? ESP_OK : ESP_FAIL);
    const wifi_init_config_t config = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&config));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_AP));
}

esp_err_t badge_portal_open(void)
{
    if (server) {
        return ESP_OK;
    }
    bootloader_random_enable();
    const unsigned long first = esp_random() % 100000u;
    const unsigned long second = esp_random() % 100000u;
    bootloader_random_disable();
    snprintf(pin, sizeof(pin), "%05lu%05lu", first, second);
    wifi_config_t wifi = { .ap = {
        .channel = 6,
        .max_connection = 1,
        .authmode = WIFI_AUTH_WPA2_PSK,
        .pmf_cfg = {.capable = true, .required = false},
    }};
    uint8_t mac[6];
    esp_err_t result = esp_wifi_get_mac(WIFI_IF_AP, mac);
    if (result != ESP_OK) {
        return result;
    }
    const unsigned suffix = ((unsigned)mac[4] << 8 | mac[5]) % 10000;
    snprintf(network_id, sizeof(network_id), "%04u", suffix);
    snprintf((char *)wifi.ap.ssid, sizeof(wifi.ap.ssid), "Badge-Lite-%s", network_id);
    memcpy(wifi.ap.password, pin, sizeof(pin));
    result = esp_wifi_set_config(WIFI_IF_AP, &wifi);
    if (result != ESP_OK) {
        return result;
    }
    result = esp_wifi_start();
    if (result != ESP_OK) {
        return result;
    }

    const httpd_uri_t routes[] = {
        {.uri = "/", .method = HTTP_GET, .handler = page_handler},
        {.uri = "/upload", .method = HTTP_POST, .handler = upload_handler},
        {.uri = "/time", .method = HTTP_POST, .handler = time_handler},
    };
    httpd_config_t config = HTTPD_DEFAULT_CONFIG();
    config.stack_size = 10240;
    config.recv_wait_timeout = 3;
    config.send_wait_timeout = 3;
    config.lru_purge_enable = true;
    expires = esp_timer_get_time() + 180000000;
    result = httpd_start(&server, &config);
    if (result == ESP_OK) {
        for (size_t i = 0; i < sizeof(routes) / sizeof(routes[0]); i++) {
            result = httpd_register_uri_handler(server, &routes[i]);
            if (result != ESP_OK) {
                httpd_stop(server);
                server = NULL;
                break;
            }
        }
    }
    if (result != ESP_OK) {
        esp_wifi_stop();
    }
    return result;
}

void badge_portal_tick(void)
{
    if (server && esp_timer_get_time() >= expires) {
        if (httpd_stop(server) == ESP_OK) {
            server = NULL;
            esp_wifi_stop();
        }
    }
}

bool badge_portal_active(void)
{
    return server != NULL;
}

const char *badge_portal_pin(void)
{
    return pin;
}

const char *badge_portal_network_id(void)
{
    return network_id;
}

int badge_portal_time_offset(void)
{
    return atomic_load(&time_offset_minutes);
}
