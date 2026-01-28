import MetaTrader5 as mt5
import colorama as col
from datetime import datetime, timedelta ,timezone
import time
import random as rd
import uuid
import hashlib


def inicjalizacja():
    if not mt5.initialize():
        print(col.Fore.RED+ "initialize() failed, error code = " + str(mt5.last_error()))
        quit()
    print(col.Fore.GREEN+"zalagowno na mt5")

def wait_until_next_minute():
    now = datetime.now()
    next_minute = (now + timedelta(minutes=1)).replace(second=0, microsecond=0)
    sleep_time = (next_minute - now).total_seconds()
    time.sleep(sleep_time)

def londondon_newyork():
     now_utc = datetime.now(timezone.utc)
     hour_utc = now_utc.hour
     return 8 <= hour_utc < 21

def random(): #ndanie unikango id
    return rd.randint(10000, 99999)



def mt5_connected_():
    info = mt5.terminal_info()
    if(info.connected!=None):
        return True
    print(col.Fore.RED+f"blad polcznia internetowego")
    quit()

    
