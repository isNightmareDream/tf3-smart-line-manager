<h1 align="center">Smart Line Manager</h1>
<p align="center"><strong>Group, name and color your lines in Transport Fever 3.</strong></p>

<p align="center">
  <a href="https://github.com/isNightmareDream/tf3-smart-line-manager/releases"><img src="https://img.shields.io/github/v/release/isNightmareDream/tf3-smart-line-manager?color=629DD9" alt="Release"></a>
  <img src="https://img.shields.io/badge/game-Transport%20Fever%203-629DD9" alt="Transport Fever 3">
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20RU-629DD9" alt="English, Russian">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT">
</p>

![Smart Line Manager for Transport Fever 3: a high-speed train crosses a mountain viaduct.](_metadata/1.png)

Find every tram in York, jump straight to a line from its **Edit** button, or see which trucks carry coal. Smart Line Manager adds four views to the built-in Transport Fever 3 line manager. You can keep your own line names and colors, or preview new names for a whole selection and apply colors automatically.

[Install](#installation) · [Browse lines](#line-groups) · [Find a line or depot](#find-a-line-or-depot) · [Vehicle types](#vehicle-types) · [Rename lines](#automatic-names) · [Freight](#freight-routes) · [Colors](#line-colors)

## Installation

1. Search for **Smart Line Manager** in the [Transport Fever 3 mod browser](https://mod.io/g/transportfever3) or download the ZIP from [GitHub Releases](https://github.com/isNightmareDream/tf3-smart-line-manager/releases).
2. For a manual install, extract the ZIP and copy `isnightmaredream_smart_line_namer` into the game's `staging_area` directory.
3. Enable **Smart Line Manager** in the game's mod settings. **Line groups** starts on **By vehicle**. **Line colors** starts off.

**Upgrading from Smart Line Namer?** Replace the existing folder. The mod ID and folder name are unchanged. Removing the mod leaves any names and colors you applied in place.

## Line groups

![Four grouping examples: Buses → York, York → Trams, Passengers → Local, and Coal → Trucks.](_metadata/2.png)

Use the dropdown above the list to switch views while playing. The manager remembers your choice and which groups you opened in each view for the rest of the session. Set your preferred starting view under **Line groups** in mod settings. Changing views leaves routes, names and colors intact.

| Mode | Group order |
|---|---|
| **By vehicle** (default) | Vehicle → town → line. Intercity passenger routes go under **Intercity**, with separate subgroups for planes and helicopters. |
| **By town** | Town → vehicle → line. Intercity passenger routes use **Intercity** in place of a town. Freight uses the first identified town. |
| **By service** | Passengers → Local or Intercity; Freight → vehicle. |
| **By cargo** | Primary cargo → vehicle. Passenger lines appear under **Passengers**. |
| **No grouping** (**Off** in settings) | Original TF3 list. The view selector stays available. Auto-rename and line colors still work. |

Each line appears once. Names sort naturally, so `Bus 2` comes before `Bus 10`. If the mod cannot identify a group, look under **Unassigned**.

## Find a line or depot

![An expanded bus group with two selected lines in York. Four depots share one collapsed heading at the bottom.](_metadata/3.png)

- **Move or resize the window.** Drag the title bar to move the manager. Drag the window border to make room for more rows or longer names.
- **Jump to a route.** Choose **Edit** on a line to open its group and scroll to it. Opening a depot in the manager also reveals its row. You can collapse the group again without clearing the selection.
- **Browse the list.** Use **+** and **−** on a heading, or **Expand all** and **Collapse all**. All depot types share one **Depots** group at the bottom of each grouped view. **No grouping** restores the original list, including depot rows.
- **Search or filter.** Narrowing the list opens matching groups temporarily. Clearing the filter brings back your previous view. A filter that hides every depot also hides the empty heading.

> **Before a bulk action**, check your selection. Collapsing a group keeps its lines selected. **Selected** counts selected lines within the group that match the current filters. Filters can hide other selected lines.

Grouping and window resizing use the game's own controls. Other mods that change the same table or window may interfere with them. The illustrations here show examples of the features; the in-game layout depends on your display and UI scale.

## Vehicle types

![City buses, electric buses, trams, planes, helicopters, trains, ships and trucks have distinct vehicle labels.](_metadata/4.png)

Grouping and naming use the same vehicle type. A fully electric bus fleet gets **Electric bus**. A mix of regular and electric buses gets **Bus**. Planes and helicopters have separate groups, including under **Intercity** in the vehicle view. A line with both uses **Air transport**.

Before you assign vehicles, the mod checks which types can serve **every stop**. A shared bus and tram stop followed by a bus-only stop gives **Bus**. If every stop supports both, the suggested name uses **Line**. Assign an electric bus before generating a name that says **Electric bus**.

## Automatic names

![Bulk rename examples: Line 14 becomes York · Tram: Center — North. Line 15 includes a distinguishing stop via Port.](_metadata/5.png)

Select one or more lines, click the **auto-rename wand** and choose **Town - Vehicle - Route**. Check the preview and apply it when you're happy with the names. The game's original schemes remain available.

The mod uses towns, landmarks and eight compass directions to describe stops. If two local routes have the same endpoints, a stop such as `via Port` can tell them apart. Remaining duplicates get numbers. Station names stay unchanged.

### Loops and return trips

![York · Bus: Loop ↻ and a tram that travels West → Port → East → Port → West, named York · Tram: West — East.](_metadata/6.png)

For a return trip, the name uses the turnaround stop as the destination. For a loop, **↻** or **↺** estimates the direction from the order and location of the stops. An intercity line can include the intermediate town with the most stops.

### Freight routes

![A one-way loading example, a ship carrying Coal plus two other cargo types, and a quarry route with no redundant cargo label.](_metadata/7.png)

**By cargo** puts each freight line under the cargo that can load at the most stops. Ties use the lowest cargo ID. The name can show extra cargo types as `Coal, +2`. A single-product source such as a quarry can make the cargo label unnecessary.

On a two-stop line, **→** points away from the only stop that allows loading. It describes the loading settings. The mod does not measure actual cargo flow.

### Name examples

<table>
  <tr><th>Line</th><th>Name</th></tr>
  <tr><td>Inside a town</td><td><code>Gukovo · Bus: Center — North</code></td></tr>
  <tr><td>Electric bus</td><td><code>York · Electric bus: Center — Airport</code></td></tr>
  <tr><td>Helicopter</td><td><code>Intercity · Helicopter: York — Leeds</code></td></tr>
  <tr><td>Same ends, different stops</td><td><code>York · Bus: West — East via Port</code></td></tr>
  <tr><td>Circular, inside a town</td><td><code>Gukovo · Bus: Loop ↻</code></td></tr>
  <tr><td>One loading end</td><td><code>York · Truck: Depot → Port (Coal)</code></td></tr>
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
  <li><strong>Local route</strong> — the first and last stop, each named by its place in the town. When local passenger lines share a name, the mod looks for a distinguishing intermediate stop before adding numbers. It prefers rarer stops and breaks ties in favor of landmarks such as railway stations and airports.</li>
  <li><strong>Intercity route</strong> — the starting town, destination town and the intermediate town with the most stops. For a return journey such as A–B–C–B–A or A–B–C–B, the destination is C. This also applies to local routes that retrace their stops.</li>
  <li><strong>Length</strong> — the mod targets 45 characters before numbering. It drops the intermediate stop, then the town or Intercity prefix, then the vehicle label. Long endpoints and cargo labels stay intact even if the result exceeds the target.</li>
  <li><strong>Loop detection</strong> — a compact route can qualify as a loop even when the last stop differs from the first.</li>
  <li><strong>Loading</strong> — a zero capacity setting disables loading. Single-product sources include mines, quarries, sand and clay pits, logging camps, oil wells and fishing grounds.</li>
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
  <tr><td>Anywhere else</td><td>one of eight compass directions from the center, including <em>Northeast</em> and <em>Southwest</em></td></tr>
</table>
<p>Stops with the same label in one town are numbered: <em>North</em>, <em>North 2</em>. If the mod cannot determine a place, it falls back to the current station name. These labels only affect the line name. The stations themselves keep their names.</p>
</details>

## Line colors

![Optional line colors: local buses and trams use shades of the town color, intercity passengers use white, and freight uses gray.](_metadata/8.png)

Enable **Line colors** in mod settings **before renaming lines**. Local passenger lines share a town color, with different shades for buses, trams and trains. Intercity passenger lines use white, and freight lines use shades of gray.

The first scan preserves existing colors. After that, the mod colors new or renamed lines whose names match the generated names. Applying the same name again leaves the color unchanged. Typing the generated name manually can also trigger recoloring.

### Older saves

Previewing names makes no changes. If version 0.1.0 damaged a Cyrillic name, rename the affected line manually or apply a new generated name.

<h2>Development</h2>

[In-game testing checklist for 0.5.0 (Russian)](docs/manual-testing-0.5.0.md)

<p>Run the Python tests from the repository root with <code>make</code> and <code>uv</code>:</p>

```sh
make test
make test args="scenarios/groups/"
make test args="scenarios/groups/filters/"
make test args="scenarios/network/duplicates/generate_unique_names_with_a_large_network.py"
```

Vedro runs the mod's Lua code in Lua 5.4 via Lupa. The network scenarios also compile Teal. The first full run downloads Python dependencies and a checksum-verified Teal 0.24.1 compiler. The scenarios use [d42 schemas](tests/schemas/) to check line data, group order and engine call counts. They simulate the TF3 engine and UI, so verify rendering and controls in the game.

<p>For local testing, copy the repository contents (<code>mod.json</code>, <code>strings.json</code>, <code>_metadata</code>, <code>content</code>) into <code>staging_area/isnightmaredream_smart_line_namer/</code> in the game's user data folder, then enable the mod in the game.</p>
<p>For type checking and autocomplete in <code>.tl</code> files, use the game's <code>vscode-template/</code> (<code>tlconfig.lua</code> points at <code>api/tealdef</code> and <code>base/tealdef</code>) with a Teal extension for VS Code.</p>
GitHub Actions runs `make test` on branch pushes, pull requests and before packaging a release. Push a `vX.Y.Z` tag (for example, `v0.3.0`) to publish `tf3-smart-line-manager-<version>.zip`. To retry a release manually, run the Release workflow against the existing tag.

<h2>Project layout</h2>
<ul>
  <li><code>content/gui/smart_line_manager.*</code> and <code>slm_groups.lua</code> — native table integration, view selector and controls.</li>
  <li><code>content/gui/slm_group_rows.lua</code> — line hierarchy, sorting, expansion state and visible rows.</li>
  <li><code>content/game_mechanics/slnamer/</code> — optional line coloring.</li>
  <li><code>content/gui/slm_network.lua</code> — per-operation snapshots, duplicate numbering and reserved names. Grouping requests classification and, in cargo mode, the primary cargo. Auto-rename and coloring also request generated names.</li>
  <li><code>content/gui/slm_classifier.tl</code> — station index, route classification and cargo ranking.</li>
  <li><code>content/gui/slm_naming.tl</code> — station label cleanup and route name formatting.</li>
  <li><code>tests/scenarios/</code> — Vedro scenarios for grouping, naming and coloring. Lua fixtures live in <code>tests/library/</code>.</li>
  <li><code>content/gui/slm_stations.lua</code> and <code>slm_geography.lua</code> — station labels, positions and directions.</li>
  <li><code>content/gui/slm_settings.lua</code> and <code>slm_colors.lua</code> — mod settings and line palettes.</li>
  <li><code>content/gui/line_vehicle_mgmt/auto_rename/scheme_components/</code> — the scheme component that calls the core.</li>
  <li><code>content/gui/line_vehicle_mgmt/auto_rename/schemes/</code> — the scheme shown in the auto-rename menu.</li>
  <li><code>strings.json</code> — English and Russian translations, including short industry names (<code>ind_*</code> keys).</li>
  <li><code>_metadata/</code> — mod description, cover preview (<code>0.png</code>), full cover (<code>1.png</code>) and illustrated feature guides (<code>2.png</code>–<code>8.png</code>).</li>
  <li><code>.github/workflows/release.yml</code> — builds the release zip from a tag.</li>
</ul>

<h2>License</h2>
[MIT](LICENSE) © 2026 isNightmareDream
