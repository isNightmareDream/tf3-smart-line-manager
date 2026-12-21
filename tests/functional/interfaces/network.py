import vedro


class NetworkApi(vedro.Interface):
    def __init__(self, game):
        self.game = game

    def build_groups(self, mode: str):
        """
        Group lines in the Line Manager.

        The selected grouping mode helps players find lines.

        Steps:
        1. Determine which attribute to group by.
        2. Assign each line to a group.

        Result:
        - The groups and the order of the rows in the Line Manager.
        """
        return self.game.buildGroups(mode)

    def classify_lines(self, with_cargo: bool = False) -> list:
        """
        Classify lines that have stops.

        Route characteristics determine which groups a line belongs to.

        Steps:
        1. Identify the vehicle type and the towns along the route.
        2. Identify the main cargo if grouping by cargo is enabled.

        Result:
        - Lines with stops, sorted by line ID.
        """
        snapshot = self.game.classifyWithCargo() if with_cargo else self.game.classify()
        return [dict(snapshot[line_id], lineId=line_id) for line_id in sorted(snapshot)]

    def preview_name(self, line_id: int) -> str:
        """
        Preview a line name without renaming the line.

        The player can review the suggestion before applying it.

        Steps:
        1. Identify the route of the selected line.
        2. Choose a name that distinguishes it from other lines in the network.

        Result:
        - The suggested name, or the current name if the preview is unavailable.
        """
        return self.game.rename(line_id)

    def preview_names(self, line_ids: list[int]) -> list[str]:
        """
        Preview names for the selected lines.

        The player can compare suggestions before renaming several lines.

        Steps:
        1. Request suggestions in the order the player selected the lines.
        2. Sort the suggestions by line ID.

        Result:
        - The suggested names for the selected lines.
        """
        names = {line_id: self.preview_name(line_id) for line_id in line_ids}
        return [names[line_id] for line_id in sorted(names)]

    def complete_preview(self, line_id: int, names: dict) -> list:
        """
        Preview the last line in a selection.

        The player can now review all the suggestions together.

        Steps:
        1. Get the suggested name for the last line.
        2. Combine it with the previous suggestions.

        Result:
        - All suggested names, sorted by line ID.
        """
        by_id = {**names, line_id: self.preview_name(line_id)}
        return [by_id[i] for i in sorted(by_id)]

    def scan_lines(self) -> None:
        """
        Check renamed lines for automatic coloring.

        A line can receive its assigned color when the player accepts the suggested name.

        Steps:
        1. Find lines whose names have changed.
        2. Compare each name with the suggestion and each color with the target color.

        Result:
        - Color commands for eligible lines if automatic coloring is enabled.
        """
        self.game.tick()

    def process_frame(self) -> None:
        """
        Process a frame and check whether the next color scan is due.

        The interval between scans depends on elapsed game time.

        Steps:
        1. Check how much time has passed since the last scan.
        2. Scan renamed lines if the interval has elapsed.

        Result:
        - The frame skips the scan if the next check is not yet due.
        """
        self.game.frame()

    def town_palette(self) -> dict:
        """
        Get the hues assigned to towns in the network.

        The palette determines the colors of local lines.

        Steps:
        1. Identify the towns in the network.
        2. Recalculate the hues if the set of towns has changed.

        Result:
        - A mapping from town IDs to hues.
        """
        return dict(self.game.palette())

    def rebuild_names(self) -> list[str]:
        """
        Recalculate suggested names for the entire network.

        The suggestions reflect changes to the network.

        Steps:
        1. Identify routes and vehicle types.
        2. Choose names and assign line numbers.

        Result:
        - Suggested names sorted by line ID.
        """
        names = self.game.fullNames()
        return [names[i].generatedName for i in sorted(names)]
