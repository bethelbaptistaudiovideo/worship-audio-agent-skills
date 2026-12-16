"""Read the Sounding.Board project model without opening REAPER."""

from pathlib import Path

from sounding_board.reaper.session import ReaperSessionParser


def session(project: Path):
    if project.suffix.lower() != ".rpp":
        raise ValueError("Select a saved REAPER .rpp file")
    parsed = ReaperSessionParser().parse(project)
    if not parsed.tracks:
        raise ValueError("No tracks found. Verify the saved project in REAPER")
    routing = parsed.routing
    return {
        "project": str(parsed.project_path),
        "markers": [m.model_dump() for m in parsed.markers],
        "buses": [
            {
                "number": b.track_index + 1,
                "name": b.track_name,
                "role": b.bus,
                "members": [i + 1 for i in b.member_track_indices],
                "evidence": b.evidence,
            }
            for b in routing.inferred_buses
        ],
        "routing_notes": [
            {"number": i.track_index + 1, "name": i.track_name, "reason": i.reason}
            for i in [*routing.orphan_tracks, *routing.ambiguous_routing]
        ],
        "tracks": [
            {
                "number": track.index + 1,
                "name": track.name,
                "media": len(track.media_items),
                "missing": [
                    str(i.file_path) for i in track.media_items if not i.file_path.is_file()
                ],
            }
            for track in parsed.tracks
        ],
    }
