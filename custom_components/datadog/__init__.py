"""Send Home Assistant state to a local Datadog Agent over DogStatsD.

This is a custom copy of Home Assistant's official Datadog integration, based
on Home Assistant 2026.12.3. It keeps the same DogStatsD metric names and tags,
and additionally re-sends current values on a configurable interval.
"""

from datetime import timedelta
import logging

from datadog import DogStatsd, initialize

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_HOST,
    CONF_PORT,
    CONF_PREFIX,
    EVENT_LOGBOOK_ENTRY,
    EVENT_STATE_CHANGED,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, state as state_helper
from homeassistant.helpers.event import async_track_time_interval

from .const import CONF_RATE, DOMAIN
from .metrics import gauges_for_state, interval_seconds, send_gauges

_LOGGER = logging.getLogger(__name__)

type DatadogConfigEntry = ConfigEntry[DogStatsd]

CONFIG_SCHEMA = cv.removed(DOMAIN, raise_if_present=False)


def _send_state(client: DogStatsd, prefix: str, sample_rate: int, state) -> None:
    """Send one Home Assistant state using the official metric layout."""
    if state is None:
        return
    gauges = gauges_for_state(
        state=state.state,
        domain=state.domain,
        entity_id=state.entity_id,
        attributes=state.attributes,
        prefix=prefix,
        state_as_number=lambda: state_helper.state_as_number(state),
    )
    send_gauges(client, gauges, sample_rate)


async def async_setup_entry(hass: HomeAssistant, entry: DatadogConfigEntry) -> None:
    """Set up Datadog from a config entry."""

    data = entry.data
    options = entry.options
    host = data[CONF_HOST]
    port = data[CONF_PORT]
    prefix = options[CONF_PREFIX]
    sample_rate = options[CONF_RATE]
    interval = interval_seconds(options, data)

    statsd_client = DogStatsd(
        host=host, port=port, namespace=prefix, disable_telemetry=True
    )
    entry.runtime_data = statsd_client

    initialize(statsd_host=host, statsd_port=port)

    def logbook_entry_listener(event):
        name = event.data.get("name")
        message = event.data.get("message")

        entry.runtime_data.event(
            title="Home Assistant",
            message=f"%%% \n **{name}** {message} \n %%%",
            tags=[
                f"entity:{event.data.get('entity_id')}",
                f"domain:{event.data.get('domain')}",
            ],
        )

    def state_changed_listener(event):
        _send_state(
            entry.runtime_data,
            prefix,
            sample_rate,
            event.data.get("new_state"),
        )

    def resend_current_states(_now) -> None:
        for state in hass.states.async_all():
            _send_state(entry.runtime_data, prefix, sample_rate, state)

    entry.async_on_unload(
        hass.bus.async_listen(EVENT_LOGBOOK_ENTRY, logbook_entry_listener)
    )
    entry.async_on_unload(
        hass.bus.async_listen(EVENT_STATE_CHANGED, state_changed_listener)
    )
    entry.async_on_unload(
        async_track_time_interval(
            hass, resend_current_states, timedelta(seconds=interval)
        )
    )
    # The official integration waits for the next state change. Send the
    # current values once at startup so a steady entity is present immediately.
    resend_current_states(None)

    async def _reload_on_options_update(hass: HomeAssistant, updated: ConfigEntry) -> None:
        await hass.config_entries.async_reload(updated.entry_id)

    entry.async_on_unload(entry.add_update_listener(_reload_on_options_update))


async def async_unload_entry(hass: HomeAssistant, entry: DatadogConfigEntry) -> None:
    """Unload a Datadog config entry."""
    runtime = entry.runtime_data
    runtime.flush()
    runtime.close_socket()
