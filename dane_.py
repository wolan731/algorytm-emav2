import MetaTrader5 as mt5
import colorama as col
import polecnia
import pandas as pd

symbol = None
swiece_1min = None
swiece_30min = None




def dane_poczatkowe_1min(time_frame=mt5.TIMEFRAME_M1):
       global swiece_1min, symbol

       swiece_pobrane=mt5.copy_rates_from_pos(
       symbol,       
       time_frame,    
       0,    
       10000       
       )
       df = pd.DataFrame(swiece_pobrane)
       df["time"] = pd.to_datetime(df["time"], unit="s")
       df.set_index("time", inplace=True)

       swiece_1min = df

def dodaj_swiece_1min(time_frame=mt5.TIMEFRAME_M1): # wywolywac co mt.timeframe_m1
        global swiece_1min, symbol
        
        aktualna_swieca_zamknieta=mt5.copy_rates_from_pos(
        symbol,       
        time_frame,    
        0,    
        1        
         )

        new = pd.DataFrame(aktualna_swieca_zamknieta)
        new["time"] = pd.to_datetime(new["time"], unit="s")
        new.set_index("time", inplace=True)
        swiece_1min.loc[new.index[0]] = new.iloc[0]


def dane_poczatkowe_30min(time_frame=mt5.TIMEFRAME_M30):
       global swiece_30min, symbol
       swiece_pobrane=mt5.copy_rates_from_pos(
       symbol,       
       time_frame,    
       0,    
       10000         
       )
       df = pd.DataFrame(swiece_pobrane)
       df["time"] = pd.to_datetime(df["time"], unit="s")
       df.set_index("time", inplace=True)
       swiece_30min = df

def dodaj_swiece_30min(time_frame=mt5.TIMEFRAME_M30): # wywolywac co mt.timeframe_m1
        global swiece_30min, symbol
        aktualna_swieca_zamknieta=mt5.copy_rates_from_pos(
        symbol,       
        time_frame,    
        0,    
        1         
         )
        new = pd.DataFrame(aktualna_swieca_zamknieta)
        new["time"] = pd.to_datetime(new["time"], unit="s")
        new.set_index("time", inplace=True)
        swiece_30min.loc[new.index[0]] = new.iloc[0]

def dodaj_co_min_swieczki(time_frame=mt5.TIMEFRAME_M1,time_frame2=mt5.TIMEFRAME_M30):
    dodaj_swiece_1min(time_frame)
    dodaj_swiece_30min(time_frame2)

def init_dane(symbol_: str,time_frame=mt5.TIMEFRAME_M1,time_frame2=mt5.TIMEFRAME_M30):
    global symbol
    col.init(autoreset=True)
    polecnia.inicjalizacja()
    symbol=symbol_
    dane_poczatkowe_1min(time_frame)
    dane_poczatkowe_30min(time_frame2)
    #################################################
""" WCZYTYWNIE DANYCH Z swiece_1min oraz swiece_30min """
    #################################################

def get_zamkniecia_list_1min() -> list[float]:
    global swiece_1min
    return swiece_1min["close"].tolist()
def get_otwarcia_list_1min() -> list[float]:
    global swiece_1min
    return swiece_1min["open"].tolist()
def get_min_list_1min() -> list[float]:
    global swiece_1min
    return swiece_1min["low"].tolist()
def get_max_list_1min() -> list[float]:
    global swiece_1min
    return swiece_1min["high"].tolist()
def get_volume_list_1min() -> list[float]:
    global swiece_1min
    return swiece_1min["real_volume"].tolist()
def get_time_list_1min() -> list[float]:
    global swiece_1min
    return swiece_1min.index.tolist()

""" 30min """

def get_zamkniecia_list_30min() -> list[float]:
    global swiece_30min
    return swiece_30min["close"].tolist()

def get_otwarcia_list_30min() -> list[float]:
    global swiece_30min
    return swiece_30min["open"].tolist()

def get_min_list_30min() -> list[float]:
    global swiece_30min
    return swiece_30min["low"].tolist()

def get_max_list_30min() -> list[float]:
    global swiece_30min
    return swiece_30min["high"].tolist()

def get_volume_list_30min() -> list[float]:
    global swiece_30min
    return swiece_30min["real_volume"].tolist()