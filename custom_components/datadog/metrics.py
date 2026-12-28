"""Metric payloads matching the official Datadog integration.

Home Assistant's DogStatsD client is created with ``namespace=prefix``, and the
official integration also prefixes the metric name. With the default prefix
``hass``, a sensor is therefore submitted as ``hass.hass.sensor``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Any

from .const import CONF_INTERVAL, DEFAULT_INTERVAL, MIN_INTERVAL

STATE_UNKNOWN = "unknown"


def gauges_for_state(
    *,
    state: str | None,
    domain: str,
    entity_id: str,
    attributes: Mapping[str, Any],
    prefix: str,
    state_as_number: Callable[[], float],
) -> list[tuple[str, float | int, list[str]]]:
    """Return the gauges the official integration sends for one state.

    ``state_as_number`` is called only when the state is present and not
    unknown, matching the official listener. A ``ValueError`` means the state
    itself is not numeric; numeric attributes are still returned.
    """
    if state is None or state == STATE_UNKNOWN:
        return []

    metric = f"{prefix}.{domain}"
    tags = [f"entity:{entity_id}"]
    gauges: list[tuple[str, float | int, list[str]]] = []

    for key, value in attributes.items():
        if isinstance(value, (float, int, bool)):
            number = int(value) if isinstance(value, bool) else value
            attribute = f"{metric}.{key.replace(' ', '_')}"
            gauges.append((attribute, number, tags))

    try:
        gauges.append((metric, state_as_number(), tags))
    except ValueError:
        pass

    return gauges


def interval_seconds(options: Mapping[str, Any], data: Mapping[str, Any]) -> int:
    """Return the configured re-send interval in seconds."""
    raw = options.get(CONF_INTERVAL, data.get(CONF_INTERVAL, DEFAULT_INTERVAL))
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_INTERVAL
    if value < MIN_INTERVAL:
        return MIN_INTERVAL
    return value


def send_gauges(
    client: Any,
    gauges: Iterable[tuple[str, float | int, list[str]]],
    sample_rate: int,
) -> None:
    """Submit gauges through a DogStatsD client."""
    for metric, value, tags in gauges:
        client.gauge(metric, value, sample_rate=sample_rate, tags=tags)
