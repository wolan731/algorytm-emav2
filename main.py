

import polecnia
import MetaTrader5 as mt5
import colorama as col
import dane_ 
import wskazniki
import zlecenie_config 
import sql_
import time
import os
import config_programu
import atexit
import sys
import signal

col.init(autoreset=True)




licznik_Debug=0
sygnal=None

def main():
    global licznik_Debug,sygnal
    FLAGA_DO_BRAKU_ZLECENIA = 0  # start: mozna wejsc
   
    while True:
        
        
        polecnia.wait_until_next_minute()
        print(config_programu.usd_per_price)
        sql_.sprawdz_dane()
        dane_.dodaj_co_min_swieczki()

        stan = wskazniki.rezim_30_stan(50,20)
        pricevsema = wskazniki.price_vs_ema_1min(20)
        emavsema = wskazniki.ema_vs_ema(50, 20)
        


        print(col.Fore.LIGHTCYAN_EX + f"stan 30 min = {stan}")
        print(col.Fore.LIGHTCYAN_EX + f"price_vs_ema_1min = {pricevsema}")
        print(col.Fore.LIGHTCYAN_EX + f"ema_vs_ema(50,20) = {emavsema}")
        print(col.Fore.LIGHTCYAN_EX + f"atr(7) = {wskazniki.atr(7)[-1]}")
        zlecenie_config.war_p()
        #print(col.Fore.LIGHTCYAN_EX + f"{dane_.get_zamkniecia_list_1min()[-1]}")
        print(f"licznik : {licznik_Debug}")
        
        

  

        sygnal = (stan == pricevsema == emavsema )

        if sygnal and FLAGA_DO_BRAKU_ZLECENIA == 0:
            print("wchodzi \n")
            FLAGA_DO_BRAKU_ZLECENIA = 1
            zlecenie_config.zlecenie(emavsema)

        #  Reset flagi dopiero jak sygnal zniknie
        elif not sygnal:
            FLAGA_DO_BRAKU_ZLECENIA = 0

        licznik_Debug += 1

       

def shutdown(sig, frame):
    print("Graceful shutdown...")
    zlecenie_config.nie_zrealizowane_id()
    mt5.shutdown()
    sys.exit(0)       


if __name__ == "__main__":
    print(os.getcwd())
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
    sql_.utworzbaze_zlecen()
    
    polecnia.inicjalizacja()
    SYMBOL=config_programu.SYMBOL
    
    dane_.init_dane(SYMBOL)
    
    config_programu.ustaw_zemienie()
    print("tu")
    main()
    
