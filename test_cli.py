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

    def test_case_and_generated_columns(self):
        self.db.execute('CREATE TABLE reviews(book_id INTEGER REFERENCES BOOKS(id), twice AS (book_id*2))')
        graph=schema(self.db)
        self.assertEqual(graph['reviews']['keys'],[('book_id','books','id')])
        self.assertIn('twice',[c[0] for c in graph['reviews']['columns']])

    def test_reserved_js_name(self):
        self.db.execute('CREATE TABLE "__proto__" (value INTEGER)')
        self.assertIn('__proto__',schema(self.db))
        self.assertIn('JSON.parse(',render(schema(self.db)))

    def test_cli_does_not_overwrite(self):
        import subprocess,sys,tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'diagram.html'
            cmd=[sys.executable,'main.py',':demo:',out]
            subprocess.run(cmd,check=True)
            original=out.read_bytes()
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
            self.assertEqual(out.read_bytes(),original)
