"""Constants for the Datadog integration."""

DOMAIN = "datadog"

CONF_RATE = "rate"
CONF_INTERVAL = "interval"

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8125
DEFAULT_PREFIX = "hass"
DEFAULT_RATE = 1
# Re-send current values on this interval. Existing config entries do not
# store the option, so this is also the value used after an upgrade.
DEFAULT_INTERVAL = 60
MIN_INTERVAL = 10
