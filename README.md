# DroppedNeedle Edition Auto-Merger Plugin

A lifecycle plugin for [DroppedNeedle](https://github.com/DroppedNeedle/DroppedNeedle) that prevents `409 Conflict` errors when switching editions or downloading missing bonus tracks.

## Overview

When upgrading an album edition (e.g., Standard to Deluxe) or acquiring stray bonus tracks via slskd, DroppedNeedle often downloads files into a secondary folder, creating two competing `local_albums` records under the same MusicBrainz Release Group.

This plugin hooks into DroppedNeedle's background lifecycle to:
1. **Intercept Completed Downloads (`on_download_completed`):** Automatically moves downloaded tracks into the primary album folder if an album for that Release Group already exists.
2. **Auto-Prune Ghost Records (`on_pre_scan_reconciliation`):** Cleans up stale database rows pointing to missing directories before scans run, preventing locked 409 states.

## Directory Structure

```text
droppedneedle-edition-merger/
├── plugin.json          # Manifest and event hook mappings
├── __init__.py          # Module exports
├── merger.py            # Event hook implementations
├── requirements.txt     # Python dependencies
└── README.md            # Documentation

