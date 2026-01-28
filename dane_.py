
import MetaTrader5 as mt5
import colorama as col
import polecnia
import pandas as pd
from datetime  import datetime 


"""dane podstawowe z meta treader 5
dane dziela sie na :
1) 1 minutowe ladowane na poczatku (1000) i dodawne co minute (czego pilnuje funkcja wait_until next min w petli glownej w main() do swiece_1min typu pd.DataFrame
2) 30 minutowe ladowane na poczatku (1000) i dodawne co 30 min  do swiece_1min typu pd.DataFrame
dodaj_co_min_swieczki-obie funkcje wywolywane sa tutaj
"""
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
    if(datetime.now().minute in (0,30)):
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

""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
""" dane back test """

BACK_30_min_swieczki=None
BACK_1_min_swieczki=None


BACK_START_TIME_1_min=None # obliczamy czas od ktorego - zaczynamy iterowac po zmienych 

OKNO=1000

BACK_30_min_swieczki_DO_PRZKAZANIA=None
BACK_1_min_swieczki_DO_PRZKAZANIA=None

WINDOW=1000

iterator_1min=0
iterator_30min_do_RESET=0
iterator_30min=0







def BACK_TEST_DANE_DO_SWIECZEK(
    time_frame: int = mt5.TIMEFRAME_M30,
    time_frame2: int = mt5.TIMEFRAME_M1
) -> None:
        """
        Pobiera dane historyczne swiec z MT5 do backtestu.

        Funkcja:
        - pobiera swiece M30 (do filtrow / rezimu rynku),
        - pobiera swiece M1 (do iteracji wejsc),
        - konwertuje czas na DatetimeIndex,
        - zapisuje dane do globalnych DataFrame:
            BACK_30_min_swieczki
            BACK_1_min_swieczki

        Parametry:
        ----------
        time_frame : int
            Timeframe dla swiec wyzszego rzedu (domyslnie M30).

        time_frame2 : int
            Timeframe dla swiec wejsciowych (domyslnie M1).
        """
        global BACK_30_min_swieczki,BACK_1_min_swieczki, symbol
        swiece_pobrane=mt5.copy_rates_from_pos(
        symbol,       
        time_frame,    
        1,    
        70000         
        )
        df = pd.DataFrame(swiece_pobrane)
        df["time"] = pd.to_datetime(df["time"], unit="s")
        df.set_index("time", inplace=True)
        BACK_30_min_swieczki = df
     
        """"""
        swiece_pobrane_1_min=mt5.copy_rates_from_pos(
        symbol,       
        time_frame2,    
        1,    
        70000         
        )
        df = pd.DataFrame(swiece_pobrane_1_min)
        df["time"] = pd.to_datetime(df["time"], unit="s")
        df.set_index("time", inplace=True)
        BACK_1_min_swieczki = df


def BACK_ZNAJDZ_INDEX_SWIECZKI_30min() -> None:
    """
    Przycina dane M1 do wspolnego czasu startowego z M30.

    Funkcja:
    - usuwa wszystkie swiece M1 wczesniejsze niż BACK_START_TIME_30_min,
    - zapewnia synchronizacje czasową M1 ↔ M30,
    - eliminuje look-ahead bias w backtescie.

    Modyfikuje:
    -----------
    BACK_1_min_swieczki (globalnie)
    """
    global BACK_30_min_swieczki,idx_m30,idx_m30_start

    idx_m30 = BACK_30_min_swieczki.index.get_loc(
    BACK_1_min_swieczki.index[OKNO],
    method="bfill"
    )
    idx_m30_start = max(0, idx_m30 - OKNO)

    
    

  



def BACK_SWIECZKI_PODSTAWOWE():
    global BACK_1_min_swieczki_DO_PRZKAZANIA,BACK_30_min_swieczki_DO_PRZKAZANIA,BACK_1_min_swieczki_DO_PRZKAZANIA,BACK_30_min_swieczki_DO_PRZKAZANIA,iterator_1min, iterator_30min,idx_m30_start

    BACK_1_min_swieczki_DO_PRZKAZANIA = (
        BACK_1_min_swieczki.iloc[:OKNO]
    )
    
    BACK_30_min_swieczki_DO_PRZKAZANIA = (
        BACK_30_min_swieczki.iloc[
            idx_m30_start : idx_m30_start + OKNO
        ]
    )

    iterator_1min=OKNO #ustawiamy na nastpna swieczke
    iterator_30min=idx_m30_start + OKNO

def BACK_ITERACUJNE_DODAWANIE():
    global BACK_1_min_swieczki_DO_PRZKAZANIA,BACK_30_min_swieczki_DO_PRZKAZANIA,iterator_1min,iterator_30min,idx_m30_start
    
    if iterator_1min >= len(BACK_1_min_swieczki): #//koniec dnaych
        return False

    nowa_m1 = BACK_1_min_swieczki.iloc[[iterator_1min]]
    BACK_1_min_swieczki_DO_PRZKAZANIA = pd.concat(
        [BACK_1_min_swieczki_DO_PRZKAZANIA, nowa_m1]
    )
    print("dodano 1 min ")

    iterator_1min+=1

    if iterator_1min % 30 == 0:
        if iterator_30min < len(BACK_30_min_swieczki):
            nowa_m30 = BACK_30_min_swieczki.iloc[[iterator_30min]]
            BACK_30_min_swieczki_DO_PRZKAZANIA = pd.concat(
                [BACK_30_min_swieczki_DO_PRZKAZANIA, nowa_m30]
            )
            print("dodano 30 min ")
            iterator_30min += 1
  
    
    
    

def BACKTEST_init_dane(symbol_: str,time_frame: int = mt5.TIMEFRAME_M1,time_frame2: int = mt5.TIMEFRAME_M30) -> None:


    global symbol
    polecnia.inicjalizacja()
    symbol=symbol_
    BACK_TEST_DANE_DO_SWIECZEK()
    BACK_ZNAJDZ_INDEX_SWIECZKI_30min()
    BACK_SWIECZKI_PODSTAWOWE()
