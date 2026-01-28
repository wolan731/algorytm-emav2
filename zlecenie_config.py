import MetaTrader5 as mt5
import sql_
import BACK_TEST_DANE as dane_
import polecnia
import colorama as col


"zmiene globalne"
STOP_LOS_WARTOSC = 10
RR = 2
ticket_glboal_list=[] # tickat poprzedniaj pozycji - bedziemy sprawdzac czy zarobila czy nie zarobila 


def sl_long(symbol : str):
    global STOP_LOS_WARTOSC
    return  mt5.symbol_info_tick(symbol).ask - STOP_LOS_WARTOSC * 0.0001

def take_profit_long(symbol : str):
    global RR
    REWARD = abs(mt5.symbol_info_tick(symbol).ask  - sl_long(symbol)) * RR
    TP = mt5.symbol_info_tick(symbol).ask + REWARD
    return TP

def sl_short(symbol : str):
    global STOP_LOS_WARTOSC
    return mt5.symbol_info_tick(symbol).bid + STOP_LOS_WARTOSC * 0.0001

def take_profit_short(symbol : str):
    global RR
    REWARD = abs(mt5.symbol_info_tick(symbol).bid - sl_short(symbol)) * RR
    TP = mt5.symbol_info_tick(symbol).bid  - REWARD
    return TP

" stricte zlecenie , oblicznie wielkosci itd"


def czy_jedno_zlecenie():
    if((mt5.positions_total())==0):
        return True
    return False 

def zlecenie(typ: str, symbol: str):
    global ticket_glboal_list
    tick = mt5.symbol_info_tick(symbol)

    if(czy_jedno_zlecenie()==0 or typ==None):
        return 

    if (typ == "LONG"):
        sl = sl_long(symbol)
        tp = take_profit_long(symbol)
        order_type = mt5.ORDER_TYPE_BUY
        price=tick.ask

    if (typ == "SHORT"):
        sl = sl_short(symbol)
        tp = take_profit_short(symbol)
        order_type = mt5.ORDER_TYPE_SELL
        price=tick.bid

    lot = 0.01

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": order_type,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,  # w zaleznosci od zmianosci - mala 15,srednai 20,duza 30-50 news
        "magic": 1001,
        "comment": "TEST",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK,
    }

    result = mt5.order_send(request)
   
    ticket=result.order

    if ticket is None:
            print("order_send() zwrocil None")
            print("last_error:", mt5.last_error())
            return

    if result.retcode != mt5.TRADE_RETCODE_DONE:
            print("Blad zlecenia:", result.retcode)
            print("comment:", result.comment)
            return

    print(f"ticket {ticket}")

    
    

    if result is None:
        raise RuntimeError(col.Fore.RED+f"modify order_send None: {mt5.last_error()}")

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        raise RuntimeError(col.Fore.RED+f"Modify rejected retcode={result.retcode}, result={result}")

    print("blad tu")
    sql_.logi_zlecen(ticket,typ,tp,sl,lot,dane_.get_time_list_1min()[-1],0)
    print("blad tu - jendak nie")
    ticket_glboal_list.attend(ticket) # dodajemy ID aby sprawdzac je na koenic dzialania programu czy wygrane czy nie  






"""
def risk_money_(sl: int):
    risk_money = mt5.account_info().balance * 0.01  # pieniadze_na_koncie*1% # do poprawy kiedy indziej
    lot = risk_money / sl * 100000
    return round(lot, 6)
"""


