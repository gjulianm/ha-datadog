# Datadog integration for Home Assistant

Custom copy of Home Assistant's official Datadog integration, based on Home Assistant 2026.12.3.

It still sends metrics to the local Datadog Agent over DogStatsD. Metric names stay the same as the official integration. With the default prefix `hass`, a sensor is `hass.hass.sensor`, tagged with `entity`.

The official integration sends a value only when the entity state changes. This copy sends the current values once at startup, and again on an interval, including entities whose state has not changed. The interval defaults to 60 seconds and can be changed in the integration options. The minimum is 10 seconds.

## Install

Home Assistant loads `custom_components/datadog` in place of the built-in integration. On Home Assistant 2026.12 this can be installed from the UI.

1. Open Settings > Marketplace.
2. Select Add from link. Connect GitHub if Marketplace asks.
3. Enter `https://github.com/gjulianm/ha-datadog` and add it as an integration.
4. Open the repository, select Install, and confirm that it replaces the built-in Datadog integration.
5. Restart Home Assistant when Marketplace asks. The built-in Datadog integration is already loaded, so the replacement starts after the restart.
6. Open the existing Datadog integration options and set the interval if 60 seconds is not what you want.

This repository is not in the Marketplace catalog, because it replaces a built-in integration. Add it from the link above.

Manual install still works: copy `custom_components/datadog` into the Home Assistant configuration directory and restart.

The existing Datadog config entry keeps its host, port, prefix, and sample rate. An entry created by the official integration does not store an interval, so the first restart uses 60 seconds.

To go back to the official integration, remove `custom_components/datadog` and restart Home Assistant.

## License

Apache License 2.0. The original integration is part of [Home Assistant core](https://github.com/home-assistant/core/tree/2026.12.3/homeassistant/components/datadog).
