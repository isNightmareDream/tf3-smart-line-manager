import vedro


class NetworkApi(vedro.Interface):
    def __init__(self, game):
        self.game = game

    def classify_lines(self, with_cargo=False) -> list:
        """List routes with stops in line ID order without generating names."""
        snapshot = self.game.classifyWithCargo() if with_cargo else self.game.classify()
        return [dict(snapshot[line_id], lineId=line_id) for line_id in sorted(snapshot)]

    def preview_name(self, line_id: int) -> str:
        """Preview the suggested name without applying it."""
        return self.game.rename(line_id)

    def preview_names(self, line_ids) -> list[str]:
        """Request names in the supplied order and return them in line ID order."""
        names = {line_id: self.preview_name(line_id) for line_id in line_ids}
        return [names[line_id] for line_id in sorted(names)]

    def complete_preview(self, line_id: int, names: dict) -> list:
        """Preview the final line and return the full selection in line ID order."""
        by_id = {**names, line_id: self.preview_name(line_id)}
        return [by_id[i] for i in sorted(by_id)]

    def scan_lines(self) -> None:
        """Check changed line names and apply automatic colors when enabled."""
        self.game.tick()
