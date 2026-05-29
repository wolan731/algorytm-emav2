# -*- coding: cp1250 -*-

import MetaTrader5 as mt5
import colorama as col
import polecnia
import pandas as pd
from datetime import datetime
import config_programu

"""
Dane backtest
Zmieniono nazwy globali: zamiast 30/1min używane są
- BACK_WIEKSZY_TF_SWIECZKI_g  (większy timeframe)
- BACK_MNIEJSZY_TF_SWIECZKI_g (mniejszy timeframe)
oraz ich warianty "_DO_PRZKAZANIA_g" i iteratory z suffixem "_g".
Logika niezmieniona — tylko nazwy globali.
"""
BACK_WIEKSZY_TF_SWIECZKI_g = None
BACK_MNIEJSZY_TF_SWIECZKI_g = None

OKNO = 100

BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g = None
BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g = None

iterator_mniejszy_tf_g = 0
iterator_wiekszy_tf_g = 0


"""
Polecenia do wyciągania danych z:
BACK_30_min_swieczki_DO_PRZKAZANIA
BACK_1_min_swieczki_DO_PRZKAZANIA
"""


def get_zamkniecia_list_1min() -> list[float]:
    return BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["close"].tolist()


def get_otwarcia_list_1min() -> list[float]:
    return BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["open"].tolist()


def get_min_list_1min() -> list[float]:
    return BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["low"].tolist()


def get_max_list_1min() -> list[float]:
    return BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["high"].tolist()


def get_volume_list_1min() -> list[float]:
    return BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["tick_volume"].tolist()


def get_time_list_1min():
    return BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g.index.tolist()


# ----------------------------------------------------


def get_zamkniecia_list_30min() -> list[float]:
    return BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["close"].tolist()


def get_otwarcia_list_30min() -> list[float]:
    return BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["open"].tolist()


def get_min_list_30min() -> list[float]:
    return BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["low"].tolist()


def get_max_list_30min() -> list[float]:
    return BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["high"].tolist()


def get_volume_list_30min() -> list[float]:
    return BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g["real_volume"].tolist()


def get_time_list_30min():
    return BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g.index.tolist()


"""
Polecenia do wkładania danych do backtest
"""


def BACK_TEST_DANE_DO_SWIECZEK(
    time_frame: int = mt5.TIMEFRAME_H4,
    time_frame2: int =  mt5.TIMEFRAME_M30
) -> None:
    """
    Pobiera dane historyczne świec z MT5 do backtestu.

    Funkcja:
    - pobiera świece M30 (do filtrów / reżimu rynku),
    - pobiera świece M1 (do iteracji wejść),
    - konwertuje czas na DatetimeIndex,
    - zapisuje dane do globalnych DataFrame:
      BACK_30_min_swieczki
      BACK_1_min_swieczki

    Parametry:
    ----------
    time_frame : int
        Timeframe dla świec wyższego rzędu (domyślnie M30).
    time_frame2 : int
        Timeframe dla świec wejściowych (domyślnie M1).
    """
    global BACK_WIEKSZY_TF_SWIECZKI_g, BACK_MNIEJSZY_TF_SWIECZKI_g, symbol

    # --- WIEKSZY TF ---
    swiece_pobrane = mt5.copy_rates_from_pos(symbol, time_frame, 0,  1000)
    df = pd.DataFrame(swiece_pobrane)

    df["time"] = pd.to_datetime(df["time"], unit="s")
    df.set_index("time", inplace=True)
    BACK_WIEKSZY_TF_SWIECZKI_g = df

    # --- MNIEJSZY TF ---
    swiece_pobrane_mniejszy = mt5.copy_rates_from_pos(symbol, time_frame2, 0, 8000)
    df = pd.DataFrame(swiece_pobrane_mniejszy)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df.set_index("time", inplace=True)
    BACK_MNIEJSZY_TF_SWIECZKI_g = df


