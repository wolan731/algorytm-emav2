#polecnia.py
import MetaTrader5 as mt5
import colorama as col
from datetime import datetime, timedelta ,timezone
import time
import random as rd
import zlecenie_config 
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



def random():
   return  random.randint(1, 10000000)


"""""""""""""""""""""""           zapisywanie przy wyjsciu               """""""""""""""""""""""""""""""""""""""""""""

    
    
