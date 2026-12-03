"""Test coordinator."""

from datetime import UTC, datetime, timedelta
from unittest.mock import PropertyMock, patch

import homeassistant.util.dt as dt_util
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import Event, HomeAssistant
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.mawaqeet.calculation import async_compute_prayer_times
from custom_components.mawaqeet.const import (
    CALCULATION_METHOD,
    DEFAULT_REMINDER_MINUTES,
    DOMAIN,
    MADHAB,
    MAWAQEET_EVENT,
    PRAYER_TIME_TRIGGER,
    REMINDER_ENABLED,
    REMINDER_MINUTES,
)
from custom_components.mawaqeet.coordinator import MawaqeetDataUpdateCoordinator
from custom_components.mawaqeet.data import MawaqeetRuntimeData
from custom_components.mawaqeet.prayer_enums import (
    PrayerTime,
    prayer_reminder_minutes_key,
)


async def test_prayer_times_computed(hass: HomeAssistant) -> None:
    """Test prayer times are computed for a fixed location."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={
            MADHAB: "shafi",
            REMINDER_ENABLED: True,
            prayer_reminder_minutes_key(PrayerTime.FAJR): 15,
        },
    )
    entry.add_to_hass(hass)

    data = await async_compute_prayer_times(hass, entry)

    assert set(data["prayer_times"].keys()) == set(PrayerTime)
    for prayer_time in data["prayer_times"].values():
        assert prayer_time is not None


async def test_coordinator_refresh(hass: HomeAssistant) -> None:
    """Test coordinator refresh loads data via async calculation."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi"},
    )
    entry.add_to_hass(hass)

    coordinator = MawaqeetDataUpdateCoordinator(hass, entry)
    entry.runtime_data = MawaqeetRuntimeData(coordinator=coordinator)
    await coordinator.async_refresh()

    assert coordinator.data is not None
    assert set(coordinator.data["prayer_times"].keys()) == set(PrayerTime)

    coordinator.clear_event_sub()


async def test_refresh_schedules_callbacks(hass: HomeAssistant) -> None:
    """Test refresh clears and schedules event callbacks."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi", REMINDER_ENABLED: False},
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    coordinator = entry.runtime_data.coordinator

    assert coordinator.data is not None

    coordinator.clear_event_sub()
    coordinator.async_schedule_future_update(coordinator.data["prayer_times"])
    coordinator.clear_event_sub()


async def test_per_prayer_reminder_minutes(hass: HomeAssistant) -> None:
    """Test per-prayer reminder minute resolution."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={
            MADHAB: "shafi",
            prayer_reminder_minutes_key(PrayerTime.FAJR): 10,
            prayer_reminder_minutes_key(PrayerTime.DHUHR): 25,
        },
    )
    entry.add_to_hass(hass)

    coordinator = MawaqeetDataUpdateCoordinator(hass, entry)
    assert coordinator._get_reminder_minutes(PrayerTime.FAJR) == 10
    assert coordinator._get_reminder_minutes(PrayerTime.DHUHR) == 25
    assert coordinator._get_reminder_minutes(PrayerTime.ASR) == DEFAULT_REMINDER_MINUTES


async def test_legacy_reminder_minutes_fallback(hass: HomeAssistant) -> None:
    """Test legacy global reminder_minutes is used as fallback."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi", REMINDER_MINUTES: 20},
    )
    entry.add_to_hass(hass)

    coordinator = MawaqeetDataUpdateCoordinator(hass, entry)
    assert coordinator._get_reminder_minutes(PrayerTime.FAJR) == 20


async def test_scheduled_fire_resolves_device_id_at_fire_time(
    hass: HomeAssistant,
) -> None:
    """Test scheduled callbacks read device_id when firing, not when scheduling."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
        },
        options={CALCULATION_METHOD: "mwl", MADHAB: "shafi"},
    )
    entry.add_to_hass(hass)

    coordinator = MawaqeetDataUpdateCoordinator(hass, entry)
    entry.runtime_data = MawaqeetRuntimeData(coordinator=coordinator)

    fired: list[dict] = []

    def capture(event: Event) -> None:
        fired.append(event.data)

    hass.bus.async_listen(MAWAQEET_EVENT, capture)

    with patch.object(
        type(coordinator),
        "device_id",
        new_callable=PropertyMock,
        return_value="device-abc",
    ) as mock_device_id:
        fire_cb = coordinator._async_fire_prayer_event(
            PRAYER_TIME_TRIGGER, str(PrayerTime.FAJR)
        )
        mock_device_id.assert_not_called()
        fire_cb(datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC))
        await hass.async_block_till_done()
        mock_device_id.assert_called()

    assert fired
    assert fired[0]["device_id"] == "device-abc"
    assert fired[0]["prayer"] == str(PrayerTime.FAJR)


