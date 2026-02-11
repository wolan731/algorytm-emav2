import MetaTrader5 as mt5
import atexit
import argparse
import colorama as col
"zmiene globalne"
SYMBOL = "EURUSD" 
STOP_LOS_WARTOSC = 200
RR = 2.5
lot = 0.01
atr_mnoznik=2.2
atr_okres=50   
digits=None
wartosc_point=None
usd_per_price=None

def dodaj_zmienie_z_argparse():
    global SYMBOL,atr_okres
    

    try:
        parser = argparse.ArgumentParser()
        parser.add_argument("symbol",metavar="SYMBOL", type=str)
        args=parser.parse_args()
        SYMBOL=(args.symbol)
        print(col.Fore.GREEN + SYMBOL)
    except SystemExit:
        print("BLAD PARSER , USTAWIAM DOMYSLNY SYMBOL EURUSD")
        SYMBOL = "EURUSD"




    
    
  
    
  
   



def ustaw_zemienie(): #SYMBOL_ : str ,STOP_LOS_WARTOSC_ : int,RR_ : float,lot_ : float,atr_mnoznik_ : float,atr_okres_ : int
    global wartosc_point
    global usd_per_price
    global digits
    global SYMBOL

    


    

    info = mt5.symbol_info(SYMBOL)

    wartosc_point=info.point
    usd_per_price = info.trade_tick_value / info.trade_tick_size
    digits=info.digits
    




  
 




