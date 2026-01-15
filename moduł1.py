import sqlite3 as sq
import colorama


def utworzbaze_zlecen(cur : sq.Cursor):
    qr="""CRETE TABLE IF NOT EXISTS zlecenia(
    id INTIGER,
    take_profit FLOAT,
    stop_loss FLOAT,
    lot FLOAT,
    time TEXT NOT NULL,
    win INTIGER,
    )"""
    cur.execute(qr)



def logi_zlecen():
    con=sq.connect("baza.db")
    cur=con.cursor()
    utworzbaze_zlecen(cur)

