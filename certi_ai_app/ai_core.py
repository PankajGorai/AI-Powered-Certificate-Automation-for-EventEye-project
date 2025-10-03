import re
from typing import Tuple


def normalize_name(raw_name: str) -> Tuple[str, bool]:
	"""Return a cleaned display name and whether changes were made.

	Heuristics:
	- Trim whitespace
	- Collapse multiple spaces
	- Title-case while preserving common particles
	"""
	name = raw_name.strip()
	name = re.sub(r"\s+", " ", name)
	original = name
	name = name.title()
	# Preserve particles (simple heuristic)
	particles = {"of", "and", "or", "da", "de", "del", "von", "van", "bin", "al"}
	parts = [p if p.lower() in particles else p for p in name.split(" ")]
	cleaned = " ".join(parts)
	return cleaned, cleaned != original

