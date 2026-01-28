
import pandas as pd
import numpy as np
import string
import json
import time
import datetime
import logging
import polecnia
import MetaTrader5 as mt5
import colorama as col
import BACK_TEST_DANE as dane_ # do zmiany
import wskazniki
import BACK_TEST_CONFIG_ZLECENIA as zlecenie_config # do zmiany
import sql_
import time


col.init(autoreset=True)

SYMBOL = "EURUSD"
licznik_Debug=0
sygnal=0
def main():
    global licznik_Debug,sygnal
    BACK_TEST_FLAGA_DO_BRAKU_ZLECENIA = 0  # start: mozna wejsc

    while True:
        polecnia.mt5_connected_()
        #  Wejscie tylko raz dopoki sygnal trwa
        if sygnal and BACK_TEST_FLAGA_DO_BRAKU_ZLECENIA == 0:
            print("wchodzi \n")
            BACK_TEST_FLAGA_DO_BRAKU_ZLECENIA = 1
            zlecenie_config.zlecenie(emavsema, SYMBOL)

        #  Reset flagi dopiero jak sygnal zniknie
        elif not sygnal:
            BACK_TEST_FLAGA_DO_BRAKU_ZLECENIA = 0

        
        #sql_.sprawdz_dane()
        dane_.BACK_ITERACUJNE_DODAWANIE()

        stan = wskazniki.rezim_30_stan(50, 20)
        pricevsema = wskazniki.price_vs_ema_1min(50)
        emavsema = wskazniki.ema_vs_ema(50, 20)

        print(col.Fore.LIGHTCYAN_EX + f"stan 30 min = {stan}")
        print(col.Fore.LIGHTCYAN_EX + f"price_vs_ema_1min = {pricevsema}")
        print(col.Fore.LIGHTCYAN_EX + f"ema_vs_ema(50,20) = {emavsema}")
        print(licznik_Debug)

        licznik_Debug += 1

        sygnal = (stan == pricevsema == emavsema)

        


if __name__ == "__main__":
    sql_.utworzbaze_zlecen()
    dane_.BACKTEST_init_dane(SYMBOL)
    polecnia.inicjalizacja()
    main()
