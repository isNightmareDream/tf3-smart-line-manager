<h1 align="center">Smart Line Manager</h1>
<p align="center"><strong>Group, name and color your lines in Transport Fever 3.</strong></p>

<p align="center">
  <a href="https://github.com/isNightmareDream/tf3-smart-line-manager/releases"><img src="https://img.shields.io/github/v/release/isNightmareDream/tf3-smart-line-manager?color=629DD9" alt="Release"></a>
  <img src="https://img.shields.io/badge/game-Transport%20Fever%203-629DD9" alt="Transport Fever 3">
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20RU-629DD9" alt="English, Russian">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT">
</p>

<p align="center"><img src="_metadata/0.png" alt="Smart Line Manager" width="720"></p>

Smart Line Manager groups routes in the built-in Transport Fever 3 line manager. Open a group to find a route, keep your own names or rename several lines at once. You can also enable automatic line colors.

## Installation

Subscribe through [mod.io](https://mod.io/g/transportfever3) or download the ZIP from [GitHub Releases](https://github.com/isNightmareDream/tf3-smart-line-manager/releases). For a manual install, extract the ZIP and copy `isnightmaredream_smart_line_namer` into the game's `staging_area` directory. Enable **Smart Line Manager** in the game's mod settings.

**Upgrading from Smart Line Namer?** Replace the existing folder. The mod ID and folder name are unchanged. Removing the mod leaves any names and colors you applied in place.

<h2>Line groups</h2>

<p align="center"><img src="_metadata/2.png" alt="Smart Line Manager cover with a color-coded transit map and interchange stations" width="720"></p>

Groups start collapsed. Click **+** to expand a group or **−** to collapse it. The number beside each heading counts lines that match the current search and filters.

| Looking for | Open |
|---|---|
| A local bus route | **Buses** → town → line |
| A passenger route between towns, including buses | **Intercity** → line |
| A freight route, including one between towns | Its vehicle group, such as **Trucks** → line |
| A local tram, train, ship or plane | Its vehicle group → line |

Grouping uses route data, so it works with custom names. For example, a freight line named `Intercity · Truck: York — Leeds` appears under **Trucks**.

> **Before a bulk action**, check your selection. Collapsing a group hides its rows but keeps the lines selected.

Grouping is experimental. Other mods that modify the same TF3 table may interfere with it.

<h2>Automatic names</h2>

<p align="center"><img src="_metadata/3.png" alt="Automatic names: Line 14 becomes York · Tram: Center — North" width="720"></p>

Select one or more lines, click the **auto-rename wand**, choose **Town - Vehicle - Route** and check the preview before applying it. The game's original naming schemes remain available.

### Name examples

<table>
  <tr><th>Line</th><th>Name</th></tr>
  <tr><td>Inside a town</td><td><code>Gukovo · Bus: Center — North</code></td></tr>
  <tr><td>Circular, inside a town</td><td><code>Gukovo · Bus: Loop</code></td></tr>
  <tr><td>Between towns</td><td><code>Intercity · Train: Gukovo — Chekalin</code></td></tr>
  <tr><td>Through several towns</td><td><code>Intercity · Train: Gukovo — Chekalin via Orel</code></td></tr>
  <tr><td>Circular, through several towns</td><td><code>Intercity · Bus: Gukovo (Loop)</code></td></tr>
  <tr><td>Freight</td><td><code>Gukovo · Truck: Crop Farm — Brewery (Grain)</code></td></tr>
  <tr><td>Freight, cargo obvious from the industry</td><td><code>Gukovo · Truck: Quarry — Cement Plant</code></td></tr>
  <tr><td>Same name as another line</td><td><code>Gukovo · Bus: Center — North 2</code></td></tr>
</table>

<details>
<summary>How the mod chooses names and stop labels</summary>

<ul>
  <li><strong>Town</strong> — the town of the first stop. An industry stop counts as part of the closest town.</li>
  <li><strong>Vehicle</strong> — bus, truck, tram, train, plane or ship, taken from the line's vehicles, or from its stations when it has no vehicles yet.</li>
  <li><strong>Local route</strong> — the first and last stop, each named by its place in the town (see below).</li>
  <li><strong>Intercity route</strong> — the starting town, destination town and the intermediate town with the most stops. The mod omits <em>via</em> if including it would push the name over 45 characters before numbering.</li>
  <li><strong>Loop</strong> — the line ends at the station where it started.</li>
  <li><strong>Cargo</strong> — freight lines show the cargo loaded at the most stops, plus a count of the others (<code>Coal, +2</code>). It is left out when the cargo is loaded only at industries that make a single product (mines, quarries, sand and clay pits, logging camps, oil, fishing grounds): <code>Quarry — Cement Plant</code> needs no <code>(Stone)</code>.</li>
  <li><strong>Numbers</strong> — lines with the same generated name receive suffixes in entity ID order. The mod skips numbers already used by other base names. Adding or removing routes can change the numbering on the next rename.</li>
</ul>

<h3>Stop names</h3>
<p>Each stop is named by what it is or where it is in its town, in this order:</p>
<table>
  <tr><th>Stop</th><th>Name</th></tr>
  <tr><td>At an industry</td><td>short industry name: <em>Coal Mine</em>, <em>Crop Farm</em>, <em>Refinery</em> (in Russian: <em>Шахта</em>, <em>Агроферма</em>, <em>НПЗ</em>)</td></tr>
  <tr><td>Airport, harbor</td><td><em>Airport</em>, <em>Port</em></td></tr>
  <tr><td>Rail station closest to the center</td><td><em>Railway Station</em> (<em>ЖД вокзал</em>)</td></tr>
  <tr><td>Bus terminal closest to the center</td><td><em>Bus Station</em> (<em>Автовокзал</em>)</td></tr>
  <tr><td>Near the town center</td><td><em>Center</em></td></tr>
  <tr><td>Near the industrial district</td><td><em>Industrial Zone</em></td></tr>
  <tr><td>Anywhere else</td><td>direction from the center: <em>North</em>, <em>South</em>, <em>East</em>, <em>West</em></td></tr>
</table>
<p>Stops with the same label in one town are numbered: <em>North</em>, <em>North 2</em>. If the mod cannot determine a place, it falls back to the current station name. These labels only affect the line name. The stations themselves keep their names.</p>
</details>

## Line colors

<p align="center"><img src="_metadata/4.png" alt="Line colors: local passenger routes use town colors, intercity passenger routes use white and freight uses gray" width="720"></p>

**Line colors** is off by default. Enable it in mod settings before renaming lines. Local passenger lines share a town color, with a different shade for each vehicle type. Intercity passenger lines use white, and freight lines use shades of gray.

The mod watches for a line's name to change to its generated name. Applying the same name again leaves the color unchanged. Typing the generated name manually can also trigger recoloring.

### Older saves

Version 0.1.0 could corrupt Cyrillic line names. The first auto-rename preview in a session attempts to repair damaged names across all your lines, including unselected ones. This can happen even if you cancel the preview.

<h2>Development</h2>
<p>Run the Python tests from the repository root with <code>make</code> and <code>uv</code>:</p>

```sh
make test
make test args="scenarios/groups/"
make test args="scenarios/network/generate_unique_names_with_a_large_network.py"
```

Vedro runs the mod's Lua code in Lua 5.4 via Lupa. The network scenarios also compile Teal. The first full run downloads Python dependencies and a checksum-verified Teal 0.24.1 compiler. The scenarios use [d42 schemas](tests/schemas/) to check line data, group order and engine call counts. They simulate the TF3 engine and UI, so verify rendering and controls in the game.

<p>For local testing, copy the repository contents (<code>mod.json</code>, <code>strings.json</code>, <code>_metadata</code>, <code>content</code>) into <code>staging_area/isnightmaredream_smart_line_namer/</code> in the game's user data folder, then enable the mod in the game.</p>
<p>For type checking and autocomplete in <code>.tl</code> files, use the game's <code>vscode-template/</code> (<code>tlconfig.lua</code> points at <code>api/tealdef</code> and <code>base/tealdef</code>) with a Teal extension for VS Code.</p>
GitHub Actions runs `make test` on branch pushes, pull requests and before packaging a release. Push a `vX.Y.Z` tag (for example, `v0.3.0`) to publish `tf3-smart-line-manager-<version>.zip`. To retry a release manually, run the Release workflow against the existing tag.

<h2>Project layout</h2>
<ul>
  <li><code>content/gui/smart_line_manager.*</code> and <code>slm_groups.lua</code> — manager integration and line groups.</li>
  <li><code>content/game_mechanics/slnamer/</code> — optional line coloring.</li>
  <li><code>content/gui/slm_network.lua</code> — per-operation snapshots, duplicate numbering and reserved names. Grouping requests classification only; auto-rename and coloring also request generated names.</li>
  <li><code>content/gui/line_vehicle_mgmt/auto_rename/smart_line_namer_core.tl</code> — station index, single-line classification and name formatting.</li>
  <li><code>tests/scenarios/</code> — Vedro scenarios for grouping, naming and coloring. Lua fixtures live in <code>tests/library/</code>.</li>
  <li><code>content/gui/line_vehicle_mgmt/auto_rename/slnamer_stations.lua</code> — stop names (place, industry, numbering).</li>
  <li><code>content/gui/line_vehicle_mgmt/auto_rename/scheme_components/</code> — the scheme component that calls the core.</li>
  <li><code>content/gui/line_vehicle_mgmt/auto_rename/schemes/</code> — the scheme shown in the auto-rename menu.</li>
  <li><code>strings.json</code> — English and Russian translations, including short industry names (<code>ind_*</code> keys).</li>
  <li><code>_metadata/</code> — mod info, cover preview (<code>0.png</code>), full cover (<code>1.png</code>), network map (<code>2.png</code>), automatic names (<code>3.png</code>) and line colors (<code>4.png</code>).</li>
  <li><code>.github/workflows/release.yml</code> — builds the release zip from a tag.</li>
</ul>

<h2>License</h2>
[MIT](LICENSE) © 2026 isNightmareDream
