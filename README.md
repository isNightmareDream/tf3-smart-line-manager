<h1 align="center">Smart Line Manager</h1>
<p align="center"><strong>Group, name and color your lines in Transport Fever 3.</strong></p>

<p align="center">
  <a href="https://github.com/isNightmareDream/tf3-smart-line-manager/releases/latest"><img src="https://img.shields.io/github/v/release/isNightmareDream/tf3-smart-line-manager?label=latest%20release&amp;logo=github&amp;color=629DD9&amp;cacheSeconds=300" alt="Latest release"></a>
  <a href="https://mod.io/g/transportfever3/m/smart-line-manager"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FisNightmareDream%2Ftf3-smart-line-manager%2Fbadges%2Fmodio.json&amp;query=%24.downloads_total&amp;label=mod.io%20downloads&amp;color=629DD9&amp;cacheSeconds=300&amp;logo=data%3Aimage%2Fpng%3Bbase64%2CiVBORw0KGgoAAAANSUhEUgAAABAAAAAQAgMAAABinRfyAAAADFBMVEX1%2FP113OkIwdgDwNf436YNAAAAW0lEQVR4nAFQAK%2F%2FAaoBP8ACAP%2FAAAIBTnQAAgOs7VAAuAAAbgL8AECwAgAGlUAC9AngHAIQ%2Fz%2FAAvwNnOQCAPZwAAIFbwAQAK%2FgGroC%2B9QVMAGqAAAAAgABQADwuxf8rzZnvgAAAABJRU5ErkJggg%3D%3D" alt="mod.io downloads"></a>
  <img src="https://img.shields.io/badge/game-Transport%20Fever%203-629DD9" alt="Transport Fever 3">
  <img src="https://img.shields.io/badge/languages-EN%20%7C%20RU-629DD9" alt="English, Russian">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT">
</p>

![Smart Line Manager for Transport Fever 3: a high-speed train crosses a mountain viaduct.](_metadata/1.png)

Find every tram in York, jump straight to a line from its **Edit** button, or see which trucks carry coal. Smart Line Manager adds four views to the built-in Transport Fever 3 line manager. You can keep your own line names and colors, or preview new names for a whole selection and apply colors automatically.

