import sqlite3 as sq
import colorama
import zlecenie_config 
import MetaTrader5 as mt5
import BACK_TEST_DANE as dane_

def utworzbaze_zlecen():
    con=sq.connect("baza.db")
    cur=con.cursor()
    cur.execute("DROP TABLE IF EXISTS zlecenia;")  # nadpisanie
    qr="""CREATE TABLE IF NOT EXISTS zlecenia(
    id INTEGER,
    typ TEXT NOT NULL,
    take_profit FLOAT,
    stop_loss FLOAT,
    lot FLOAT,
    open_time TEXT NOT NULL,
    open_price FLOAT,
    win INTEGER,
    zyks_mozliwy FLOAT,
    strata_mozliwa FlOAT,
    realny_zysk_strata FlOAT,
    data_zamkniecia TEXT
  
    );"""
    cur.execute(qr)
    con.commit()
    con.close()

    

def insert_data(cur: sq.Cursor, id,typ,take_profit, stop_loss, lot, open_time,open_price, win,zyks_mozliwy,strata_mozliwa,realny_zysk_strata): # dodaje ticekt potem ze zlecenia
    qr = """
    INSERT INTO zlecenia (id,typ,take_profit, stop_loss, lot, open_time,open_price, win,zyks_mozliwy,strata_mozliwa,realny_zysk_strata)
    VALUES (?,?,?,?,?,?,?,?,?,?,?);
    """
    cur.execute(qr, (id,typ,take_profit, stop_loss, lot, str(open_time),open_price, win,zyks_mozliwy,strata_mozliwa,realny_zysk_strata))


def logi_zlecen(id,typ,take_profit,stop_loss,lot,open_time,open_price,win,zyks_mozliwy,strata_mozliwa,realny_zysk_strata):
    
    con=sq.connect("baza.db")
    cur=con.cursor()
    insert_data(cur,id,typ,take_profit,stop_loss,lot,open_time,open_price,win,zyks_mozliwy,strata_mozliwa,realny_zysk_strata)
    con.commit()
    con.close()
    



def sprawdz_dane():
    
    " " " pobiera dane z zlecenie_config - liste z ticektami wygenerowanymi przez mt5 ,potem dodaje dane swiadczoce o zysku do bazy danych " " "
    
    con=sq.connect("baza.db")
    cur=con.cursor()
    lista=zlecenie_config.ticket_glboal_list

    for i in lista:
        zlecenie=mt5.history_deals_get(i)
        if zlecenie is None:
            print(f"blad zelceni is none {zlecenie},{i}")
            continue
        print(zlecenie)
        if(zlecenie[0].profit>0):
            win=1
        else:
            win=0

        qr="""UPDATE zlecenia
            SET win = ?
            WHERE id = ?; """
        cur.execute(qr,(win,i))



    zlecenie_config.ticket_glboal_list.clear()
    con.commit()
    con.close()

    """"""""

def BACK_TEST_UPDATE(cur,win,id,realny_zysk_strata,data_zamkniecia):
        qr="""UPDATE zlecenia
            SET win = ?,realny_zysk_strata = ?,data_zamkniecia=?
            WHERE id = ?; """
        cur.execute(qr,(win,realny_zysk_strata,data_zamkniecia,id))
        



def BACK_TEST_SPRAWDZ_DANE(high, low, data_zamkniecia):

    con = sq.connect("baza.db")
    con.row_factory = sq.Row
    cur = con.cursor()

    lista_ticketow = zlecenie_config.ticket_glboal_list

    for id in lista_ticketow[:]:

        cur.execute("SELECT * FROM zlecenia WHERE id = ?", (id,))
        wynik = cur.fetchone()
        if not wynik:
            continue
       

        

        tp = float(wynik["take_profit"])
        sl = float(wynik["stop_loss"])

        

        if wynik["typ"] == "LONG":
            
            # konserwatywnie: najpierw SL
            if low <= sl:
                BACK_TEST_UPDATE(cur, -1, id,
                                 -float(wynik["strata_mozliwa"]),
                                 data_zamkniecia.isoformat())
                zlecenie_config.ticket_glboal_list.remove(id)
                print("ID:", id)
               
           

            elif high >= tp:
                BACK_TEST_UPDATE(cur, 1, id,
                                 float(wynik["zyks_mozliwy"]),
                                 data_zamkniecia.isoformat())
                zlecenie_config.ticket_glboal_list.remove(id)
                print("ID:", id)
               
               

        elif wynik["typ"] == "SHORT":

            if high >= sl:
                BACK_TEST_UPDATE(cur, -1, id,
                                 -float(wynik["strata_mozliwa"]),
                                 data_zamkniecia.isoformat())
                zlecenie_config.ticket_glboal_list.remove(id)
                print("ID:", id)
               
            

            elif low <= tp:
                BACK_TEST_UPDATE(cur, 1, id,
                                 float(wynik["zyks_mozliwy"]),
                                 data_zamkniecia.isoformat())
                zlecenie_config.ticket_glboal_list.remove(id)
                print("ID:", id)
                
             

    con.commit()
    con.close()


   
