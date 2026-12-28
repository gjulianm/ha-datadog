import sys
import types
import unittest
from pathlib import Path

# Import the metric helpers without loading the integration package, which
# requires Home Assistant and the Datadog client.
_ROOT = Path(__file__).resolve().parents[1]
_pkg = types.ModuleType("custom_components")
_pkg.__path__ = [str(_ROOT / "custom_components")]
_integration = types.ModuleType("custom_components.datadog")
_integration.__path__ = [str(_ROOT / "custom_components" / "datadog")]
sys.modules.setdefault("custom_components", _pkg)
sys.modules.setdefault("custom_components.datadog", _integration)

from custom_components.datadog.metrics import gauges_for_state, interval_seconds


class GaugeLayoutTest(unittest.TestCase):
    def test_numeric_state_and_attributes(self):
        gauges = gauges_for_state(
            state="21.5",
            domain="sensor",
            entity_id="sensor.outdoor_temperature",
            attributes={"battery_level": 80, "friendly_name": "Outdoor", "on": True},
            prefix="hass",
            state_as_number=lambda: 21.5,
        )
        self.assertEqual(
            gauges,
            [
                ("hass.sensor.battery_level", 80, ["entity:sensor.outdoor_temperature"]),
                ("hass.sensor.on", 1, ["entity:sensor.outdoor_temperature"]),
                ("hass.sensor", 21.5, ["entity:sensor.outdoor_temperature"]),
            ],
        )

    def test_unknown_state_sends_nothing(self):
        gauges = gauges_for_state(
            state="unknown",
            domain="sensor",
            entity_id="sensor.outdoor_temperature",
            attributes={"battery_level": 80},
            prefix="hass",
            state_as_number=lambda: 0,
        )
        self.assertEqual(gauges, [])

    def test_non_numeric_state_still_sends_numeric_attributes(self):
        def boom():
            raise ValueError

        gauges = gauges_for_state(
            state="heat",
            domain="climate",
            entity_id="climate.salon",
            attributes={"current_temperature": 19},
            prefix="hass",
            state_as_number=boom,
        )
        self.assertEqual(
            gauges,
            [("hass.climate.current_temperature", 19, ["entity:climate.salon"])],
        )


class IntervalTest(unittest.TestCase):
    def test_default_when_missing(self):
        self.assertEqual(interval_seconds({}, {}), 60)

    def test_options_override_data(self):
        self.assertEqual(interval_seconds({"interval": 120}, {"interval": 30}), 120)

    def test_below_minimum_is_raised(self):
        self.assertEqual(interval_seconds({"interval": 1}, {}), 10)

    def test_invalid_value_uses_default(self):
        self.assertEqual(interval_seconds({"interval": "soon"}, {}), 60)


if __name__ == "__main__":
    unittest.main()