| Reference | Line Manager | Names and colors |
|---|---|---|
| [Installation](#installation) | [Browse line groups](#line-groups) | [Rename lines](#automatic-names) |
| [Vehicle types](#vehicle-types) | [Find a line or depot](#find-a-line-or-depot) | [Freight routes](#freight-routes) |
| [Development](#development) | [Resize and hide panels](#resize-the-window-and-hide-panels) | [Line colors](#line-colors) |

## Installation

1. Search for **Smart Line Manager** in the [Transport Fever 3 mod browser](https://mod.io/g/transportfever3) or download the mod ZIP from the [latest GitHub release](https://github.com/isNightmareDream/tf3-smart-line-manager/releases/latest).
2. For a manual install, extract the ZIP and copy `isnightmaredream_smart_line_namer` into the game's `staging_area` directory.
3. Enable **Smart Line Manager** in the game's mod settings. **Line groups** starts on **By vehicle**. **Line colors** starts off.

**Upgrading from Smart Line Namer?** Replace the existing folder. The mod ID and folder name are unchanged. Removing the mod leaves any names and colors you applied in place.

## Line groups

![The same network with No grouping and By service. The grouped view shows 24 freight lines and 36 passenger lines.](_metadata/2.png)

Use the dropdown above the list to switch views while playing. The manager remembers your choice and which groups you opened in each view for the rest of the session. Set your preferred starting view under **Line groups** in mod settings. Changing views leaves routes, names and colors intact.

| Mode | Group order |
|---|---|
| **By vehicle** (default) | Vehicle → town → line. Intercity passenger routes go under **Intercity**, grouped by vehicle. |
| **By town** | Town → vehicle → line. Intercity passenger routes use **Intercity** in place of a town. Freight uses the first identified town. |
| **By service** | Passengers → Local or Intercity; Freight → vehicle. |
| **By cargo** | Primary cargo → vehicle. Passenger lines appear under **Passengers**. |
| **No grouping** (**Off** in settings) | Original TF3 list. The view selector stays available. Auto-rename and line colors still work. |

Each line appears once. Names sort naturally, so `Bus 2` comes before `Bus 10`. If the mod cannot identify a group, look under **Unassigned**.

## Find a line or depot

![The By town view shows four lines in Berdsk, served by three electric buses and five trucks.](_metadata/3.png)

- **Jump to a route.** Choose **Edit** on a line to open its group and scroll to it. Opening a depot in the manager also reveals its row. You can collapse the group again without clearing the selection.
- **Browse the list.** Use **+** and **−** on a heading, or the toolbar's expand icon to open or close every group at once. All depot types share one **Depots** group at the bottom of each grouped view. **No grouping** restores the original list, including depot rows.
- **Check your fleet.** Group headers count the vehicles serving the group: `− Buses (12) · 34 veh.`. The count covers all nested groups and refreshes automatically.
- **Select a whole group.** Leaf groups — the headings that hold the lines directly, such as a vehicle section under a town — carry a check icon. Click it to select every line in the group, respecting the active filter; click it again to release them. Parent groups and depots have no select control.
- **Search or filter.** Narrowing the list opens matching groups temporarily. Clearing the filter brings back your previous view. A filter that hides every depot also hides the empty heading.

> **Before a bulk action**, check your selection. Collapsing a group keeps its lines selected. **Selected** counts selected lines within the group that match the current filters. Filters can hide other selected lines.

## Resize the window and hide panels

![The Line Manager with both lower panels open and collapsed. The toolbar icons and the resize corner are highlighted.](_metadata/4.png)

Drag the title bar to move the Line Manager. Drag the border to make the window wider for long names or taller for more rows.

Use **Hide vehicles** and **Hide stops** next to the grouping selector to collapse either lower panel. The line list fills the space. Click the same icon to restore a panel.

Selecting a single line temporarily opens both panels. Clear the selection to return to your layout.

Other mods that change the same table or window may interfere with grouping and resizing.

## Vehicle types

Grouping and naming use the same vehicle type. A fully electric bus fleet gets **Electric bus**. A mix of regular and electric buses gets **Bus**. Planes and helicopters have separate groups, including under **Intercity** in the vehicle view. A line with both uses **Air transport**.

Before you assign vehicles, the mod checks which types can serve **every stop**. A shared bus and tram stop followed by a bus-only stop gives **Bus**. If every stop supports both, the suggested name uses **Line**. Assign an electric bus before generating a name that says **Electric bus**.

## Automatic names

![Bulk rename examples: Line 14 becomes York · Tram: Center — North. Line 15 includes a distinguishing stop via Port.](_metadata/5.png)

Select one or more lines, click the **auto-rename wand** and choose **Town - Vehicle - Route**. Check the preview and apply it when you're happy with the names. The game's original schemes remain available.

Two mod settings control the format. **Name separator** replaces both junctions, for example `:` gives `York : Bus : Center — North`; the default keeps the classic `York · Bus: Center — North`. **Short vehicle codes** turn vehicle names into codes such as `BU` or `EB`: `York · EB: Center — North`.

The mod uses towns, landmarks and eight compass directions to describe stops. If two local routes have the same endpoints, a stop such as `via Port` can tell them apart. Remaining duplicates get numbers. Station names stay unchanged.

### Loops and return trips

![York · Bus: Loop ↻ and a tram that travels West → Port → East → Port → West, named York · Tram: West — East.](_metadata/6.png)

For a return trip, the name uses the turnaround stop as the destination. For a loop, **↻** or **↺** estimates the direction from the order and location of the stops. An intercity line can include the intermediate town with the most stops.

### Freight routes

![A one-way loading example, a ship carrying Coal plus two other cargo types, and a quarry route with no redundant cargo label.](_metadata/7.png)

**By cargo** puts each freight line under the cargo that can load at the most stops. Ties use the lowest cargo ID. The name can show extra cargo types as `Coal, +2`. A single-product source such as a quarry can make the cargo label unnecessary.

On a two-stop line, **→** points away from the only stop that allows loading. It describes the loading settings. The mod does not measure actual cargo flow.

### Name examples

| Route | Suggested name |
|---|---|
| Local electric bus | `York · Electric bus: Center — Airport` |
| Same endpoints, different stops | `York · Bus: West — East via Port` |
| Duplicate name | `York · Bus: Center — North 2` |
| Clockwise loop | `York · Bus: Loop ↻` |
| Intercity service | `Intercity · Train: York — Hull via Leeds` |
| One loading stop | `York · Truck: Depot → Port (Coal)` |
| Multiple loading stops | `York · Truck: Crop Farm — Brewery (Grain)` |
| Cargo implied by the source | `York · Truck: Quarry — Cement Plant` |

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
  <tr><td>At an industry</td><td>Short industry name, such as <em>Coal Mine</em>, <em>Crop Farm</em> or <em>Refinery</em></td></tr>
  <tr><td>Airport, harbor</td><td><em>Airport</em>, <em>Port</em></td></tr>
  <tr><td>Rail station closest to the center</td><td><em>Railway Station</em></td></tr>
  <tr><td>Bus terminal closest to the center</td><td><em>Bus Station</em></td></tr>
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

## Development

Install GNU Make and [uv](https://docs.astral.sh/uv/), then run commands from the repository root. CI uses Python 3.12. The functional tests and benchmarks run without Transport Fever 3.

| Command | What it does |
|---|---|
| `make help` | List commands and show a scenario filter. |
| `make test` | Run all Vedro scenarios. `make` and `make functional` do the same. |
| `make benchmark` | Measure Lua execution time, calls to the simulated API and Lua heap growth. |
| `make lint` | Check Python code and formatting with Ruff. |
| `make typecheck` | Check the mod's Teal files against an installed copy of TF3. |
| `make check` | Run lint, functional tests and type checking. |

### Functional tests

Pass a directory or a single scenario to Vedro. Paths are relative to [tests/functional/](tests/functional/).

```sh
make test args="scenarios/groups/filters/"
make test args="scenarios/network/duplicates/generate_unique_names_with_a_large_network.py"
```

The [shared test environment](tests/stand/) loads the mod into Lua 5.4 through Lupa. It simulates the engine and UI and restricts Lua globals to match the game. The first run that needs Teal downloads version 0.24.1, verifies its SHA-256 checksum and caches it in `tests/.cache/`.

The [scenarios](tests/functional/scenarios/) exercise grouping, selection, naming and coloring. They use [d42 schemas](tests/functional/schemas/) to check rows, commands and API call counts.

### Benchmarks

[The benchmark suite](tests/benchmark/) builds networks of 100, 500, 1,000 and 5,000 lines. Each town has 50 routes sharing 10 stops. Every fifth line carries freight.

Each row reports the median of five timed runs after one warm-up. A separate run counts API calls and measures Lua heap growth with garbage collection paused. Compare runs on the same machine. The timings exclude rendering and real engine work, so they cannot predict in-game FPS.

### Type checking and in-game testing

Set `TF3_DIR` to the game directory containing `api/tealdef` and `base/tealdef`:

```sh
make typecheck TF3_DIR="/path/to/Transport Fever 3"
```

For editor support, start with the game's `vscode-template/`. To test the UI, close TF3 and copy `mod.json`, `strings.json`, `_metadata/` and `content/` into `staging_area/isnightmaredream_smart_line_namer/` in the game's user data directory. Preserve any existing `_metadata/mod.io_fileid.txt`. Launch the game, enable the mod and check the manager, rename preview and colors. Search `crash_dump/stdout.txt` for `[SLM]` warnings and recovery messages.

### Project layout

| Path | Responsibility |
|---|---|
| [content/gui/](content/gui/) | Manager hooks, group rows, toolbar and section visibility. |
| [slm_network.lua](content/gui/slm_network.lua) and [slm_classifier.tl](content/gui/slm_classifier.tl) | Route classification, reuse of unchanged routes and duplicate numbering. |
| [slm_stations.lua](content/gui/slm_stations.lua), [slm_geography.lua](content/gui/slm_geography.lua) and [slm_naming.tl](content/gui/slm_naming.tl) | Station labels, directions and route names. |
| [auto_rename/](content/gui/line_vehicle_mgmt/auto_rename/) | The naming scheme and its preview callback. |
| [slnamer/](content/game_mechanics/slnamer/) and [slm_colors.lua](content/gui/slm_colors.lua) | Rename detection, town palettes and color commands. |
| [mod.json](mod.json), [strings.json](strings.json) and [_metadata/](_metadata/) | Settings, translations and mod browser assets. |
| [tests/stand/](tests/stand/) | Shared Lua runtime, Teal loader and game fixtures. |
| [tests/functional/](tests/functional/) | Vedro scenarios, contexts, interfaces and schemas. |
| [tests/benchmark/](tests/benchmark/) | Workloads and measurement runner. |
| [scripts/typecheck.py](scripts/typecheck.py) | Static checks against the game's Teal definitions. |

### Releases

GitHub Actions runs `make test` on branch pushes, pull requests and before packaging a release. Push a `vX.Y.Z` tag (for example, `v0.3.0`) to publish `tf3-smart-line-manager-<version>.zip`. To retry a release manually, run the Release workflow against the existing tag.

## License

[MIT](LICENSE) © 2026 isNightmareDream
