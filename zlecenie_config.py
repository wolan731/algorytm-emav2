import MetaTrader5 as mt5
import dane_
import polecnia
import colorama as col



STOP_LOS_WARTOSC = 10
RR = 2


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



def risk_money_(sl: int):
    risk_money = mt5.account_info().balance * 0.01  # pieniadze_na_koncie*1% # do poprawy kiedy indziej
    lot = risk_money / sl * 100000
    return round(lot, 6)


def zlecenie(typ: str, symbol: str):
    tick = mt5.symbol_info_tick(symbol)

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
        "magic": polecnia.random(),
        "comment": "TEST",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK,
    }

    result = mt5.order_send(request)

    if result is None:
        raise RuntimeError(col.Fore.RED+f"modify order_send None: {mt5.last_error()}")

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        raise RuntimeError(col.Fore.RED+f"Modify rejected retcode={result.retcode}, result={result}")