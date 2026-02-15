

import polecnia
import MetaTrader5 as mt5
import colorama as col
import BACK_TEST_DANE as dane_ 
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
    FLAGA_DO_BRAKU_ZLECENIA = 1  # start: mozna wejsc
   
    while True:
        
        
        # polecnia.wait_until_next_minute()
        
        
        dane_.BACK_ITERACUJNE_DODAWANIE()
        high = dane_.get_max_list_1min()[-1]
        low  = dane_.get_min_list_1min()[-1]
        sql_.BACK_TEST_SPRAWDZ_DANE(high, low,dane_.get_time_list_1min()[-1])

        stan = wskazniki.rezim_30_stan(50,20)
        pricevsema = wskazniki.price_vs_ema_1min(12)
        emavsema = wskazniki.ema_vs_ema(21, 9)

        


        print(col.Fore.LIGHTCYAN_EX + f"stan 30 min = {stan}")
        print(col.Fore.LIGHTCYAN_EX + f"price_vs_ema_1min = {pricevsema}")
        print(col.Fore.LIGHTCYAN_EX + f"ema_vs_ema(50,20) = {emavsema}")
        print(col.Fore.LIGHTCYAN_EX + f"atr({config_programu.atr_okres}) = {wskazniki.atr(config_programu.atr_okres)[-1]}")
        zlecenie_config.war_p()
        #print(col.Fore.LIGHTCYAN_EX + f"{dane_.get_zamkniecia_list_1min()[-1]}")
        print(f"licznik : {licznik_Debug}")
        
        

  

        sygnal = (stan == pricevsema == emavsema )

        if   sygnal and FLAGA_DO_BRAKU_ZLECENIA == 0 and wskazniki.brak_zlecnia_stop() == 1 :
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
    polecnia.inicjalizacja()
    print(os.getcwd())
    print("LAUNCHER PID:", os.getpid())
    

    

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)



    config_programu.dodaj_zmienie_z_argparse()
    config_programu.ustaw_zemienie()

    print( f"usd per price {config_programu.usd_per_price}")
    print( f"digits {config_programu.digits}")


    sql_.utworzbaze_zlecen()
    
    
   
   
    
    dane_.BACKTEST_init_dane(config_programu.SYMBOL)
   
    try:
        main()
    except Exception as e:
        import traceback
        print("blad krytyczny:", e)
        traceback.print_exc()
    input("blokada an koniec")
    