def BACK_ZNAJDZ_INDEX_SWIECZKI_30min() -> None:
    """
    Przycina dane M1 do wspólnego czasu startowego z M30.

    Funkcja:
    - usuwa wszystkie świece M1 wcześniejsze niż BACK_START_TIME_30_min,
    - zapewnia synchronizację czasową M1 <-> M30,
    - eliminuje look-ahead bias w backteście.

    Modyfikuje:
    -----------
    BACK_1_min_swieczki (globalnie)
    """
    global BACK_WIEKSZY_TF_SWIECZKI_g, idx_m30, idx_m30_start

    idx_m30 = BACK_WIEKSZY_TF_SWIECZKI_g.index.get_indexer(
        [BACK_MNIEJSZY_TF_SWIECZKI_g.index[OKNO]],
        method="bfill"
    )[0]
    print(len(BACK_WIEKSZY_TF_SWIECZKI_g))
    print((BACK_WIEKSZY_TF_SWIECZKI_g.iloc[-1]))
    idx_m30_start = max(0, idx_m30 - OKNO)
    print(idx_m30_start)


def BACK_SWIECZKI_PODSTAWOWE():
    global BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g
    global BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g
    global iterator_mniejszy_tf_g, iterator_wiekszy_tf_g

    BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g = BACK_MNIEJSZY_TF_SWIECZKI_g.iloc[:OKNO]
    iterator_mniejszy_tf_g = OKNO

    # czas końca okna mniejszego TF
    t_end_mniejszy = BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g.index[-1]

    # bierz tylko większy TF <= t_end_mniejszy (żeby nie było przyszłości)
    BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g = (
        BACK_WIEKSZY_TF_SWIECZKI_g.loc[BACK_WIEKSZY_TF_SWIECZKI_g.index <= t_end_mniejszy]
        .tail(OKNO)
    )
    print(BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g)
    # iterator_wiekszy_tf_g = następna świeca w pełnym BACK_WIEKSZY_TF_SWIECZKI_g po ostatniej użytej
    last_wiekszy_time = BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g.index[-1]
    iterator_wiekszy_tf_g = BACK_WIEKSZY_TF_SWIECZKI_g.index.get_loc(last_wiekszy_time) + 1


def BACK_ITERACUJNE_DODAWANIE():
    global BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g
    global BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g
    global iterator_mniejszy_tf_g, iterator_wiekszy_tf_g

    if iterator_mniejszy_tf_g >= len(BACK_MNIEJSZY_TF_SWIECZKI_g):
        quit()
        return False

    # dodaj mniejszy TF
    nowy_mniejszy = BACK_MNIEJSZY_TF_SWIECZKI_g.iloc[[iterator_mniejszy_tf_g]]
    BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g = pd.concat(
        [BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g, nowy_mniejszy]
    )
    iterator_mniejszy_tf_g += 1

    # czas aktualny (ostatni mniejszy TF)
    t_mniejszy = BACK_MNIEJSZY_TF_SWIECZKI_DO_PRZKAZANIA_g.index[-1]

    # dokładaj większy TF dopóki masz zaległe świece większego TF <= t_mniejszy
    while iterator_wiekszy_tf_g < len(BACK_WIEKSZY_TF_SWIECZKI_g):
        t_next_wiekszy = BACK_WIEKSZY_TF_SWIECZKI_g.index[iterator_wiekszy_tf_g]

        if t_next_wiekszy <= t_mniejszy:
            nowy_wiekszy = BACK_WIEKSZY_TF_SWIECZKI_g.iloc[[iterator_wiekszy_tf_g]]
            BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g = pd.concat(
                [BACK_WIEKSZY_TF_SWIECZKI_DO_PRZKAZANIA_g, nowy_wiekszy]
            )
            iterator_wiekszy_tf_g += 1
        else:
            break

    return True


def BACKTEST_init_dane(
   
    time_frame: int = mt5.TIMEFRAME_M1,
    time_frame2: int = mt5.TIMEFRAME_M30
) -> None:
    global symbol

    polecnia.inicjalizacja()
    symbol = config_programu.SYMBOL

    BACK_TEST_DANE_DO_SWIECZEK()
    BACK_ZNAJDZ_INDEX_SWIECZKI_30min()
    BACK_SWIECZKI_PODSTAWOWE()
