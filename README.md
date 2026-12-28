# Datadog integration for Home Assistant

Custom copy of Home Assistant's official Datadog integration, based on Home Assistant 2026.12.3.

It still sends metrics to the local Datadog Agent over DogStatsD. Metric names stay the same as the official integration. With the default prefix `hass`, a sensor is `hass.hass.sensor`, tagged with `entity`.

The official integration sends a value only when the entity state changes. This copy sends the current values once at startup, and again on an interval, including entities whose state has not changed. The interval defaults to 60 seconds and can be changed in the integration options. The minimum is 10 seconds.

## Install

Home Assistant loads `custom_components/datadog` in place of the built-in integration.

1. Copy `custom_components/datadog` into the Home Assistant configuration directory.
2. Restart Home Assistant.
3. Open the existing Datadog integration options and set the interval if 60 seconds is not what you want.

The existing Datadog config entry keeps its host, port, prefix, and sample rate. An entry created by the official integration does not store an interval, so the first restart uses 60 seconds.

To go back to the official integration, remove `custom_components/datadog` and restart Home Assistant.

## License

Apache License 2.0. The original integration is part of [Home Assistant core](https://github.com/home-assistant/core/tree/2026.12.3/homeassistant/components/datadog).
