# -*- coding: cp1250 -*-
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
import dane_
import wskazniki
import zlecenie_config

# import login_ECT  # jeśli nieużywane – lepiej zostawić zakomentowane

col.init(autoreset=True)

SYMBOL = "EURUSD"





def main():
    while(1):
          polecnia.wait_until_next_minute()
          dane_.dodaj_co_min_swieczki()
          stan=wskazniki.rezim_30_stan(50,20) # na 30 min
          pricevsema=wskazniki.price_vs_ema_1min(50) # na 1 min
          emavsema=wskazniki.ema_vs_ema(50,20) # na 1 min
          print(col.Fore.LIGHTCYAN_EX+f"stan 30 min = {stan}")
          print(col.Fore.LIGHTCYAN_EX+f"price_vs_ema_1min = {pricevsema}")
          print(col.Fore.LIGHTCYAN_EX+f"ema_vs_ema(50,20) = {emavsema}")
          if (stan == pricevsema and pricevsema == emavsema):
              print("XD weszlo")
              zlecenie_config.zlecenie(emavsema,SYMBOL)

             
           
          
       




if __name__ == "__main__":
    dane_.init_dane(SYMBOL)
    polecnia.inicjalizacja()
    main()
