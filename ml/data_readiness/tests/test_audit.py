import sqlite3

from ml.data_readiness.audit import inspect_bag, timing


def test_timing_flags_and_counts():
    t=timing([0,100000000,200000000,500000000,500000000])
    assert t['rate_hz']==10
    assert t['nonincreasing_intervals']==1
    assert t['gaps_over_1_5_median']==1


def test_inventory_reads_sqlite_without_mutation(tmp_path):
    p=tmp_path/'test.db3'
    with sqlite3.connect(p) as db:
        db.execute('CREATE TABLE topics(id INTEGER,name TEXT,type TEXT)')
        db.execute('CREATE TABLE messages(id INTEGER,topic_id INTEGER,timestamp INTEGER,data BLOB)')
        db.execute("INSERT INTO topics VALUES (1,'/sensor','custom/msg/Value')")
        db.executemany('INSERT INTO messages VALUES (?,1,?,?)',[(i,i*100000000,b'x') for i in range(3)])
    before=p.read_bytes();result=inspect_bag(p,False)
    assert result['topics'][0]['storage_timing']['count']==3
    assert p.read_bytes()==before


def test_lfs_pointer_detected(tmp_path):
    p=tmp_path/'pointer.db3';p.write_text('version https://git-lfs.github.com/spec/v1\n')
    assert 'LFS' in inspect_bag(p)['error']
