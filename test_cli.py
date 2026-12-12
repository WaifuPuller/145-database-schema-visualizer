import unittest
import sqlite3
from main import schema,render
from pathlib import Path


class Tests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.executescript(Path('sample.sql').read_text())

    def test_keys(self):
        t=schema(self.db)
        self.assertIn(('author_id','authors','id'),t['books']['keys'])
        self.assertEqual(len(t),3)

    def test_private(self):
        self.db.execute("INSERT INTO authors VALUES(1,'secret-value')")
        self.assertNotIn('secret-value',render(schema(self.db)))

    def test_escape(self):
        self.db.execute('CREATE TABLE "</script>" ("column" TEXT)')
        self.assertNotIn('"</script>"',render(schema(self.db)))
