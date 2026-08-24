"""
DroppedNeedle Edition Auto-Merger Plugin
Consolidates split album downloads into the canonical album directory.
"""

from .edition_merger.merger import EditionMergerPlugin

__all__ = ["EditionMergerPlugin"]
__version__ = "1.0.0"