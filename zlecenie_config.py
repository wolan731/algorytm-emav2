import MetaTrader5 as mt5
import sql_
import BACK_TEST_DANE as dane_
import polecnia
import colorama as col
import atexit
import config_programu
import random
import sqlite3 
from wskazniki import atr 

"zmiene globalne"

SYMBOL = None
STOP_LOS_WARTOSC = None #point
RR = None
lot = None
wartosc_point = None
usd_per_price = None
atr_mnoznik = None
digits = None
atr_okres=None

ticket_glboal_list=[] # tickat poprzedniaj pozycji - bedziemy sprawdzac czy zarobila czy nie zarobila 


def ticekt_gen():
    conn = sqlite3.connect("baza.db")
    cur = conn.cursor()

    while True:
        new_id = random.randint(1, 1_000_000)

        cur.execute("SELECT 1 FROM zlecenia WHERE id = ?", (new_id,))
        if cur.fetchone() is None:
            conn.close()
            return new_id


def aktualizacja_danych_config():
    global SYMBOL, STOP_LOS_WARTOSC, RR, lot, wartosc_point, usd_per_price, atr_mnoznik, digits,atr_okres
    SYMBOL = config_programu.SYMBOL
    STOP_LOS_WARTOSC = config_programu.STOP_LOS_WARTOSC
    RR = config_programu.RR
    lot = config_programu.lot
    wartosc_point= config_programu.wartosc_point
    usd_per_price=config_programu.usd_per_price
    atr_mnoznik=config_programu.atr_mnoznik
    digits=config_programu.digits 
    atr_okres=config_programu.atr_okres

   
def war_p():
    global wartosc_point
    wartosc_point=config_programu.usd_per_price
   


def sl_long(tick):
    global STOP_LOS_WARTOSC
    sl_atr = tick - atr(atr_okres)[-1] * atr_mnoznik
    #sl_zw = tick - (STOP_LOS_WARTOSC * wartosc_point)
    print("tick:", tick)
    print("ATR:", atr(atr_okres)[-1])
    print("wartosc_point:", wartosc_point)
    print("STOP_LOS_WARTOSC:", STOP_LOS_WARTOSC)
    print("sl_atr:", sl_atr)
  
  
    return sl_atr # atr popraw potem 

def take_profit_long(tick):
    global RR
    REWARD = abs(tick  - sl_long(tick)) * RR
    TP = tick + REWARD
    return TP

def sl_short(tick):
    global STOP_LOS_WARTOSC
    sl_atr = tick + atr(atr_okres)[-1] * atr_mnoznik
    #sl_zw = tick + (STOP_LOS_WARTOSC * wartosc_point)
    print("tick:", tick)
    print("ATR:", atr(atr_okres)[-1])
    print("wartosc_point:", wartosc_point)
    print("STOP_LOS_WARTOSC:", STOP_LOS_WARTOSC)
    
    print("sl_atr:", sl_atr)
    
  
    return sl_atr 

def take_profit_short(tick):
    global RR
    REWARD = abs(tick - sl_short(tick)) * RR
    TP = tick  - REWARD
    return TP

" stricte zlecenie , oblicznie wielkosci itd"
"""   zyski i straty    """

def calc_zysk(typ, tp):
    cena = dane_.get_zamkniecia_list_1min()[-1]
    print("GLOBAL lot =", lot)
    print("GLOBAL tp =", tp)
    print("GLOBAL cena =", cena)
    print("GLOBAL usd_per_price =", usd_per_price)
    if typ == "LONG":
        return abs(((tp - cena)) * usd_per_price * lot) # r ceny , roznica przy zmianie ceny o jeden 1.18 - > 2.18 * wilkosc naszego lotu 
    else:
        return abs(((cena - tp)) * usd_per_price * lot)


def calc_strate(typ, sl):
    cena = dane_.get_zamkniecia_list_1min()[-1]
    print("GLOBAL lot =", lot)
    print("GLOBAL sl =", sl)
    print("GLOBAL cena =", cena)
    print("GLOBAL usd_per_price =", usd_per_price)
    if typ == "LONG":
        return abs(((cena - sl)) * usd_per_price * lot)
    else:
        return abs(((sl - cena)) * usd_per_price * lot)

    "zlecenie "

def walidacja_danych(tick, result, request):
    print("=== REQUEST ===")
    for k, v in request.items():
        print(f"{k}: {v}")

    info = mt5.symbol_info(SYMBOL)
    if info is None:
        raise RuntimeError("SYMBOL INFO = NONE")

    lot = request["volume"]

    if lot < info.volume_min:
        raise RuntimeError(
            f"LOT < volume_min ({lot} < {info.volume_min})"
        )

    if result is None:
        print("=== ORDER_SEND RETURNED NONE ===")
        print("last_error:", mt5.last_error())
        raise RuntimeError("NO RESULT FROM MT5")

    print("=== RESULT ===")
    print(result)

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print("=== ORDER FAILED ===")
        print("retcode:", result.retcode)
        print("comment:", result.comment)
        print("request_id:", result.request_id)

        print("=== SYMBOL INFO ===")
        print("digits:", info.digits)
        print("point:", info.point)
        print("trade_stops_level (points):", info.trade_stops_level)
        print("min stop distance:", info.trade_stops_level * info.point)
        print("volume_min:", info.volume_min)
        print("volume_step:", info.volume_step)
        print("volume_max:", info.volume_max)

        if tick:
            print("bid:", tick.bid)
            print("ask:", tick.ask)
            print("spread (points):", (tick.ask - tick.bid) / info.point)

        raise RuntimeError("ORDER_SEND FAILED")

    print("=== ORDER EXECUTED OK ===")

    

    

    
def czyjedno():
    print("zlecenie ------------------------------------------------------------------------------------------------------------------------------------------------")
    print("123321")
    if mt5.positions_get(symbol=SYMBOL) != None:
      return bool (1)
    return bool (0)
   
    


def zlecenie(typ: str, ):

    global ticket_glboal_list,SYMBOL
    aktualizacja_danych_config()

    tick = dane_.get_zamkniecia_list_1min()[-1]
    
    if tick is None:
        raise RuntimeError("NO TICK")
   

    if (typ == "LONG"):
        sl = sl_long(tick)
        tp = take_profit_long(tick)
        order_type = mt5.ORDER_TYPE_BUY
        price=tick
    elif(typ=="SHORT"):
        sl = sl_short(tick)
        tp = take_profit_short(tick)
        order_type = mt5.ORDER_TYPE_SELL
        price=tick
    else:
        raise RuntimeError("ZLY TYP :(")
   
        
    
  
  
   
    #walidacja_danych(tick,result,request)
    print("walidaja ok")   
    

    ticket=ticekt_gen()
    

    
   

    sql_.logi_zlecen(ticket,typ,tp,sl,lot,dane_.get_time_list_1min()[-1],dane_.get_zamkniecia_list_1min()[-1],0,calc_zysk(typ,tp),calc_strate(typ,sl),0)
    ticket_glboal_list.append(ticket) # dodajemy ID aby sprawdzac je na koenic dzialania programu czy wygrane czy nie  
    
   
    




def nie_zrealizowane_id():
    print('wchodzi do pliku zlecenie')
    with open("nie_zrealizowane_id.txt","a",encoding="utf-8") as f:
        f.write(f"lol")
        for x in ticket_glboal_list:
            f.write(f"{x}\n")



"""
def risk_money_(sl: int):
    risk_money = mt5.account_info().balance * 0.01  # pieniadze_na_koncie*1% # do poprawy kiedy indziej
    lot = risk_money / sl * 100000
    return round(lot, 6)
"""


