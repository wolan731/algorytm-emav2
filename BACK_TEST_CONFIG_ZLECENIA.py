import MetaTrader5 as mt5
from pandas.io import sql
import sql_
import BACK_TEST_DANE as dane_
import polecnia
import colorama as col
import sqlite3
import random


def ticekt():
    conn = sqlite3.connect("baza.db")
    cur = conn.cursor()

    pol = "SELECT id FROM zlecenia"
    id = 0

    cur.execute(pol)
    wyniki = [row[0] for row in cur.fetchall()]
    conn.close()

    for i in wyniki:
        id = random.randint(0, 10000)
        if id != i:
            break

    return id


# zmiene globalne
STOP_LOS_WARTOSC = 20
RR = 2.5

# jesli zeminie stop los i rr to nagle ilosc tranzajkcji sie nizeminia
# a to wplu ie powino miec

ticket_glboal_list = []  # tickat poprzedniaj pozycji - bedziemy sprawdzac czy zarobila czy nie zarobila
lot = 0.01


def sl_long(symbol: str):
    global STOP_LOS_WARTOSC
    return dane_.get_zamkniecia_list_1min()[-1] - STOP_LOS_WARTOSC * 0.0001


def take_profit_long(symbol: str):
    global RR
    REWARD = abs(dane_.get_zamkniecia_list_1min()[-1] - sl_long(symbol)) * RR
    TP = dane_.get_zamkniecia_list_1min()[-1] + REWARD
    return TP


def sl_short(symbol: str):
    global STOP_LOS_WARTOSC
    return dane_.get_zamkniecia_list_1min()[-1] + STOP_LOS_WARTOSC * 0.0001


def take_profit_short(symbol: str):
    global RR
    REWARD = abs(dane_.get_zamkniecia_list_1min()[-1] - sl_short(symbol)) * RR
    TP = dane_.get_zamkniecia_list_1min()[-1] - REWARD
    return TP


# stricte zlecenie , oblicznie wielkosci itd
def czy_jedno_zlecenie():
    if (mt5.positions_total()) == 0:
        return True
    return False


def calc_zysk(typ, tp, sl):
    cena = dane_.get_zamkniecia_list_1min()[-1]
    print("GLOBAL lot =", lot)

    if typ == "LONG":
        return abs(((tp - cena) / 0.0001) * 10 * lot)
    else:
        return abs(((cena - tp) / 0.0001) * 10 * lot)


def calc_strate(typ, tp, sl):
    cena = dane_.get_zamkniecia_list_1min()[-1]
    print("GLOBAL lot =", lot)

    if typ == "LONG":
        return abs(((cena - sl) / 0.0001) * 10 * lot)
    else:
        return abs(((sl - cena) / 0.0001) * 10 * lot)


def zlecenie(typ: str, symbol: str):
    global ticket_glboal_list

    tick = mt5.symbol_info_tick(symbol)

    if typ == "LONG":
        sl = sl_long(symbol)
        tp = take_profit_long(symbol)
        order_type = mt5.ORDER_TYPE_BUY
        price = dane_.get_zamkniecia_list_1min()[-1] + 0.0002

    if typ == "SHORT":
        sl = sl_short(symbol)
        tp = take_profit_short(symbol)
        order_type = mt5.ORDER_TYPE_SELL
        price = dane_.get_zamkniecia_list_1min()[-1] - 0.0002

    print(
        f"zamkneice ostatnie => {dane_.get_zamkniecia_list_1min()[-1]} "
        f"czas zamkneica dla 1 min: {dane_.get_time_list_1min()[-1]}, \n"
        f"cena zamkniecia dla 30 min: {dane_.get_zamkniecia_list_30min()[-1]}, "
        f"czas : {dane_.get_time_list_30min()[-1]}"
    )

    bilet = ticekt()

    sql_.logi_zlecen(
        bilet,
        typ,
        round(tp, 5),
        round(sl, 5),
        round(lot, 5),
        dane_.get_time_list_1min()[-1],
        round(dane_.get_zamkniecia_list_1min()[-1], 5),
        0,
        round(calc_zysk(typ, tp, sl), 5),
        round(calc_strate(typ, tp, sl), 5),
        0
    )

    # dodajemy ID aby sprawdzac je na koenic dzialania programu czy wygrane czy nie
    ticket_glboal_list.append(bilet)

    sql_.BACK_TEST_SPRAWDZ_DANE(ticket_glboal_list, dane_.get_zamkniecia_list_1min()[-1])
