from datetime import timezone,datetime
from sys import flags
import BACK_TEST_DANE as dane_
import polecnia
import colorama
import MetaTrader5 as mt5
import pandas as pd
import numpy as np

import zlecenie_config

'''
sma,ema,def
'''


def sma(okres :int,zamknica : list ):
    sma=0
    for i in zamknica[:okres]:
        sma=sma+i
    sma=sma/okres
    return sma

def ema_(okres: int, zamknica: list,co=0) -> list[float | None]:
    ema_list = [None] * (okres - 1)

    ema = sma(okres, zamknica)
    ema_list.append(ema)

    alfa = 2 / (1 + okres)

    
    for i in zamknica[okres:]:
        ema = (i * alfa) + (ema * (1 - alfa))
        ema_list.append(ema)
    
    return ema_list
    

''' oblicznie wskanikow '''
''' oblicznie wskanikow '''
rezim_stan_price_zmiena=None
rezim_stan_zmiena=None
rezim_30_cross_zmiena=None
price_vs_ema_1_zmiena=None
ema_vs_ema_zmiena=None
'''                     '''
def rezim_30_price(okres :int):
    global rezim_stan_price_zmiena
    zamkniecia=dane_.get_zamkniecia_list_30min()
    ema=ema_(okres,zamkniecia)
    if(ema[-2]<zamkniecia[-2] and ema[-1]>zamkniecia[-1]):
        rezim_stan_price_zmiena="SHORT"
        return rezim_stan_price_zmiena
    if(ema[-2]>zamkniecia[-2] and ema[-1]<zamkniecia[-1]):
        rezim_stan_price_zmiena="LONG"
        return rezim_stan_price_zmiena
   
    return rezim_stan_price_zmiena


def rezim_30_stan(okres :int,okres2 :int):
    global rezim_stan_zmiena
    ema_50=ema_(okres,dane_.get_zamkniecia_list_30min())
    ema_20=ema_(okres2,dane_.get_zamkniecia_list_30min())
    print("xxxxxxxxxxxxxxxxxxxxxxxx")
    print('30 min war:')
    print(ema_50[-1])
    print(ema_20[-1])
    print("xxxxxxxxxxxxxxxxxxxxxxxx")
    print(dane_.get_zamkniecia_list_30min()[-1])
    print(dane_.get_zamkniecia_list_30min()[-2])
    if(ema_50[-1]>ema_20[-1]):
        rezim_stan_zmiena="SHORT"
        return rezim_stan_zmiena
    if(ema_50[-1]<ema_20[-1]):
        rezim_stan_zmiena="LONG"
        return rezim_stan_zmiena
    return None

def rezim_30_cross(okres: int, okres2: int):



    ema_50 = ema_(okres, dane_.get_zamkniecia_list_30min(), 1)
    ema_20 = ema_(okres2, dane_.get_zamkniecia_list_30min(), 1)

    prev_20, prev_50 = ema_20[-2], ema_50[-2]
    curr_20, curr_50 = ema_20[-1], ema_50[-1]

    if prev_20 <= prev_50 and curr_20 > curr_50:
        return "LONG"

    if prev_20 >= prev_50 and curr_20 < curr_50:
        return "SHORT"
    return None

def price_vs_ema_1min(okres):
    global price_vs_ema_1_zmiena

    ema=ema_(okres,dane_.get_zamkniecia_list_1min())
    zamkniecie=dane_.get_zamkniecia_list_1min()[-1]
    zamkniecie_prew=dane_.get_zamkniecia_list_1min()[-2]
    if(zamkniecie_prew<=ema[-2] and zamkniecie>ema[-1] ):
       
        price_vs_ema_1_zmiena="LONG"
        return price_vs_ema_1_zmiena
    if(zamkniecie_prew>=ema[-2] and zamkniecie<ema[-1] ):
        
        price_vs_ema_1_zmiena="SHORT"
        return price_vs_ema_1_zmiena
    return price_vs_ema_1_zmiena

def ema_vs_ema(okres1 : int ,okres2:int) -> str:
    global ema_vs_ema_zmiena

    ema_1 = ema_(okres1, dane_.get_zamkniecia_list_1min())  # wolniejsza
    ema_2 = ema_(okres2, dane_.get_zamkniecia_list_1min())  # szybsza
    print('xxxxxxxxxxxxxxxxxxxxxxxx')
    print(f"wartosc ostatniej sw {dane_.get_zamkniecia_list_1min()[-1]}")
    print('xxxxxxxxxxxxxxxxxxxxxxxx')
    print(f"ema 50 {ema_1[-1]}")
    print(f"ema 20  {ema_2[-1]}")
    print('xxxxxxxxxxxxxxxxxxxxxxxx')
    if (ema_2[-2] <= ema_1[-2] and ema_2[-1] > ema_1[-1]):
        ema_vs_ema_zmiena="LONG"
        return ema_vs_ema_zmiena

    if (ema_2[-2] >= ema_1[-2] and ema_2[-1] < ema_1[-1]):
        ema_vs_ema_zmiena="SHORT"
        return ema_vs_ema_zmiena
    return ema_vs_ema_zmiena

def londondon_newyork():
     now_utc = dane_.get_time_list_1min()[-1]
     if 8 <= now_utc.hour < 21:
         
         return True;
     
     return False;

def atr(okres : int): 
    lista_tr=tr()
    atr_p=(1/okres)* sum(lista_tr[:okres])
    atr_list=[]
    atr_list.append(atr_p)
    for x in lista_tr[okres:]:
        atr_list.append((atr_list[-1]*(okres-1)+x)/okres)
    return atr_list



def tr():
    h = dane_.get_max_list_1min()
    l = dane_.get_min_list_1min()
    c = dane_.get_zamkniecia_list_1min()
    lista_tr=[]
  
    for i in range (1,len(c)):
        lista_tr.append(
            max(
            h[i]-l[i],
            abs(h[i]-c[i-1]),
            abs(l[i]-c[i-1])
            )
            )

    return lista_tr
    



def drow_down():
    dd=mt5.account_info().equity


def volume_filter(look_back=20, ratio=1.2):
    # Sprawdza, czy aktualny wolumen jest wiêkszy od œredniej z ostatnich `look_back` œwiec
    # pomno¿onej przez `ratio` (detekcja volume spike / filtr momentum).
    volumes = dane_.get_volume_list_1min()

    if len(volumes) < look_back + 1:
        return False

    window = volumes[-look_back-1:-1]
    avg = sum(window) / look_back

    return (volumes[-1] > avg * ratio)


def atr_filter(okres=7,okres_sma=25):
    atr_list = atr(okres)
    if len(atr_list) < okres_sma:
      print("za mala")
      quit()
      return False
    atr_current = atr_list[-1]
    atr_sma = sum(atr_list[-okres_sma:]) / okres_sma
    if atr_current < atr_sma * 0.9:
        return False
    return True

def brak_zlecnia_stop():
    # jesli 0 to gramy jesli zero nie puszczaczmy zlecenia 
    stop1 = 1 
    stop2 = 1
    stop3 = 1
    stop1 = londondon_newyork()
    stop2 = atr_filter()
    stop3=  volume_filter()
    stop=min(stop1,stop2,stop3)
    return bool(stop)