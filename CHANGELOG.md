# Changelog

<!-- markdownlint-disable MD024 -->

All notable changes to the ActronAir Neo Home Assistant integration will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2026.12.1] - 2026-12-28

### Fixed

- Development: HA Next now installs each channel's runtime and test dependencies with Home Assistant's bundled `package_constraints.txt` so floating transitive packages (such as `habluetooth` 10.x on Home Assistant 2026.12.3) stay aligned with the channel's tested pins (#275).
- Replaced the deprecated `homeassistant.components.cover.ATTR_POSITION` constant with `CoverServiceArgument.POSITION` for Home Assistant 2027.1+ readiness (#266, #270, #272).
- Migrated options handling to `OptionsFlowWithReload` and removed the redundant config entry update listener so reauth and reconfigure reloads no longer trigger Home Assistant 2026.6+ deprecation warnings and token refreshes no longer invoke a listener (#272).

### Changed

- **Requires Home Assistant 2026.12.0 or later** (`hacs.json` minimum version updated).
- Added Marketplace `categories` (`climate.heat_pumps_air_conditioning`) and `connectivity` (`cloud`) metadata to `manifest.json` (#272).
- Standardized `StaticPathConfig` import in `frontend.py` to `homeassistant.components.http` (#272).
- Development: moved `aiofiles` out of `[project.dependencies]` to the `dev` extra and updated `homeassistant` and `pytest-homeassistant` pins to `2026.12.3` from PyPI (#272).

## [2026.12.0] - 2026-12-03

### Fixed

- Neo realtime MQTT push no longer enters a ~1 Hz reconnect and `getAll` storm when multiple Home Assistant instances (such as production and a dev/beta instance) monitor the same ActronAir Neo system (#256, #257). Each session now uses a unique per-session `client_id` with `clean_session=True`, reconnect backoff only resets after a session remains connected for 30 seconds, `getAll` full-status requests are rate-limited to once every 60 seconds, and NUL-corrupted (`\x00`) `mwc/full-status` payloads are dropped cleanly at `DEBUG` instead of spamming JSON decode warnings.

### Changed

- Marked GitHub-only `README.md` sections (badges, install/download verification instructions, contribute, and license) with Home Assistant 2026.12 `ha-marketplace:exclude-start` / `ha-marketplace:exclude-end` comments so the Marketplace displays only setup, entities, dashboard cards, and troubleshooting.

## [2026.11.2] - 2026-11-10

### Added

- Add a Scheduler switch and a switch for each schedule on supported Neo
  controllers. The Scheduler switch pauses active schedules and restores
  the saved selection through indexed event commands. Live tests confirmed
  individual schedule writes and MQTT state updates (#236).

### Fixed

- Neo MQTT `getAll` requests now honor the cloud's `OptOutOfLogging` preference.
  A missing or malformed flag opts out of logging (#241).

- Que (NX Gen) systems again treat a zero `NV_Limits` signed variance as a real limit that holds that side of the zone at the master setpoint, as in 2026.10.0 and in the upstream library. Since 2026.10.1 (#174) a zero was read as "no limit" on every platform, so such a zone could be set as far as the system limit. Neo systems, which publish these keys as an unused `0.0`, keep the 2026.10.1 fall-through to the zone variance (#238).

## [2026.11.1] - 2026-11-05

This release replaces 2026.11.0, which was withdrawn because it was built before the changes below were complete. Release tag names cannot be reused, so the version moves to 2026.11.1.

### Added

- Three bundled, Neo-inspired dashboard cards for system climate controls, zones and system insights. The cards use theme-aware layouts, visual configuration, keyboard-accessible controls and capability-based discovery through a read-only, permission-checked websocket command. Entity IDs, unique IDs and state attributes stay unchanged. Zone airflow setpoints and reported damper position are distinguished; compressor energy is labelled as estimated (#211).

- Deprecation checks fail CI for Python warnings and Home Assistant deprecation logs attributed to this integration. Weekly HA Next checks the newest PyPI release (including betas) and Core `dev`, with one tracked issue per failing channel. A weekly developer-blog watcher files deduplicated enhancement issues when change announcements name identifiers used by the integration (#210).

### Fixed

- Development: HA Next no longer fails when GitHub rate-limits its runners. The resolver reads Home Assistant source files through the authenticated GitHub API, retries rate limits and server errors briefly, and reports the cause when resolution still fails (#231).
- A system status request no longer hangs when another, identical request it was waiting on is cancelled, for example while the integration reloads. The waiting request now fetches the status itself (#227).

### Changed

- **Requires Home Assistant 2026.11.0 or later.** Climate entities use Home Assistant 2026.11's native temperature properties directly; the Home Assistant 2026.10 compatibility aliases are removed. HACS keeps users on older Home Assistant versions on the previous release.

- Renaming an entity ID now updates the entity in place, as Home Assistant 2026.11 supports, instead of removing and re-adding it. Setup, unload and migration follow Home Assistant 2026.11's conventions: they return nothing, an unsupported newer configuration version shows a translated error, and unloading uses `async_unload_platforms_or_raise`. The reauth and reconfigure success messages now come from Home Assistant's shared translations (#232).

- Development: every integration module is now included in coverage, and the suite meets Home Assistant's `test-coverage` quality-scale rule (every module above 95%; 99.2% lines overall). CI fails below 95% combined line and branch coverage. Config-flow tests cover every step, error and abort path through the flow manager (#225).

- Repair issues belong to their config entry. Each ActronAir Neo entry gets its own "Device offline", "Sensor unavailable" and "API authentication failed" issues instead of sharing one, so one system no longer clears or overwrites another's. Issues are refreshed with Home Assistant 2026.11's issue-registry refresh, which keeps issues you ignored ignored, and Home Assistant removes them when the entry is deleted. Issues created by earlier versions are cleaned up once (#216).

- Development: tests use Home Assistant's official `pytest-homeassistant` plugin instead of the retiring `pytest-homeassistant-custom-component`, which has no Home Assistant 2026.11 release. The dev lock pins Home Assistant 2026.11.0 and installs the plugin from the Core commit tagged 2026.11.0, because its PyPI upload failed (home-assistant/core#190470); switch to an exact PyPI pin once it is published. Bootstrap now runs a locked sync. `pydantic` is declared explicitly, as the manifest requires, rather than arriving through the old harness. HA Next finds the plugin per channel (PyPI release or Core tag), runs tests against Core `dev` with the in-tree plugin from the same commit, and reports the plugin source or the reason tests were skipped (#218).

- Climate entities expose native temperature properties. Entity categories use the canonical Home Assistant import. Local Hassfest validation supports the new `packages/hassfest` layout and refreshes Core `dev` on each run (#210).

- HACS and the Marketplace install the fixed-name `actronair_neo.zip` release asset, enabling asset download counts. Integration files are at the ZIP root; `SHA256SUMS` accompanies the reproducible archive. Releases separate attested builds from verified publication, publish through a draft, and verify release immutability. Selecting older releases without this asset can fail to download (#209).

## [2026.10.4] - 2026-10-27

### Fixed

- The Quiet Mode switch is now created whenever the unit reports a `QuietModeEnabled` setting, whether quiet mode is on or off. Some units use `QuietModeEnabled` for the on/off state, so the switch was missing when quiet mode was off at Home Assistant start-up or when the device was added (#199).
- Single-phase Inverter units that report compressor power in watts no longer have the ×100 scaling applied (#200). On these units Compressor Power read 100× too high (for example 297,500 W instead of 2,975 W) and Compressor Energy grew 100× too fast. The integration detects the format from the first raw `CompPower` reading above 100 (10 kW after ×100, more than a single-phase compressor can draw) and remembers it across restarts. Units that report at reduced scale (#133) are unchanged. Until the first reading above 100, readings are still scaled ×100, so a short period after updating can still be inflated. Supply Voltage is now scaled ×10 only when the raw value is 100 or lower, so a unit that reports about 230 VAC no longer shows about 2,300 VAC in the diagnostics attributes. The fix corrects new readings only: Compressor Energy totals and statistics recorded before it stay inflated, so affected users should correct them with Home Assistant's statistics tools (Developer tools → Statistics → adjust sum).
- Home Assistant no longer logs "Detected blocking call to listdir/read_text inside the event loop" for this integration at start-up. The MQTT client library is now imported when the integration loads, not when realtime push starts.

- Entity names now come from the translation strings. A hard-coded English name overrode them, so the translations were never used. Names now follow Home Assistant's sentence case, for example "Quiet Mode" becomes "Quiet mode" and "Zone Bedroom Humidity" becomes "Zone Bedroom humidity". Entity IDs, unique IDs and names you set yourself don't change.

### Changed

- **Requires Home Assistant 2026.10.0 or later.** Home Assistant 2026.10 replaced the voluptuous validation library with probatio, and the integration now uses probatio directly. HACS keeps users on older Home Assistant versions on 2026.10.3.
- Diagnostics downloads include an `electrical` block with the raw outdoor-unit power, voltage and current values, the normalised values and the detected compressor power format, to help confirm scaling reports.
- Repair flows use Home Assistant's `RepairsFlowResult` return type, and switch `async_turn_on`/`async_turn_off` accept `**kwargs` as `ToggleEntity` defines them.
- Development: the dev lock overrides Pillow to 13.0.0 (Home Assistant pins 12.3.0, which has open security advisories). Pyright settings moved from `pyrightconfig.json` to `pyproject.toml`. Pyright, mypy, ruff and pytest now report no errors or warnings.

## [2026.10.3] - 2026-10-21

### Changed

- Added brand assets

## [2026.10.2] - 2026-10-16

### Fixed

- Three-phase Advance outdoor units (`Family` containing `Three Phase`) no longer have the NTW-series ×100 compressor power and ×10 supply voltage scaling applied. They already report watts, so since 2026.9.0 Compressor Power read 100× too high and Compressor Energy grew 100× too fast (#189). Single-phase Inverter units are unchanged. The fix corrects new readings only: the Compressor Energy total and recorded statistics from 2026.9.0 onwards stay inflated, so affected users should correct them with Home Assistant's statistics tools (Developer tools → Statistics → adjust sum).

### Changed

- Dependabot also updates the dev container's base image (`.devcontainer/Dockerfile`).
- PR labeler (now the shared tinkerologie workflow) applies at most one type label: the title's Conventional Commit type decides (`feat` → `enhancement`, `fix` → `bug`, other types → neither), then the branch prefix, then a single ticked Type of Change box, then the linked issues. A contradicting type label added by automation is removed; one added by a person is kept. The label is re-evaluated when the title or description is edited, and a CHANGELOG.md-only change no longer adds `documentation`.
- Dependabot pull requests whose largest update is a patch or minor version merge automatically once the checks and commit statuses on their head commit have finished without a failure (a Codecov check that is still pending is not waited for; a Codecov failure blocks); majors, and pull requests with open review threads, stay for review.
- Release workflows hardened (least-privilege job permissions, no expressions in shell scripts, no persisted checkout credentials, no dependency caches); scheduled workflows run on Australia/Brisbane time. New CI workflow runs lint and tests on every pull request. Relicensed from MIT to the Apache License 2.0; NOTICE retains the MIT notice for earlier releases.
- Tinkerologie-Bot governance report updated to v1.4.3: an older run can no longer post a stale report after a newer run passed. Workflow formatting tidied.
- Repository standardised to the tinkerologie layout (STANDARDS.md in tinkerologie/.github): workflows renamed to the standard set (CI, Validate, Release, PR Governance, ...), every action pinned to a commit SHA, shared Dependabot, `.editorconfig`, `.gitattributes` and `CODEOWNERS` files, and organization-wide labels and community files.
- Tinkerologie-Bot's comment is now a readable "Pull request checklist": each problem is a numbered heading with plain-English guidance and its items listed underneath, and report updates for a pull request are serialised so an older run can never overwrite a newer one.
- Contribution governance: issues without a `bug` or `enhancement` label are labeled automatically when their type can be determined (issues labeled `question`, `duplicate`, `invalid`, `wontfix`, or `no-type` are skipped), so CodeRabbit can plan them. Pull requests that conflict with the default branch are labeled, and their authors are notified in a comment. Stale issues and pull requests are labeled after 14 days without activity and closed 30 days later. PR governance now re-validates a human-authored, non-draft PR when a bot such as CodeRabbit edits its description, instead of skipping the check and reporting a pass, only maintainers with write access may use `None` instead of linking an issue, and a link to an issue that does not exist now fails the check.
- Tinkerologie-Bot now posts one comment on pull requests that fail PR governance, listing every problem to fix, and updates it once they are fixed. PR governance runs from the default branch's workflow (`pull_request_target`), so a pull request cannot change its own check.

## [2026.10.1] - 2026-10-12

### Fixed

- **Zone Temperature Bounds With Zero `NV_Limits` Variances**: Zone `min_temp`/`max_temp` no longer collapse to the master setpoint when the `NV_Limits` `VarianceAboveMaster*`/`VarianceBelowMaster*` variances are `0.0`, as Neo controllers report them (#173). A zero variance now means "no constraint" for that side and falls through to `ZoneTemperatureSetpointVariance_oC`, then to the system limits. Explicit zone limits still take precedence.

## [2026.10.0] - 2026-10-08

### Added

- **Controller-Published Zone Setpoint Limits**: Parse `MinCoolSetpoint`, `MaxCoolSetpoint`, `MinHeatSetpoint`, and `MaxHeatSetpoint` published on `RemoteZoneInfo` by wall controllers.
- **Zone Temperature Bounds Resolution Hierarchy**: Implemented 3-step resolution order for zone climate entities:
  1. Zone's own published limits (`MinHeatSetpoint`/`MaxHeatSetpoint` in heat mode, `MinCoolSetpoint`/`MaxCoolSetpoint` otherwise).
  2. Master setpoint +/- `NV_Limits.UserSetpoint_oC` signed variances (`VarianceAboveMaster*`/`VarianceBelowMaster*`).
  3. Master setpoint +/- legacy `zone_temp_variance`.
     Always clamped to system min/max limits.
- **Outdoor Unit String Coercion for Identification Fields**: Coerce `SerialNumber`, `ModelNumber`, `Family`, and `SoftwareVersion` to string across Pydantic models and coordinator parsing, preventing validation failures when outdoor units return integer or null values (e.g., `"ModelNumber": 561` or numeric serials).
- **Que Realtime Broadcast & Flat Payload Support**: Support Que/NX-Gen broadcast payloads (`status-change-broadcast`, `full-status-broadcast`) and parse top-level flat deltas and bare state blocks.
- **Detailed JSON Parse Error Diagnostics**: Log offending fragment and position at warning level when incoming MQTT push payloads fail JSON parsing.

### Changed

- **Home Assistant 2026.10 Best Practices**:
  - Replaced legacy module-level `PERCENTAGE` constant with `UnitOfRatio.PERCENTAGE` across all ratio and percentage sensors (`ActronZoneDamperPositionSensor`, `ActronZoneHumiditySensor`, `ActronZoneBatterySensor`, `ActronPerformanceSensor`).

## [2026.9.0] - 2026-09-28

### Added

- **API & Protocol Enhancements**:
  - **MQTT `getAll` Full-Status Request on Connect**: Automatically publishes a `getAll` command to `<type>/<serial>/<user_id>/app/cmd` upon MQTT connect and reconnect, ensuring fresh full-system telemetry immediately when realtime push attaches.
  - **Authenticated MQTT Session & Account Email Discovery**: Added `get_account_email()` (`/api/v0/client/account`) and persistent MQTT `client_id` / `username` support.
  - **HAL `_links` Discovery**: Extracts and resolves `ac-status`, `commands`, and `rtc-details` hypermedia links per device from the systems endpoint.
  - **Dynamic `ModeSupport` & `UserSetpointLimits` (`NV_Limits`)**: Parses `MasterWCModel.ModeSupport` (`Cool`, `Heat`, `Fan`, `Auto`, `Dry`) and `NV_Limits.UserSetpoint_oC` (`setCool_Min`, `setCool_Max`, `setHeat_Min`, `setHeat_Max`, plus signed `VarianceAboveMaster*` / `VarianceBelowMaster*`) for accurate master and per-zone temperature bounds on Neo and Que/NX-Gen systems.
  - **Expanded `ZoneCapabilities` Hardware Flags**: Exposed `NV_VAV`, `NV_ITC`, `NV_ITD`, `NV_IHD`, and `NV_IAC` zone flags.
- **Energy Sensor State Restoration**: `ActronCompressorEnergySensor` now inherits from `RestoreSensor` and restores accumulated kWh across Home Assistant restarts.

### Fixed

- **Malformed Firmware JSON Escapes in Push Payloads**: Added `loads_repairing_escapes()` to repair invalid `\'` apostrophe escape sequences emitted by Actron firmware.
- **Push Event Path Un-flattening & `full-status-broadcast` Merging**:
  - Preserved `<serial>` peripheral keys without splitting on internal dots and padded boolean arrays (`EnabledZones[n]`) with `False` instead of `{}`.
  - Fixed `_handle_push_update` so `full-status-broadcast` payloads are deep-merged into `lastKnownState` rather than treated as dotted path deltas.
- **Integer `OutdoorUnit.ModelNumber` & Numeric `SoftwareVersion` Coercion**: Added Pydantic v2 `@field_validator`s to coerce integer `ModelNumber` (`0`), numeric `SoftwareVersion`, `Signal_of3`, and `3000.0` temperature sentinels.
- **NTW-Series Power Telemetry Scaling**: Hardened compressor power (`CompPower`) scaling for `NTW`-series outdoor units when `CompPower < 10.0` kW.
- **Proactive OAuth2 Token Refresh Grace Fallback**: If a proactive token refresh fails due to a transient network error while the existing token is still within its unbuffered validity window, the existing token is reused rather than failing the update cycle.
- **Bulk Zone Operations Service Logging**: Fixed `KeyError: 'zone'` when logging failed zone operations in `_handle_bulk_zone_operation`.
- **Diagnostics Redaction**: Added `serial_number`, `SerialNumber`, `MasterSerial`, and `system_id` to `TO_REDACT` in `diagnostics.py` so serial numbers in `entry.data` and nested payloads are never exposed.

### Changed

- **Pydantic v2 Validation Across API, Push, Coordinator & Presets**:
  - Converted `RealtimeConnectionDetails` and `DeviceCodeResponse` to Pydantic v2 `BaseModel`s with `ConfigDict` and `AliasChoices`.
  - Validated coordinator `MainData`, `ZoneData`, and `OutdoorUnitData` and `zone_presets.py` storage schemas with Pydantic v2 `BaseModel.model_validate()`.
- **Home Assistant 2026.9 Best Practices**:
  - Passed `config_entry` explicitly to `ActronDataCoordinator` (`DataUpdateCoordinator`) and wired `translation_domain` / `translation_key` / `translation_placeholders` into `ActronAirNeoError` (`HomeAssistantError`).

## [2026.6.2] - 2026-06-12

### Fixed

- **Hourly integration reloads on token refresh**: The options update listener fired on every config-entry update — including the periodic OAuth token refresh persisted into the entry — causing a full integration reload (entities briefly unavailable, MQTT push reconnect) roughly every hour. The listener now reloads only when an option (zone control, realtime push) actually changes.
- **Duplicated climate entity name**: The main climate entity set its own name to the device name while using `has_entity_name`, producing the friendly name "ActronAir Neo ActronAir Neo". The entity now takes the device name directly. Existing entity IDs are preserved; only the displayed name changes.
- **Untranslated repair issues**: Repair issues (authentication failed, device offline, sensor unavailable) referenced translation keys that did not exist in `strings.json`, so they rendered untranslated in the repairs UI. Issue titles and fix-flow guidance are now provided via the `issues` translation section, replacing the previous hard-coded English placeholders in `repairs.py`.

### Changed

- **Minimum Home Assistant raised to 2026.6.0 in HACS**: `hacs.json` previously allowed installs on Home Assistant 2024.6.0, far older than the integration actually supports (it targets HA 2026.6.x on Python 3.14). HACS now enforces the correct minimum.
- **Manifest cleanup (quality scale)**: Declared `integration_type: device` (one AC system per config entry) and removed the empty `homekit`/`ssdp`/`zeroconf` discovery stubs from `manifest.json`. Also removed the dead `async_reload_entry` helper, which Home Assistant never calls and which bypassed proper unload cleanup.

## [2026.6.1] - 2026-06-03

### Added

- **Reconfiguration flow**: The integration can now be re-authorized in place from the device's "Reconfigure" action — it re-runs the device-code authorization and refreshes the stored tokens for the same system without removing and re-adding the integration. It aborts safely if you authorize with an account that does not own the configured system.
- **Realtime push updates over MQTT (#112)**: The integration now subscribes to ActronAir's MQTT realtime channel for Neo systems, so state changes (mode, fan, setpoints, zones, temperatures, humidity) appear in Home Assistant within seconds of the unit reporting them instead of waiting for the periodic cloud poll. In live testing, changes made from Home Assistant, the ActronAir app, or the wall controller propagated to HA in roughly 0.2–3 seconds. REST polling is retained as a safety-net fallback, and the integration's `iot_class` is now `cloud_push`. Push can be turned off per device via the new "Enable realtime push updates" option. Adds the `aiomqtt` dependency.
- **Push connection diagnostics**: Config-entry diagnostics now include a `push` block (transport, connection state, last heartbeat age, reconnect count, last error) with sensitive fields redacted.
- **Command acknowledgement over MQTT**: The integration now subscribes to the realtime command-response channel. A command that the unit does not acknowledge is surfaced as a warning in the log, and the state change embedded in each response is applied immediately for faster confirmation.

### Fixed

- **Silent push failure when the broker omits a user id**: If realtime discovery returns no user id, the MQTT topics would be invalid and the integration would receive no messages without any indication. The integration now detects this and logs a clear warning, falling back to polling.

- **MQTT broker TLS chain (#112)**: The Neo MQTT broker presents a leaf-only certificate and is reached by IP address, so its chain could not be verified from a standard trust store. The integration now bundles the required Sectigo intermediate CA and uses a dedicated MQTT SSL context — full chain verification is retained (`CERT_REQUIRED`); only hostname matching is relaxed for the IP connection, backstopped by the broker address coming from an authenticated, hostname-verified discovery call.
- **Stale state after push updates (#112)**: Push messages are applied onto the last-known full state (un-flattening ActronAir's `status-change-broadcast` event paths and merging partial `full-status` payloads), so a partial push can never drop sections such as zone information. A push that would otherwise clear all zones is ignored in favour of the last good state, and per-zone entities report `unavailable` rather than raising if their zone is briefly absent.
- **Device serial numbers leaked in diagnostics**: Indoor, outdoor, and controller serial numbers were emitted unredacted in downloadable diagnostics. They are now redacted.

### Changed

- **Home Assistant 2026.6.0 support**: Verified against Home Assistant 2026.6.0 and declared a config-entry-only `CONFIG_SCHEMA` to satisfy the updated integration validation. Minimum supported Home Assistant is now 2026.6.0.

## [2026.6.0] - 2026-06-01

### Fixed

- **States not updating after commands (issue #112)**: Hardened the integration against stale state when the ActronAir cloud is slow to refresh its `lastKnownState`. After any state-changing command (power, mode, temperature, fan, zones) the coordinator now clears its parsed-data cache and forces the follow-up poll to bypass the API response cache, so entities reflect the new state as soon as the cloud makes it available instead of a cached pre-command snapshot. The coordinator's parsed-data cache also gained a TTL so unchanged API responses can no longer pin stale parsed data indefinitely, and the API response cache is now invalidated on command failure as well as success.
- **Stuck optimistic zone state (issue #112)**: Pending optimistic zone-enable overrides are now applied even when the parse cache hits, and expire after a timeout if the API never confirms them, preventing a zone toggle from appearing permanently stuck.
- **Circuit-breaker recovery (issue #112)**: When the API is marked unhealthy, the client now permits a periodic half-open recovery probe instead of serving cached data for the full health window, so the integration recovers automatically once the API is reachable again. A warning is logged whenever stale data is served while degraded, to aid diagnosis.

## [2026.5.1] - 2026-05-23

### Added

- **DRY mode support (issue #104)**: The integration now correctly maps the ActronAir `DRY` (dehumidify) mode to Home Assistant's `HVACMode.DRY`. Previously, selecting DRY on the physical controller caused HA to display the unit as `off`. DRY mode is only surfaced as a selectable option for units that report support for it — classic models that do not have DRY on their controller are unaffected.

### Fixed

- **"Failed to Unload" integration crash (issue #106)**: Resolved a `TypeError` that caused the integration to fail to unload every few days, leaving all entities unavailable until a Home Assistant restart. The root cause was an `async_on_unload` callback that returned an `asyncio.Task` object; Home Assistant 2026.5.x changed `_async_process_on_unload` to pass callback return values to `async_create_task()`, which requires a coroutine rather than an already-created Task. Fixed by replacing the lambda with a named inner function that returns `None`.

### Changed

- **Removed unused `actron-neo-api` dependency**: The `actron-neo-api` PyPI package was listed in `pyproject.toml` but was never imported — all API communication uses the self-hosted client in `custom_components/actronair_neo/api/`. The dependency has been removed, which also stops Dependabot from tracking upstream package updates.

## [2026.5.0] - 2026-05-05

### Fixed

- **Home Assistant 2026.4 SSL compatibility (issue #96)**: Restored reliable connectivity to the ActronAir Neo API by using a certifi-backed aiohttp session for auth and API calls, avoiding trust-store certificate validation failures on HA 2026.4.x.
- **Config flow connection failures on re-add/reauth**: Updated config flow session handling to use the same certifi-backed session strategy and to close private sessions cleanly on terminal flow paths.
- **Local development startup reliability**: Prevented Home Assistant startup crashes caused by stale editable-install namespace path hooks in the development virtual environment.

## [2026.3.2] - 2026-03-14

### Fixed

- **Zone Damper Position availability (issue #77)**: Restored the read-only damper position sensor for non-YourZone systems so existing zone damper entities no longer become unavailable after upgrading
- **Concurrent zone switch updates (issue #76)**: Serialized `EnabledZones` writes in the coordinator and preserved optimistic zone state changes across refreshes so rapid on/off operations no longer overwrite each other with stale zone arrays

## [2026.3.1] - 2026-03-08

### Fixed

- **fix(climate): serialize ZoneCapabilities before exposing as state attribute**: The `ZoneCapabilities` attribute was previously exposed as a raw dictionary, which caused issues with Home Assistant's state machine. Now it is serialized to a JSON string before being set as a state attribute, ensuring proper handling and display in the UI.

## [2026.3.0] - 2026-03-01

### Added

- **Que-to-Neo Hybrid Support (issue #59)**: Systems with Que outdoor units upgraded to Neo controllers are now supported
  - Automatic platform detection: NX-Gen (Que) devices route API calls to `que.actronair.com.au`
  - Per-device base URL stored in config entry for reliable routing across restarts
  - Improved 503 error handling to parse structured `{"type": "unavailable"}` responses from the API
- **Cover Entity for Zone Dampers**: Replaced zone airflow number + damper sensor with a `CoverDeviceClass.DAMPER` cover entity per zone
  - Supports open/close and set position (0–100%)
  - Reports current damper position from the API
- **Zone Humidity Sensors**: Per-zone humidity readings (gated on sensor availability)
- **Zone Battery Sensors**: Battery level for wireless zone sensors (gated on `battery_level` presence)
- **Outdoor Temperature Sensor**: Dedicated sensor for outdoor ambient temperature
- **Service Reminder Sensor**: Reports days until the next service is due
- **Active Warnings Binary Sensor**: Indicates when the system has active warnings
- **Fast Heating Binary Sensor**: Indicates when the system is in fast-heating mode
- **Turbo Mode Switch**: Enable/disable turbo mode on supported systems
- **After Hours Switch & Number**: Toggle after-hours mode and set the duration (minutes)
- **Quiet Mode Gating**: Quiet mode switch now only appears when the system reports quiet mode capability
- **OAuth2 Device Code Flow**: Authentication uses RFC 8628 device code flow — no more username/password entry
- **Custom Exception Hierarchy**: `exceptions.py` with `ApiError`, `AuthenticationError`, `DeviceOfflineError`, `RateLimitError`, `ZoneError`, `ConfigurationError` — all inheriting from `HomeAssistantError`
- **Structured API Client Package**: `api/` package with separate `client.py`, `auth.py`, `models.py`, `const.py` modules
- **Pydantic Models**: API data structures use Pydantic `BaseModel` with validation
- **Response Caching & Request Deduplication**: API client deduplicates concurrent status requests and caches responses
- **Rate Limiting**: Built-in rate limiter prevents API throttling
- **Icons**: `icons.json` for entity-specific MDI icons
- **Strict Typing**: `py.typed` marker, full type annotations throughout the codebase

### Changed

- **Polling interval** standardised to 30 seconds (matches official `actron_air` integration); removed configurable refresh interval option
- **Base Entity** refactored: `base_entity.py` replaced by `entity.py` (`ActronAirNeoEntity`) with `serial_number` in `DeviceInfo`
- **Config Entry** migrated to version 2 (OAuth2 tokens, no more stored credentials)
- **Coordinator** (`ActronDataCoordinator`) extensively reworked: maps API exceptions to `ConfigEntryAuthFailed` / `UpdateFailed`, uses `async_config_entry_first_refresh()`
- **Diagnostics**: Fixed `SystemStatus_Local` path to correctly read from the serial-keyed device section instead of the top-level response
- **Sensor data paths**: All sensors using `SystemStatus_Local`, `LiveOutdoorTemp_oC`, and related fields now read from the correct API response level
- **Project build system**: Migrated to uv-native `pyproject.toml` with PEP 735 dependency groups and hatchling build backend
- **Logging**: Reduced from ~195 log calls to ~15 — noisy debug/info logging removed, kept only actionable warnings and errors

### Fixed

- **Ambient Temperature Unknown (issue #57)**: Fixed three bugs causing outdoor temperature to show "Unknown"
  - `SystemStatus_Local` was read from wrong level of the API response (top-level instead of serial-keyed device section)
  - Added `OutdoorUnit.AmbTemp` as fallback when `LiveOutdoorTemp_oC` returns sentinel value (3000.0)
  - Outdoor temperature fallback gated on `AmbientSensErr` being `false` (Classic models report `AmbTemp: 0` with sensor error)
- **Performance Metrics Sensor**: Fixed inconsistent and delayed updates
  - Added explicit `should_poll = False` to prevent duplicate polling
  - Added `available` property to validate data availability before updates
  - Improved error handling with debug/warning logging instead of silent failures
- **Energy tracking sensors** (Compressor Power and Compressor Energy) not being created for Advanced/Inverter series units

### Removed

- **Legacy `api.py`**: Monolithic API client replaced by the `api/` package
- **Legacy `base_entity.py`**: Replaced by `entity.py`
- **`CONF_USERNAME` / `CONF_PASSWORD`**: No longer used (device code flow)
- **`CONF_REFRESH_INTERVAL`**: Polling interval is no longer user-configurable
- **`ConfigurationMigrationRepairFlow`**: Dead repair flow code removed
- **Zone Airflow Number Entity**: Replaced by the cover entity
- **Zone Damper Position Sensor**: Replaced by the cover entity
- **`requirements.txt` / `requirements_test.txt`**: Dependencies managed via `pyproject.toml`

## [2025.11.0] - 2025-11-09

### Added

- **YourZone Airflow Control Feature**: Full support for ActronAir's YourZone granular airflow control
  - Number entities for adjusting zone airflow percentage (0-100% in 5% increments) for zones with YourZone enabled
  - Sensor entities displaying current damper position percentage for all zones
  - Binary sensor entities showing YourZone enabled status for each zone
  - Automatic entity creation only for zones with `AirflowControlEnabled: true`
  - Entities become unavailable when airflow control is locked (`AirflowControlLocked: true`)
  - Full integration with ActronAir Neo Cloud API using existing `RemoteZoneInfo` data
- Strict typing throughout the codebase
- Improved type definitions with TypedDict classes
- Automated GitHub Actions workflow for creating releases from version tags
- Comprehensive release process documentation in CONTRIBUTING.md

### Changed

- **YourZone Entity Categorization**: Improved entity organization for better Home Assistant UI experience
  - Number entities for airflow control now use `EntityCategory.CONFIG` (appear in configuration section)
  - YourZone enabled binary sensors now use `EntityCategory.DIAGNOSTIC` (appear in diagnostics section)
  - All YourZone entities have proper unique IDs for UI management
- Refactored API client for better type safety
- Updated coordinator to use specific type definitions
- Restructured CHANGELOG.md to follow Keep a Changelog format exactly

### Fixed

- Various type annotation issues
- Fixed energy tracking sensors (Compressor Power and Compressor Energy) not being created for Advanced/Inverter series units due to incorrect API data access pattern (issue #43)
  - Removed incorrect serial number wrapper when accessing `lastKnownState` data
  - Enhanced power monitoring detection to properly identify Advanced/Inverter series units
  - Added improved debug logging for power monitoring capability detection
- Code quality improvements:
  - Fixed 14 linting errors in sensor.py (TRY401 verbose-log-message, E501 line-too-long)
  - Removed redundant exception objects from logging.exception() calls
  - Fixed undefined variable references that could cause runtime errors
  - Removed unused import (homeassistant.helpers.service) from `__init__.py`
- Security audit completed with bandit - no critical vulnerabilities found (1 low-severity intentional exception handling pattern)

### Removed

## [2025.10.3] - 2025-10-15

### Added

- Initial public release of ActronAir Neo integration
- Support for climate control (heating, cooling, fan-only modes)
- Zone control functionality with individual zone temperature management
- Fan mode control (low, medium, high, auto)
- Temperature control with precise setpoint adjustment
- Real-time temperature and humidity monitoring
- System status monitoring (on/off, mode, errors)
- Filter status monitoring
- Away mode support
- Quiet mode support
- Continuous fan mode support
- Compressor power and energy monitoring for Advanced/Inverter series units
- Integration with Home Assistant Energy Dashboard
- Comprehensive diagnostics support
- Automatic entity migration for seamless updates
- OAuth2 authentication with automatic token refresh
- Rate limiting to prevent API throttling
- Extensive error handling and logging
