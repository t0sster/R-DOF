"""Check dataset partitions before generating training windows."""

from collections.abc import Iterable, Mapping

from .schema import SequenceId


def validate_splits(splits: Mapping[str, Iterable[SequenceId]]) -> None:
    """Keep all scenarios and takes of a route in the same partition."""
    assigned = {}
    seen = set()
    for split, sequences in splits.items():
        for sequence in sequences:
            route = (sequence.map_name, sequence.route_id)
            previous = assigned.setdefault(route, split)
            if previous != split:
                raise ValueError(f"Route {route} occurs in both {previous} and {split}")
            if sequence in seen:
                raise ValueError(f"Duplicate sequence: {sequence.relative_path}")
            seen.add(sequence)
