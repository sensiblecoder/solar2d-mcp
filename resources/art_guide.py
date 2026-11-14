"""
solar2d://art-model-guide resource - which art model to use for which job (docs/art-model-guide.md).
"""

from pathlib import Path

from mcp.types import Resource

RESOURCE = Resource(
    uri="solar2d://art-model-guide",
    name="Art model guide",
    mimeType="text/markdown",
    description="Which image model to use for which art job (gpt-image vs FLUX.3), with the tells for when one has gone wrong",
)

_DOC = Path(__file__).resolve().parent.parent / "docs" / "art-model-guide.md"


def read() -> str:
    """Read the guide from docs/ so the markdown stays the single source."""
    return _DOC.read_text(encoding="utf-8")
