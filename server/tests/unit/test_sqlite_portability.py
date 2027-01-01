"""SQLite ingestion must work without importing the native Tantivy package."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from yantra_server.knowledge.index.sqlite_lexical import SQLiteLexicalIndex
from yantra_server.knowledge.index.tokens import tokenize


class OfflineSearch(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.index = SQLiteLexicalIndex(Path(temp.name))
        with patch.dict("sys.modules", {"tantivy": None}):
            for key in ("b", "a", "old", "other"):
                self.index.add(
                    chunk_id=key, document_id=key, collection_id="B" if key == "other" else "A",
                    title="Manual", text="Pump P-101A", tags=["P-101A"], doc_type="pdf",
                    page=5, section="Pumps", is_latest=key != "old",
                )
            self.index.commit()

    def test_tag_and_metadata(self):
        self.assertEqual(tokenize("P-101A"), ["p-101a", "p", "101a"])
        rows = self.index.search("P-101A", collections=["A"])
        self.assertEqual([r[0] for r in rows], ["a", "b"])
        self.assertEqual(rows[0][2]["page"], 5)

    def test_history_and_delete(self):
        self.assertEqual(len(self.index.search("pump", latest_only=False)), 4)
        self.index.delete_document("a")
        self.assertEqual([r[0] for r in self.index.search("pump", collections=["A"])], ["b"])

    def test_boundaries(self):
        self.assertEqual(self.index.search("!!!"), [])
        self.assertEqual(self.index.search("pump", limit=0), [])
        self.assertEqual(len(self.index.search("pump", limit=1)), 1)
