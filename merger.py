import os
import glob
import shutil
import sqlite3
import logging

logger = logging.getLogger("droppedneedle.plugins.edition_merger")

class EditionMergerPlugin:
    def __init__(self, app_context, config):
        self.context = app_context
        self.config = config
        self.db_path = self.context.get("db_path", "/config/library.db")

    def on_download_completed(self, task_data):
        """
        Triggered when slskd finishes writing downloaded files.
        Checks if the target release group already has an active local directory.
        """
        release_group_mbid = task_data.get("release_group_mbid")
        download_path = task_data.get("download_path")

        if not release_group_mbid or not download_path or not os.path.exists(download_path):
            return

        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        # Check if an existing primary album folder already exists for this Release Group
        cur.execute(
            "SELECT id, path FROM local_albums WHERE release_group_mbid = ? ORDER BY id ASC LIMIT 1",
            (release_group_mbid,)
        )
        existing_album = cur.fetchone()

        if existing_album:
            primary_id, primary_path = existing_album
            if os.path.abspath(download_path) != os.path.abspath(primary_path):
                logger.info(f"[Plugin] Merging stray download {download_path} into primary album {primary_path}")
                
                # Move incoming audio files straight into the primary folder
                for ext in ("*.flac", "*.mp3", "*.m4a", "*.wav", "*.ogg"):
                    for file in glob.glob(os.path.join(download_path, ext)):
                        dest = os.path.join(primary_path, os.path.basename(file))
                        shutil.move(file, dest)

                # Clean up staging directory
                try:
                    if not os.listdir(download_path):
                        os.rmdir(download_path)
                except OSError:
                    pass

        conn.close()

    def on_pre_scan_reconciliation(self, scan_context):
        """
        Triggered before indexing starts. Purges orphaned local_album records
        that point to non-existent directories.
        """
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT id, path FROM local_albums")
        rows = cur.fetchall()

        for album_id, path in rows:
            if not os.path.exists(path):
                logger.info(f"[Plugin] Pruning orphaned local_album {album_id} ({path})")
                cur.execute("DELETE FROM local_tracks WHERE album_id = ?", (album_id,))
                cur.execute("DELETE FROM local_albums WHERE id = ?", (album_id,))

        conn.commit()
        conn.close()