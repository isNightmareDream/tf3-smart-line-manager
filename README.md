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

Find every tram in York or see which trucks carry coal. Group lines by **vehicle, town, service or cargo** in the built-in Transport Fever 3 line manager.

Select several lines to preview names like `York · Bus 01: West — East via Port`. Renaming and automatic colors are optional.

[Install](#installation) · [Browse lines](#line-groups) · [Rename lines](#automatic-names) · [Set colors](#line-colors) · [Development](#development)

## Installation

1. Search for **Smart Line Manager** in the [Transport Fever 3 mod browser](https://mod.io/g/transportfever3) or download the mod ZIP from the [latest GitHub release](https://github.com/isNightmareDream/tf3-smart-line-manager/releases/latest).
2. For a manual install, extract the ZIP and copy `isnightmaredream_smart_line_namer` into the game's `staging_area` directory.
3. Enable **Smart Line Manager** in the game's mod settings. **Line groups** starts on **By vehicle**. **Line colors** starts off.

**Upgrading from Smart Line Namer?** Replace the existing folder. The mod ID and folder name are unchanged. Removing the mod leaves any names and colors you applied in place.

## Line groups

![The same network with No grouping and By service. The grouped view shows 24 freight lines and 36 passenger lines.](_metadata/2.png)

Use the dropdown above the list to switch views. Try **By town → York → Trams** or **By cargo → Coal → Trucks**. Choose **Edit** on a line to jump to it.

<details>
<summary>Compare views and change the default</summary>

Set the starting view under **Line groups** in mod settings. The manager remembers your view and open groups for the session. Switching views leaves routes, names and colors intact.

| Mode | Group order |
|---|---|
| **By vehicle** (default) | Vehicle → town → line. Intercity passenger routes go under **Intercity**, grouped by vehicle. |
| **By town** | Town → vehicle → line. Intercity passenger routes use **Intercity** in place of a town. Freight uses the first identified town. |
| **By service** | Passengers → Local or Intercity; Freight → vehicle. |
| **By cargo** | Primary cargo → vehicle. Passenger lines appear under **Passengers**. |
| **No grouping** (**Off** in settings) | Original TF3 list. The view selector stays available. Auto-rename and line colors still work. |

Each line appears once. Names sort naturally, so `Bus 2` comes before `Bus 10`. If the mod cannot identify a group, look under **Unassigned**.

</details>

<details>
<summary>Find a line or depot and select groups</summary>

![The By town view shows four lines in Berdsk, served by three electric buses and five trucks.](_metadata/3.png)

- **Jump to a route.** Choose **Edit** on a line to open its group and scroll to it. Opening a depot in the manager also reveals its row. You can collapse the group again without clearing the selection.
- **Browse the list.** Use **+** and **−** on a heading, or the toolbar's expand icon to open or close every group at once. All depot types share one **Depots** group at the bottom of each grouped view. **No grouping** restores the original list, including depot rows.
- **Check your fleet.** Group headers count the vehicles serving the group: `− Buses (12) · 34 veh.`. The count covers all nested groups and refreshes automatically.
- **Select a whole group.** Leaf groups — the headings that hold the lines directly, such as a vehicle section under a town — carry a check icon. Click it to select every line in the group, respecting the active filter; click it again to release them. Parent groups and depots have no select control.
- **Search or filter.** Narrowing the list opens matching groups temporarily. Clearing the filter brings back your previous view. A filter that hides every depot also hides the empty heading.

> **Before a bulk action**, check your selection. Collapsing a group keeps its lines selected. **Selected** counts selected lines within the group that match the current filters. Filters can hide other selected lines.

</details>

<details>
<summary>Resize the window and hide panels</summary>

![The Line Manager with both lower panels open and collapsed. The toolbar icons and the resize corner are highlighted.](_metadata/4.png)

Drag the title bar to move the Line Manager. Drag the border to make the window wider for long names or taller for more rows.

Use **Hide vehicles** and **Hide stops** next to the grouping selector to collapse either lower panel. The line list fills the space. Click the same icon to restore a panel.

Selecting a single line temporarily opens both panels. Clear the selection to return to your layout.

Other mods that change the same table or window may interfere with grouping and resizing.

</details>

<details>
<summary>How the mod identifies vehicle types</summary>

Grouping and naming use the same vehicle type. A fully electric bus fleet gets **Electric bus**. A mix of regular and electric buses gets **Bus**. Planes and helicopters have separate groups, including under **Intercity** in the vehicle view. A line with both uses **Air transport**.

Before you assign vehicles, the mod checks which types can serve **every stop**. A shared bus and tram stop followed by a bus-only stop gives **Bus**. If every stop supports both, the suggested name uses **Line**. Assign an electric bus before generating a name that says **Electric bus**.

</details>

## Automatic names

![Bulk rename examples: Line 14 becomes York · Tram: Center — North. Line 15 includes a distinguishing stop via Port.](_metadata/5.png)

Select one or more lines, click the **auto-rename wand** and choose **Town - Vehicle - Route**. Check the preview and apply it when you're happy with the names. The game's original schemes remain available.

> Clear filters before applying names. Hidden lines can still be selected.

<details>
<summary>Route numbers, separators and short vehicle codes</summary>

Every suggested name includes a route number. Each town has separate series for each vehicle type, including separate bus and electric bus series. Intercity lines share one series per vehicle type across the map. Previewing only the fifth bus in a town still gives it `05` when the first four buses have no numbers yet.

**Name separator** changes both junctions: `York : Bus 01 : Center — North`. **Short vehicle codes** replace the vehicle name and space with a code: `York · BU01: Center — North`. Switching formats preserves recognized numbers.

The mod uses station names, landmarks and eight compass directions to describe stops. Similar lines can include a distinguishing stop or town such as `via Port`. Station names stay unchanged.

</details>

<details>
<summary>Loops, return trips and freight routes</summary>

![York · Bus: Loop ↻ and a tram that travels West → Port → East → Port → West, named York · Tram: West — East.](_metadata/6.png)

For a return trip, the name uses the turnaround stop as the destination. For a loop, **↻** or **↺** estimates the direction from the order and location of the stops. An intercity line can include the intermediate town with the most stops.

### Freight routes

![A one-way loading example, a ship carrying Coal plus two other cargo types, and a quarry route with no redundant cargo label.](_metadata/7.png)

**By cargo** puts each freight line under the cargo that can load at the most stops. Ties use the lowest cargo ID. The name can show extra cargo types as `Coal, +2`. A single-product source such as a quarry can make the cargo label unnecessary.

On a two-stop line, **→** points away from the only stop that allows loading. It describes the loading settings. The mod does not measure actual cargo flow.

</details>

<details>
<summary>Examples of generated names</summary>

| Route | Suggested name |
|---|---|
| Local electric bus | `York · Electric bus 01: Center — Airport` |
| Same endpoints, different stops | `York · Bus 01: West — East via Port` |
| Short vehicle code | `York · BU02: University — Market` |
| Clockwise loop | `York · Bus 03: Airport Loop ↻` |
| Intercity service | `Intercity · Train 01: York — Hull via Leeds` |
| One loading stop | `York · Truck 01: Depot → Port (Coal)` |
| Multiple loading stops | `York · Truck 02: Crop Farm — Brewery (Grain)` |
| Cargo implied by the source | `York · Truck 03: Quarry — Cement Plant` |

</details>

<details>
<summary>How the mod chooses names and stop labels</summary>

<ul>
  <li><strong>Town</strong> — the town of the first stop. An industry stop counts as part of the closest town.</li>
  <li><strong>Local route</strong> — the endpoints or, on a symmetrical return route, both turnaround stops even if the list starts midway. Similar passenger lines prefer rare intermediate stops, breaking ties in favor of landmarks.</li>
  <li><strong>Intercity route</strong> — the starting town, destination town and the intermediate town with the most stops. For a return journey such as A–B–C–B–A or A–B–C–B, the destination is C. This also applies to local routes that retrace their stops.</li>
  <li><strong>Length</strong> — the mod omits optional <em>via</em> details above 45 characters. It keeps the town or Intercity prefix, vehicle, number, endpoints and cargo even if the result is longer.</li>
  <li><strong>Loop detection</strong> — a compact route can qualify as a loop even when the last stop differs from the first.</li>
  <li><strong>Loading</strong> — a zero capacity setting disables loading. Single-product sources include mines, quarries, sand and clay pits, logging camps, oil wells and fishing grounds.</li>
  <li><strong>Numbers</strong> — the mod reads existing numbers from line names. It reserves numbers in the current series first, then tries to keep numbers for lines that changed town or vehicle. Remaining lines take the lowest free numbers in entity ID order. Manual names without a recognizable number do not lock a number. Only applying a suggestion saves its number.</li>
</ul>

<h3>Stop names</h3>
<p>Each stop is named by what it is or where it is in its town, in this order:</p>
<table>
  <tr><th>Stop</th><th>Name</th></tr>
  <tr><td>At an industry</td><td>Short industry name, such as <em>Coal Mine</em>, <em>Crop Farm</em> or <em>Refinery</em></td></tr>
  <tr><td>Distinct station name</td><td>Keep the local name, e.g. <em>York — University</em> becomes <em>University</em>.</td></tr>
  <tr><td>Airport, harbor</td><td><em>Airport</em>, <em>Port</em></td></tr>
  <tr><td>Rail station closest to the center</td><td><em>Railway Station</em></td></tr>
  <tr><td>Other rail stations</td><td>Direction and station label, e.g. <em>North Station</em></td></tr>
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

<details>
<summary>Older saves with Cyrillic names</summary>

Previewing names makes no changes. If version 0.1.0 damaged a Cyrillic name, rename the affected line manually or apply a new generated name.

</details>

## Development

<details>
<summary>Local setup, tests, benchmarks and releases</summary>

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
| [slm_network.lua](content/gui/slm_network.lua) and [slm_classifier.tl](content/gui/slm_classifier.tl) | Route classification, reuse of unchanged routes and route numbering. |
| [slm_stations.lua](content/gui/slm_stations.lua), [slm_geography.lua](content/gui/slm_geography.lua) and [slm_naming.tl](content/gui/slm_naming.tl) | Station labels, directions and route names. |
| [auto_rename/](content/gui/line_vehicle_mgmt/auto_rename/) | The naming scheme and its preview callback. |
| [slnamer/](content/game_mechanics/slnamer/) and [slm_colors.lua](content/gui/slm_colors.lua) | Rename detection, town palettes and color commands. |
| [mod.json](mod.json), [strings.json](strings.json) and [_metadata/](_metadata/) | Settings, translations and mod browser assets. |
| [tests/stand/](tests/stand/) | Shared Lua runtime, Teal loader and game fixtures. |
| [tests/functional/](tests/functional/) | Vedro scenarios, contexts, interfaces and schemas. |
| [tests/benchmark/](tests/benchmark/) | Workloads and measurement runner. |
| [scripts/typecheck.py](scripts/typecheck.py) | Static checks against the game's Teal definitions. |

### Releases

GitHub Actions runs lint, release tests, functional tests and benchmarks on branch pushes (except `badges`), pull requests and releases. It validates metadata and builds both archives. To reproduce the builds locally:

```sh
python3 scripts/package_mod.py mod.zip
python3 scripts/package_mod.py --modio modio.zip
uv run --no-project --with requests==2.32.5 python -m unittest discover -s tests/release
```

In **Actions → Release**, select `main` and choose **patch**, **minor** or **major**. The workflow increments `revision`, tests the change, then pushes the release commit and tag together. GitHub must allow Actions to write to `main` and create tags. The release includes the installation ZIP, a SHA-256 checksum for the mod.io build and a changelog from commit subjects.

If you already created a `vX.Y.Z` tag with the next revision, pushing it publishes to GitHub only. If publishing fails after the tag exists, run **Release** against that tag to restore missing assets. Running it on `main` again requests a new version.

**Windows publication on mod.io** requires `MODIO_URL`, `MODIO_API_KEY` and a `MODIO_TOKEN` with read/write access to the mod. Validate the build in TF3 first. The workflow does not run the game's validator or prepare console releases.

1. Select the optional upload in **Release** on `main`, or run **Publish to mod.io** on `main` with the latest release tag and an empty file ID. This stages an inactive ZIP. The job summary shows its ID. A retry reuses a matching version and checksum.
2. Check the file on mod.io. Once scanning and Windows approval are complete, run **Publish to mod.io** again with the same tag and that file ID. This activates the file. The workflow verifies the live ID before updating the listing.
3. The listing uses the tagged `_metadata/modinfo.json`. Screenshot replacement is optional and overwrites the entire gallery, including manually added images. If a listing update fails, rerun with the same file ID and select only the updates you need.

</details>

## License

[MIT](LICENSE) © 2026 isNightmareDream
