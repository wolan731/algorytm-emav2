# -*- coding: cp1250 -*-

import MetaTrader5 as mt5
import colorama as col
import polecnia
import pandas as pd
from datetime import datetime


"""
Dane backtest
"""
BACK_30_min_swieczki = None
BACK_1_min_swieczki = None

OKNO = 100

BACK_30_min_swieczki_DO_PRZKAZANIA = None
BACK_1_min_swieczki_DO_PRZKAZANIA = None

iterator_1min = 0
iterator_30min = 0


"""
Polecenia do wyciągania danych z:
BACK_30_min_swieczki_DO_PRZKAZANIA
BACK_1_min_swieczki_DO_PRZKAZANIA
"""


def get_zamkniecia_list_1min() -> list[float]:
    return BACK_1_min_swieczki_DO_PRZKAZANIA["close"].tolist()


def get_otwarcia_list_1min() -> list[float]:
    return BACK_1_min_swieczki_DO_PRZKAZANIA["open"].tolist()


def get_min_list_1min() -> list[float]:
    return BACK_1_min_swieczki_DO_PRZKAZANIA["low"].tolist()


def get_max_list_1min() -> list[float]:
    return BACK_1_min_swieczki_DO_PRZKAZANIA["high"].tolist()


def get_volume_list_1min() -> list[float]:
    return BACK_1_min_swieczki_DO_PRZKAZANIA["real_volume"].tolist()


def get_time_list_1min():
    return BACK_1_min_swieczki_DO_PRZKAZANIA.index.tolist()


# ----------------------------------------------------


def get_zamkniecia_list_30min() -> list[float]:
    return BACK_30_min_swieczki_DO_PRZKAZANIA["close"].tolist()


def get_otwarcia_list_30min() -> list[float]:
    return BACK_30_min_swieczki_DO_PRZKAZANIA["open"].tolist()


def get_min_list_30min() -> list[float]:
    return BACK_30_min_swieczki_DO_PRZKAZANIA["low"].tolist()


def get_max_list_30min() -> list[float]:
    return BACK_30_min_swieczki_DO_PRZKAZANIA["high"].tolist()


def get_volume_list_30min() -> list[float]:
    return BACK_30_min_swieczki_DO_PRZKAZANIA["real_volume"].tolist()


def get_time_list_30min():
    return BACK_30_min_swieczki_DO_PRZKAZANIA.index.tolist()


"""
Polecenia do wkładania danych do backtest
"""


def BACK_TEST_DANE_DO_SWIECZEK(
    time_frame: int = mt5.TIMEFRAME_M30,
    time_frame2: int = mt5.TIMEFRAME_M1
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
    global BACK_30_min_swieczki, BACK_1_min_swieczki, symbol

    # --- M30 ---
    swiece_pobrane = mt5.copy_rates_from_pos(symbol, time_frame, 0, 200)
    df = pd.DataFrame(swiece_pobrane)
    print(df)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df.set_index("time", inplace=True)
    BACK_30_min_swieczki = df

    # --- M1 ---
    swiece_pobrane_1_min = mt5.copy_rates_from_pos(symbol, time_frame2, 0, 6000)
    df = pd.DataFrame(swiece_pobrane_1_min)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df.set_index("time", inplace=True)
    BACK_1_min_swieczki = df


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
    global BACK_30_min_swieczki, idx_m30, idx_m30_start

    idx_m30 = BACK_30_min_swieczki.index.get_indexer(
        [BACK_1_min_swieczki.index[OKNO]],
        method="bfill"
    )[0]

    idx_m30_start = max(0, idx_m30 - OKNO)


def BACK_SWIECZKI_PODSTAWOWE():
    global BACK_1_min_swieczki_DO_PRZKAZANIA
    global BACK_30_min_swieczki_DO_PRZKAZANIA
    global iterator_1min, iterator_30min

    BACK_1_min_swieczki_DO_PRZKAZANIA = BACK_1_min_swieczki.iloc[:OKNO]
    iterator_1min = OKNO

    # czas końca okna M1
    t_end_m1 = BACK_1_min_swieczki_DO_PRZKAZANIA.index[-1]

    # bierz tylko M30 <= t_end_m1 (żeby nie było przyszłości)
    BACK_30_min_swieczki_DO_PRZKAZANIA = (
        BACK_30_min_swieczki.loc[BACK_30_min_swieczki.index <= t_end_m1]
        .tail(OKNO)
    )

    # iterator_30min = następna świeca w pełnym BACK_30_min_swieczki po ostatniej użytej
    last_m30_time = BACK_30_min_swieczki_DO_PRZKAZANIA.index[-1]
    iterator_30min = BACK_30_min_swieczki.index.get_loc(last_m30_time) + 1


def BACK_ITERACUJNE_DODAWANIE():
    global BACK_1_min_swieczki_DO_PRZKAZANIA
    global BACK_30_min_swieczki_DO_PRZKAZANIA
    global iterator_1min, iterator_30min

    if iterator_1min >= len(BACK_1_min_swieczki):
        quit()
        return False

    # dodaj M1
    nowa_m1 = BACK_1_min_swieczki.iloc[[iterator_1min]]
    BACK_1_min_swieczki_DO_PRZKAZANIA = pd.concat(
        [BACK_1_min_swieczki_DO_PRZKAZANIA, nowa_m1]
    )
    iterator_1min += 1

    # czas aktualny (ostatni M1)
    t_m1 = BACK_1_min_swieczki_DO_PRZKAZANIA.index[-1]

    # dokładaj M30 dopóki masz zaległe świece M30 <= t_m1
    while iterator_30min < len(BACK_30_min_swieczki):
        t_next_m30 = BACK_30_min_swieczki.index[iterator_30min]

        if t_next_m30 <= t_m1:
            nowa_m30 = BACK_30_min_swieczki.iloc[[iterator_30min]]
            BACK_30_min_swieczki_DO_PRZKAZANIA = pd.concat(
                [BACK_30_min_swieczki_DO_PRZKAZANIA, nowa_m30]
            )
            iterator_30min += 1
        else:
            break

    return True


def BACKTEST_init_dane(
    symbol_: str,
    time_frame: int = mt5.TIMEFRAME_M1,
    time_frame2: int = mt5.TIMEFRAME_M30
) -> None:
    global symbol

    polecnia.inicjalizacja()
    symbol = symbol_

    BACK_TEST_DANE_DO_SWIECZEK()
    BACK_ZNAJDZ_INDEX_SWIECZKI_30min()
    BACK_SWIECZKI_PODSTAWOWE()
