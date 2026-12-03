# Mawaqeet

<!-- ha-marketplace:exclude-start -->
[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)

[![Community Forum][forum-shield]][forum]

[![Open your Home Assistant instance and open a repository in the Marketplace.][hacs-badge]][hacs]
<!-- ha-marketplace:exclude-end -->

The Mawaqeet integration provides Islamic prayer times (Fajr, Shuruq, Dhuhr, Asr, Maghrib, Ishaa, Midnight and Last Third) for a location you choose. Times are calculated locally in Home Assistant with the [adhanpy](https://pypi.org/project/adhanpy/) library, so no cloud service or account is needed. The integration also fires events at each prayer time and, optionally, shortly before it, and it includes its own dashboard card.

A typical use is to play the adhan on your speakers at prayer time with one of the included blueprints.

<!-- ha-marketplace:exclude-start -->
## Installation

Mawaqeet is installed from the Home Assistant Marketplace. The Marketplace is built into Home Assistant 2026.11 and later. No separate card install is needed: the dashboard card is bundled with the integration.

### Marketplace (Home Assistant 2026.11 or newer)

1. Select this button: [![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=oraad&repository=ha-mawaqeet&category=integration)
   Or go to **Settings** > **Marketplace**. If Mawaqeet is not listed, add `oraad/ha-mawaqeet` as a repository with category **Integration**.
2. Install **Mawaqeet**.
3. Restart Home Assistant if it asks you to.
4. Continue with [Configuration](#configuration).

### HACS (Home Assistant older than 2026.11)

1. Install [HACS](https://hacs.xyz/) if you do not have it yet. Home Assistant 2026.11 and later block the HACS custom integration and use the Marketplace instead.
2. Select the badge at the top of this page, or add `https://github.com/oraad/ha-mawaqeet` in HACS as a [custom repository](https://hacs.xyz/docs/faq/custom_repositories/) with type **Integration**.
3. Install **Mawaqeet** and restart Home Assistant.
4. Continue with [Configuration](#configuration).

### Manual

1. Download `mawaqeet.zip` from the [latest release](https://github.com/oraad/ha-mawaqeet/releases/latest).
2. Unpack it into `config/custom_components/mawaqeet/` (create the folder if needed).
3. Restart Home Assistant.
4. Continue with [Configuration](#configuration).
<!-- ha-marketplace:exclude-end -->

## Supported devices

Mawaqeet has no hardware. Each configured **location** (a map position) becomes one device with its own sensors and events. Prayer times can be calculated for any location on the map, with these calculation methods:

- Muslim World League
- Egyptian
- Karachi
- Umm Al-Qura
- Dubai
- Moon Sighting Committee
- Islamic Society of North America
- Kuwait
- Qatar
- Singapore
- Union of Islamic Organisations of France
- Custom (your own Fajr and Ishaa angles or Ishaa interval)

You can choose the Shafi or Hanafi madhab for Asr. For high latitudes you can choose Middle of the Night, Seventh of the Night or Twilight Angle.

## Unsupported

- Timetables published by a specific mosque. Times are calculated from the coordinates and method, so they can differ from a local timetable.
- A cloud API. There is none; everything is calculated locally.

## Prerequisites

- Home Assistant **2026.3.2** or newer.
- The `frontend`, `http` and `lovelace` integrations, which Home Assistant loads by default.
- Your location. You pick it on a map during setup.

## Configuration

Add the integration with this button:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=mawaqeet)

Or add it manually: go to **Settings** > **Devices & services** > **Add integration** and search for **Mawaqeet**.

The setup form has these steps. The integration is available in English and Arabic, following your Home Assistant profile language.

**Set up Mawaqeet**

- **Name**: Label for this location in Home Assistant.
- **Location**: Map position used to calculate prayer times. Each map position can be added only once.

**Calculation method**

- **Calculation Method**: Preset angles and rules for your region. A live preview of today's prayer times updates as you change it.

**Prayer adjustments**

- **Madhab**: Affects Asr calculation (Shafi or Hanafi).
- **Fajr Angle**, **Ishaa Angle**, **Ishaa Interval**: Only for the Custom calculation method.
- **High Latitude Rule**: How Fajr and Ishaa are adjusted near the poles.
- **Fajr Offset**, **Shuruq Offset**, **Dhuhr Offset**, **Asr Offset**, **Maghrib Offset**, **Ishaa Offset**: Minutes added to or subtracted from each calculated time during setup.
- **Prayer reminders**: Fire reminder events before each prayer.
- **Fajr reminder (minutes before)** and the same field for Shuruq, Dhuhr, Asr, Maghrib and Ishaa: Minutes before the prayer to fire the reminder event (default 15). On Home Assistant 2026.11 and newer these fields are hidden until **Prayer reminders** is enabled; on older versions they are always shown.

The preview updates as you change the method, madhab or offsets. Reminder settings do not change the preview.

### Reconfigure

To change the name or the location without removing the integration, open the integration, select the three dots next to the location and choose **Reconfigure**. The device and config entry title are renamed to match the new name. To change the calculation method, use the options below.

## Configuration options

After setup, select **Configure** on the integration entry to change the calculation method and the prayer adjustments. The options are the same as in the setup form, including **Prayer reminders** and the per-prayer reminder minutes (reminders cover Fajr through Ishaa, including Shuruq). Saving options, or finishing reconfigure, reloads the integration so the new times and reminders apply immediately.

## Supported functionality

### Sensors

**Prayer time sensors**

- **Description**: Timestamp of the next occurrence of each prayer: Fajr, Shuruq, Dhuhr, Asr, Maghrib, Ishaa, Midnight and Last Third.
- **Available for**: Every location.
- **Remarks**: **Midnight** and **Last Third** are disabled by default. Enable them in the entity settings if you need them.

**Calculation Method, Madhab/School, High Latitude Rule**

- **Description**: Diagnostic sensors that show the settings used for the calculation.
- **Available for**: Every location.

**Night Length (Shuruq), Night Duration (Fajr)**

- **Description**: Diagnostic duration sensors for the length of the night.
- **Available for**: Every location.
- **Remarks**: Disabled by default.

### Events

**Latest Prayer Time**

- **Description**: Fires when a prayer time is reached. The event type is the prayer (fajr, shuruq, dhuhr, asr, maghrib, ishaa, midnight or last_third).
- **Available for**: Every location.

**Latest Prayer Reminder**

- **Description**: Fires before a prayer, by the minutes you set for that prayer.
- **Available for**: Every location, when **Prayer reminders** is enabled (it is enabled by default).
- **Remarks**: Event types are limited to fajr, shuruq, dhuhr, asr, maghrib and ishaa. There are no reminders for Midnight or Last Third.

Both events are also available as device triggers (prayer time and prayer reminder) in the automation editor.

## Actions

### Action `mawaqeet.trigger_event`

Fires a prayer time or reminder event immediately. Use it to test automations without waiting for the schedule.

- **Mawaqeet entry** (`config_entry`): The Mawaqeet location to fire the event for.
- **Trigger type** (`trigger_type`): `prayer_time` or `prayer_reminder`.
- **Prayer** (`prayer`): `fajr`, `shuruq`, `dhuhr`, `asr`, `maghrib`, `ishaa`, `midnight` or `last_third`. Reminders accept only `fajr` through `ishaa` (including `shuruq`); `midnight` and `last_third` are rejected with an error.

Example in **Developer tools** > **Actions**:

```yaml
action: mawaqeet.trigger_event
data:
  config_entry: YOUR_CONFIG_ENTRY_ID
  trigger_type: prayer_time
  prayer: fajr
```

## Examples

### Blueprints

Five automation blueprints ship with this repository. Use the **Import** badges to open the blueprint import dialog on your Home Assistant instance, or import manually from **Settings** > **Automations & scenes** > **Blueprints**.

| Blueprint | Use when | Import |
| --- | --- | --- |
| [Adhan (Home Assistant)](https://github.com/oraad/ha-mawaqeet/blob/main/blueprints/adhan_home_assistant.yaml) | Play adhan on prayer time via Sonos, Cast, and other `media_player` entities (not Music Assistant) | [![Import blueprint][import-adhan-ha-badge]][import-adhan-ha] |
| [Adhan (Music Assistant)](https://github.com/oraad/ha-mawaqeet/blob/main/blueprints/adhan_music_assistant.yaml) | Play adhan via `media_player` entities from the [Music Assistant](https://www.home-assistant.io/integrations/music_assistant/) integration | [![Import blueprint][import-adhan-ma-badge]][import-adhan-ma] |
| [Fajr wake-up](https://github.com/oraad/ha-mawaqeet/blob/main/blueprints/fajr_wakeup.yaml) | Gradually turn on lights (and optional tone) at Fajr or the Mawaqeet Fajr reminder; use adhan blueprints for full adhan | [![Import blueprint][import-fajr-wakeup-badge]][import-fajr-wakeup] |
| [Prayer reminder notification](https://github.com/oraad/ha-mawaqeet/blob/main/blueprints/prayer_reminder_notify.yaml) | Send a notification or TTS when a Mawaqeet prayer reminder fires | [![Import blueprint][import-prayer-reminder-badge]][import-prayer-reminder] |
| [Prayer time lighting](https://github.com/oraad/ha-mawaqeet/blob/main/blueprints/prayer_time_lights.yaml) | Control lights or scenes when a Mawaqeet prayer time occurs | [![Import blueprint][import-prayer-lights-badge]][import-prayer-lights] |

### Blueprint options (both adhan blueprints)

| Input | Description |
| --- | --- |
| Location | Mawaqeet device (prayer time trigger) |
| Playback mode | **Media playback** (normal play) or **Announcement** (duck/pause other audio where supported) |
| Enable per prayer | Toggle Fajr, Dhuhr, Asr, Maghrib, Ishaa |
| Fajr media player(s) | One or more `media_player` entities for Fajr (HA: not MA; MA: MA players only) |
| Other prayers media player(s) | One or more `media_player` entities for Dhuhr–Ishaa |
| Fajr adhan audio (playback) | Audio file for Fajr in media playback mode |
| Other prayers adhan audio (playback) | Audio for Dhuhr–Ishaa in media playback mode |
| Fajr adhan audio (announcement) | Audio for Fajr in announcement mode (can differ from playback) |
| Other prayers adhan audio (announcement) | Audio for Dhuhr–Ishaa in announcement mode |
| Announcement volume (Fajr / other) | Music Assistant blueprint only: optional 0–100 |

**Fajr vs other prayers:** Pick separate players and audio files for Fajr and for the rest of the day. Select **multiple** `media_player` entities per window to play adhan on all speakers at once (one action targets every selected player). Use different announcement vs playback clips if you want a short announce at Fajr and full adhan elsewhere.

**Optional fields:** After re-importing, you only need to fill media and players for your chosen **playback mode**. The other mode’s audio fields can stay at their defaults (empty). Player lists default to empty until you add speakers.

**Home Assistant blueprint:** Uses `media_player.play_media`. Announcement mode sets `announce: true` (works best on Sonos and similar players). Do not select `media_player.ma_*` entities — use the Music Assistant blueprint for those.

**Music Assistant blueprint:** Uses `music_assistant.play_media` and `music_assistant.play_announcement`. Player selectors list only Music Assistant players. For announcements, local files under `/config/www/` (`http://<your-ha>/local/...`) or `http(s)` URLs work reliably; other paths are resolved via `media_source.resolve_media`.

**Migration from older adhan blueprints:** Re-import the Home Assistant or Music Assistant blueprint (badges above), then edit or recreate your automation. Map each former single player to the new multi-select **media player(s)** fields (one entry per speaker). If you see *Message malformed* about `repeat.parallel`, you are on an older Music Assistant blueprint — re-import fixes it.

Example (Music Assistant, Fajr announcement):

```yaml
action: music_assistant.play_announcement
target:
  entity_id: media_player.ma_kitchen
data:
  url: http://homeassistant.local:8123/local/adhan/fajr.mp3
  announce_volume: 40
```

## Dashboard card

The integration bundles a dashboard card, **Mawaqeet Prayer**. It is part of this integration: you do not install a separate card or add a second repository. The card is bound to a Mawaqeet location device and finds that device's prayer sensors by itself, so there is no entity list to maintain.

When the integration loads, it registers the card resource automatically (dashboards in storage mode). Refresh your browser, then add the card from the card picker. When you open an entity of this integration, the card picker also suggests the card on Home Assistant 2026.6 and newer. The module is served at `/mawaqeet/mawaqeet-prayer-card.js`. The card uses your Home Assistant profile time zone setting (browser local time or server time zone).

Add the card in the dashboard UI (**Mawaqeet Prayer**) or in YAML:

```yaml
type: custom:mawaqeet-prayer-card
device: DEVICE_ID_FROM_SETTINGS
layout: next
show_shuruq: false
show_midnight: false
show_last_third: false
# Optional per-prayer icon overrides (MDI). Omit a key to use the default.
# icons:
#   fajr: mdi:weather-sunset-up
#   midnight: mdi:clock-time-twelve
```

Pick the device under **Settings → Devices & services → Mawaqeet →** your location. Each config entry is one device.

**YAML-only Lovelace** cannot be updated from the UI; add the resource manually under `lovelace.resources`:

```yaml
lovelace:
  resources:
    - url: /mawaqeet/mawaqeet-prayer-card.js
      type: module
```

Set the card appearance with the `layout` option:

| `layout` | Description |
| --- | --- |
| `next` | Next prayer name, countdown, and following prayer |
| `horizontal` | Compact row of all prayers (highlights next) |
| `vertical` | Full list with optional relative times |
| `combined` | Next prayer hero + horizontal strip |
| `timeline` | Day timeline from Fajr to Ishaa |
| `agenda` | “Earlier today” and “Upcoming” sections |

By default the card shows the five daily prayers (Fajr, Dhuhr, Asr, Maghrib, Ishaa). Optional toggles in the card editor:

| Option | Adds |
| --- | --- |
| **Show Shuruq** | Sunrise (between Fajr and Dhuhr) |
| **Show Midnight** | Islamic midnight (after Ishaa) |
| **Show Last Third** | Last third of the night (after Midnight) |

Use **Custom prayer icons** in the editor (or the `icons` map in YAML) to override MDI icons per time. Leave a field empty to keep the built-in default.

## Data updates

Prayer times are calculated locally (no cloud API). The integration refreshes at each prayer boundary and schedules the next update, so entities stay in sync without constant polling. If a calculation fails, the existing prayer and reminder timers stay in place and the integration retries every 5 minutes. Changing options or reconfiguring reloads the entry and rebuilds the timers.

## Known limitations

- Prayer times are calculated from coordinates and method settings; there is no link to a specific mosque timetable.
- Only one config entry per map position is allowed.
- **Midnight**, **Last Third** and the night duration sensors are disabled by default.
- Reminder events cover Fajr through Ishaa, including Shuruq (not Midnight or Last Third).
- YAML-mode dashboards need the card resource added by hand (see Troubleshooting).

## Troubleshooting

Check first that the integration shows as loaded under **Settings** > **Devices & services** and that you have restarted Home Assistant after installing.

<details>
<summary>Times differ from the local mosque</summary>

**Symptom**

The prayer times are a few minutes off from the timetable you follow.

**Description**

Times are calculated from your location and settings, not copied from a mosque.

**Resolution**

Check the calculation method, the madhab (affects Asr) and the per-prayer offsets under **Configure**.

</details>

<details>
<summary>Odd Fajr or Ishaa times at high latitudes</summary>

**Symptom**

Fajr or Ishaa look wrong, or the calculation fails, in summer or near the poles.

**Description**

The twilight angles may never be reached at your latitude.

**Resolution**

Set the **High Latitude Rule** under **Configure** > prayer adjustments.

</details>

<details>
<summary>Reminders do not fire</summary>

**Symptom**

The Latest Prayer Reminder event does not fire.

**Description**

Reminders need to be enabled, and the automation must listen to the reminder event.

**Resolution**

Turn on **Prayer reminders** under **Configure**, check the minutes for that prayer, and make sure the automation uses the reminder event. Midnight and Last Third have no reminders.

</details>

<details>
<summary>This location is already configured</summary>

**Symptom**

Adding a location is rejected with "This location is already configured".

**Description**

Only one entry per map position is allowed.

**Resolution**

Reconfigure or remove the existing entry, or choose a different map position.

</details>

<details>
<summary>Mawaqeet Prayer is not in the Add card list</summary>

**Symptom**

The card is missing from the card picker.

**Description**

The card resource is not loaded in your browser or not registered.

**Resolution**

Reload the integration, check **Settings** > **Dashboards** > **Resources** for `/mawaqeet/mawaqeet-prayer-card.js`, then refresh the dashboard. On YAML-mode dashboards the resource cannot be added automatically; add it yourself:

```yaml
lovelace:
  resources:
    - url: /mawaqeet/mawaqeet-prayer-card.js
      type: module
```

</details>

<details>
<summary>Custom element doesn't exist: mawaqeet-prayer-card / card type unknown</summary>

**Symptom**

The dashboard shows an unknown card type error.

**Description**

The Lovelace resource is missing.

**Resolution**

Make sure the resource exists (it is added automatically when the integration loads), restart Home Assistant and refresh the browser.

</details>

<details>
<summary>/mawaqeet/mawaqeet-prayer-card.js returns 404</summary>

**Symptom**

The card file cannot be loaded.

**Description**

The integration files are incomplete.

**Resolution**

Reinstall the integration (the `www/` folder must be present) and restart Home Assistant.

</details>

<details>
<summary>No prayer times found / wrong location on the card</summary>

**Symptom**

The card shows no prayer times, or the times of another location.

**Description**

The card is bound to one device, and each location is its own device.

**Resolution**

Select the correct Mawaqeet device in the card, and confirm the integration is loaded. Add one card per location.

</details>

## Removing the integration

1. Go to **Settings** > **Devices & services**, open **Mawaqeet**, and delete each configured location.
2. Restart Home Assistant.
3. To remove the files, remove the integration in the Marketplace (or HACS on older versions), or delete `config/custom_components/mawaqeet/` if you installed it manually, then restart.

<!-- ha-marketplace:exclude-start -->
## Rebuild the card

Requires **Node.js 24 LTS** (see `.nvmrc`). CI runs the same steps in the [Frontend workflow](.github/workflows/frontend.yml).

```bash
cd custom_components/mawaqeet/frontend && npm ci && npm run test && npm run build
# or: python scripts/build_frontend.py  (requires npm on PATH)
```

Output: `custom_components/mawaqeet/www/mawaqeet-prayer-card.js`

## Brand assets

Icons and logos are bundled under `custom_components/mawaqeet/brand/` (light and dark variants) for Home Assistant 2026.3+. To regenerate them after design changes:

```bash
python scripts/generate_brand.py
```

## Development

This integration targets the Home Assistant [integration quality scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/) at **Gold** (Silver test coverage in CI; Platinum deferred).

```bash
scripts/setup
scripts/develop
```

Run linting:

```bash
scripts/lint
```

On Windows, prefer Docker for pytest (host HA installs often fail):

```bash
docker run --rm -v "/c/Projects/HomeAssistant/ha-mawaqeet:/repo" -w /repo \
  -e PIP_DISABLE_PIP_VERSION_CHECK=1 -e PIP_PREFER_BINARY=1 \
  python:3.14-bookworm bash scripts/test
```

Rebuild the Lovelace card after frontend source changes: `python scripts/build_frontend.py`.

Maintainers publish GitHub Releases (HACS `mawaqeet.zip`) via the Cursor `/release` command after CI is green on `main`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## License

MIT — see [LICENSE](LICENSE).
<!-- ha-marketplace:exclude-end -->

[mawaqeet]: https://github.com/oraad/ha-mawaqeet
[commits-shield]: https://img.shields.io/github/commit-activity/y/oraad/ha-mawaqeet.svg?style=for-the-badge
[commits]: https://github.com/oraad/ha-mawaqeet/commits/main
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=for-the-badge
[forum]: https://community.home-assistant.io/
[license-shield]: https://img.shields.io/github/license/oraad/ha-mawaqeet.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/oraad/ha-mawaqeet.svg?style=for-the-badge
[releases]: https://github.com/oraad/ha-mawaqeet/releases
[hacs-badge]: https://my.home-assistant.io/badges/hacs_repository.svg
[hacs]: https://my.home-assistant.io/redirect/hacs_repository/?owner=oraad&repository=ha-mawaqeet&category=integration
[import-adhan-ha-badge]: https://my.home-assistant.io/badges/blueprint_import.svg
[import-adhan-ha]: https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Foraad%2Fha-mawaqeet%2Fblob%2Fmain%2Fblueprints%2Fadhan_home_assistant.yaml
[import-adhan-ma-badge]: https://my.home-assistant.io/badges/blueprint_import.svg
[import-adhan-ma]: https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Foraad%2Fha-mawaqeet%2Fblob%2Fmain%2Fblueprints%2Fadhan_music_assistant.yaml
[import-fajr-wakeup-badge]: https://my.home-assistant.io/badges/blueprint_import.svg
[import-fajr-wakeup]: https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Foraad%2Fha-mawaqeet%2Fblob%2Fmain%2Fblueprints%2Ffajr_wakeup.yaml
[import-prayer-reminder-badge]: https://my.home-assistant.io/badges/blueprint_import.svg
[import-prayer-reminder]: https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Foraad%2Fha-mawaqeet%2Fblob%2Fmain%2Fblueprints%2Fprayer_reminder_notify.yaml
[import-prayer-lights-badge]: https://my.home-assistant.io/badges/blueprint_import.svg
[import-prayer-lights]: https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Foraad%2Fha-mawaqeet%2Fblob%2Fmain%2Fblueprints%2Fprayer_time_lights.yaml
