import argparse
import json
import sqlite3
from pathlib import Path
from contextlib import closing


def schema(db):
    tables={}
    db.execute('PRAGMA trusted_schema=OFF')
    names=db.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite\\_%' ESCAPE '\\' ORDER BY name")
    for name, in names:
        columns=db.execute('SELECT name,type,pk FROM pragma_table_xinfo(?) WHERE hidden!=1',(name,)).fetchall()
        keys=db.execute('SELECT "from","table","to" FROM pragma_foreign_key_list(?)',(name,)).fetchall()
        tables[name]=dict(columns=columns,keys=keys)
    # SQLite matches ASCII identifiers without regard to case.
    def canonical(text):
        return text.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))
    lookup={canonical(name):name for name in tables}
    for table in tables.values():
        table['keys']=[(src,lookup.get(canonical(dst),dst),col) for src,dst,col in table['keys']]
    return tables


def render(tables):
    template=Path(__file__).with_name('diagram.html').read_text(encoding='utf8')
    return template.replace('SCHEMA_JSON',json.dumps(json.dumps(tables)).replace('<',r'\u003c'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description='Render an offline SQLite diagram')
    p.add_argument('database',help='SQLite file or :demo:')
    p.add_argument('output',type=Path)
    args=p.parse_args()
    try:
        demo=args.database==':demo:'
        uri=':memory:' if demo else Path(args.database).resolve().as_uri()+'?mode=ro'
        with closing(sqlite3.connect(uri,uri=True)) as db:
            if demo:
                db.executescript(Path(__file__).with_name('sample.sql').read_text())
            page=render(schema(db))
        with args.output.open('x',encoding='utf8') as out:
            out.write(page)
    except (OSError,sqlite3.Error) as exc:
        p.error(str(exc))
