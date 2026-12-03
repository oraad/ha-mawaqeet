"""Test event platform."""

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.mawaqeet.const import (
    CALCULATION_METHOD,
    DOMAIN,
    MADHAB,
    MAWAQEET_EVENT,
    PRAYER_TIME_TRIGGER,
)
from custom_components.mawaqeet.event import LATEST_PRAYER_REMINDER, LATEST_PRAYER_TIME
from custom_components.mawaqeet.prayer_enums import (
    REMINDER_SCHEDULE_PRAYERS,
    PrayerTime,
)


async def test_prayer_time_event_entity(hass: HomeAssistant) -> None:
    """Test event entity updates when bus event fires."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Home",
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi"},
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state == ConfigEntryState.LOADED

    coordinator = entry.runtime_data.coordinator
    device_id = coordinator.device_id
    assert device_id is not None

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "event", DOMAIN, f"{entry.entry_id}_{LATEST_PRAYER_TIME}"
    )
    assert entity_id is not None

    hass.bus.async_fire(
        MAWAQEET_EVENT,
        {
            "device_id": device_id,
            "type": PRAYER_TIME_TRIGGER,
            "prayer": str(PrayerTime.FAJR),
        },
    )
    await hass.async_block_till_done()

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.attributes.get("event_type") == str(PrayerTime.FAJR)


async def test_event_types_match_what_can_fire(hass: HomeAssistant) -> None:
    """Reminders only fire for schedulable prayers; time events for all."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Home",
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi"},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    registry = er.async_get(hass)
    time_id = registry.async_get_entity_id(
        "event", DOMAIN, f"{entry.entry_id}_{LATEST_PRAYER_TIME}"
    )
    reminder_id = registry.async_get_entity_id(
        "event", DOMAIN, f"{entry.entry_id}_{LATEST_PRAYER_REMINDER}"
    )
    assert time_id is not None
    assert reminder_id is not None

    time_state = hass.states.get(time_id)
    reminder_state = hass.states.get(reminder_id)
    assert time_state is not None
    assert reminder_state is not None
    assert set(time_state.attributes["event_types"]) == {str(p) for p in PrayerTime}
    assert set(reminder_state.attributes["event_types"]) == {
        str(p) for p in REMINDER_SCHEDULE_PRAYERS
    }


async def test_entity_id_rename_keeps_listening(hass: HomeAssistant) -> None:
    """Renaming the entity keeps the bus listener working."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Home",
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi"},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "event", DOMAIN, f"{entry.entry_id}_{LATEST_PRAYER_TIME}"
    )
    assert entity_id is not None
    registry.async_update_entity(entity_id, new_entity_id="event.renamed_prayer")
    await hass.async_block_till_done()
    assert hass.states.get(entity_id) is None

    device_id = entry.runtime_data.coordinator.device_id
    hass.bus.async_fire(
        MAWAQEET_EVENT,
        {
            "device_id": device_id,
            "type": PRAYER_TIME_TRIGGER,
            "prayer": str(PrayerTime.ASR),
        },
    )
    await hass.async_block_till_done()

    state = hass.states.get("event.renamed_prayer")
    assert state is not None
    assert state.attributes.get("event_type") == str(PrayerTime.ASR)