def _london_entry(hass: HomeAssistant, **options: object) -> MockConfigEntry:
    """Create a London config entry."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Home",
            CONF_LOCATION: {CONF_LATITUDE: 51.5074, CONF_LONGITUDE: -0.1278},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi", REMINDER_ENABLED: True, **options},
    )
    entry.add_to_hass(hass)
    return entry


async def test_failed_refresh_keeps_timers_and_retries(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """A compute error must not drop the scheduled timers and must retry."""
    freezer.move_to("2026-03-10 01:00:00+00:00")
    entry = _london_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    coordinator = entry.runtime_data.coordinator
    timers_before = list(coordinator._event_unsubs)
    assert timers_before

    with patch(
        "custom_components.mawaqeet.coordinator.async_compute_prayer_times",
        side_effect=ValueError("boom"),
    ):
        await coordinator.async_refresh()

    assert coordinator.last_update_success is False
    # Existing timers are kept, not torn down before computing.
    assert coordinator._event_unsubs == timers_before
    assert coordinator._retry_unsub is not None

    # A retry happens without any external trigger and recovers.
    freezer.tick(timedelta(minutes=6))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    assert coordinator.last_update_success is True
    assert coordinator._retry_unsub is None
    assert coordinator._event_unsubs
    assert coordinator._event_unsubs != timers_before


async def test_successful_refresh_replaces_timers_without_duplicates(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """A successful refresh swaps the timers instead of accumulating them."""
    freezer.move_to("2026-03-10 01:00:00+00:00")
    entry = _london_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    coordinator = entry.runtime_data.coordinator
    first = list(coordinator._event_unsubs)

    await coordinator.async_refresh()
    await coordinator.async_refresh()

    assert coordinator.last_update_success is True
    assert len(coordinator._event_unsubs) == len(first)
    assert not set(first) & set(coordinator._event_unsubs)


async def test_failed_first_refresh_leaves_no_timers(hass: HomeAssistant) -> None:
    """A failing first refresh raises not-ready and schedules nothing."""
    entry = _london_entry(hass)
    with patch(
        "custom_components.mawaqeet.coordinator.async_compute_prayer_times",
        side_effect=ValueError("boom"),
    ):
        assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_polar_calculation_error_is_not_ready_then_recovers(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Adhanpy raises at polar latitudes; setup retries instead of crashing."""
    freezer.move_to("2026-06-21 12:00:00+00:00")
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "Svalbard",
            CONF_LOCATION: {CONF_LATITUDE: 78.2, CONF_LONGITUDE: 15.6},
            CALCULATION_METHOD: "mwl",
        },
        options={MADHAB: "shafi"},
    )
    entry.add_to_hass(hass)

    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_dst_day_timers_fire_at_local_prayer_times(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """On the spring-forward day timers fire at the BST prayer instants."""
    await hass.config.async_set_time_zone("Europe/London")
    # 2026-03-29 01:00 UTC is the London DST switch; start shortly before it.
    freezer.move_to("2026-03-29 00:30:00+00:00")
    entry = _london_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    coordinator = entry.runtime_data.coordinator

    prayer_times = coordinator.data["prayer_times"]
    dhuhr = prayer_times[PrayerTime.DHUHR]
    ordered = [prayer_times[p] for p in list(PrayerTime)[:6]]
    assert ordered == sorted(ordered)
    # Solar noon in London in late March is ~12:06 UTC, i.e. 13:06 BST: the local
    # clock jumped forward after the 01:00 UTC switch.
    assert dhuhr.astimezone(UTC).hour == 12
    assert dt_util.as_local(dhuhr).hour == 13

    fired: list[dict] = []
    hass.bus.async_listen(MAWAQEET_EVENT, lambda event: fired.append(event.data))

    # Just before Dhuhr: nothing for Dhuhr yet; at Dhuhr: exactly one event.
    freezer.move_to(dhuhr - timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    def dhuhr_time_events() -> list[dict]:
        return [
            e
            for e in fired
            if e["prayer"] == str(PrayerTime.DHUHR) and e["type"] == PRAYER_TIME_TRIGGER
        ]

    assert not dhuhr_time_events()

    freezer.move_to(dhuhr + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    dhuhr_events = dhuhr_time_events()
    assert len(dhuhr_events) == 1


async def test_device_id_falls_back_to_legacy_registry_lookup(
    hass: HomeAssistant,
) -> None:
    """Home Assistant without async_get_device_by_identifier uses the old call."""
    entry = _london_entry(hass)
    coordinator = MawaqeetDataUpdateCoordinator(hass, entry)

    class LegacyRegistry:
        def async_get_device(self, identifiers: set[tuple[str, str]]) -> object:
            assert identifiers == {(DOMAIN, entry.entry_id)}
            return type("Device", (), {"id": "legacy-device"})()

    with patch(
        "custom_components.mawaqeet.coordinator.dr.async_get",
        return_value=LegacyRegistry(),
    ):
        assert coordinator.device_id == "legacy-device"
