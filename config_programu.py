import MetaTrader5 as mt5
import atexit
"zmiene globalne"
SYMBOL = "EURUSD" 
STOP_LOS_WARTOSC = 20
RR = 2.5
lot = 0.01
atr_mnoznik=1.5
atr_okres=7
digits=None
wartosc_pipsa=None
usd_per_price=None
def ustaw_zemienie():
    global wartosc_pipsa,usd_per_price,digits
    info = mt5.symbol_info(SYMBOL)
    wartosc_pipsa=info.point
    usd_per_price = info.trade_tick_value / info.trade_tick_size
    digits=info.digits

  
 




