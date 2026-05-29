import sqlite3
import math
from datetime import datetime


DB = "baza.db"
TABLE = "zlecenia"


# =========================
# PARSOWANIE DAT
# =========================

def parse_datetime(dt_str):
    if dt_str is None:
        return None

    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%dT%H:%M:%S",
        "%d.%m.%Y %H:%M:%S",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue

    raise ValueError(f"Nieznany format daty: {dt_str}")


# =========================
# ANALIZA CZASU TRWANIA POZYCJI
# =========================

def policz_krotkie_pozycje(closed_rows, minuty=10):

    licznik = 0
    czasy = []

    for r in closed_rows:
        open_time = parse_datetime(r["open_time"])
        close_time = parse_datetime(r["data_zamkniecia"])

        if not open_time or not close_time:
            continue

        diff = (close_time - open_time).total_seconds() / 60

        if diff < 0:
            continue

        czasy.append(diff)

        if diff < minuty:
            licznik += 1

    sredni_czas = sum(czasy) / len(czasy) if czasy else 0

    return licznik, sredni_czas


# =========================
# METRYKI
# =========================

def compute_drawdown(values):
    equity = 0
    peak = 0
    max_dd = 0

    for v in values:
        equity += v
        peak = max(peak, equity)
        dd = peak - equity
        max_dd = max(max_dd, dd)

    return max_dd


def compute_streaks(values):
    max_win_streak = 0
    max_loss_streak = 0
    w = l = 0

    for v in values:
        if v > 0:
            w += 1
            l = 0
        else:
            l += 1
            w = 0

        max_win_streak = max(max_win_streak, w)
        max_loss_streak = max(max_loss_streak, l)

    return max_win_streak, max_loss_streak


# =========================
# MAIN
# =========================

def main():

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute(f"SELECT * FROM {TABLE}")
    rows = cur.fetchall()

    closed = []
    open_ = []

    for r in rows:
        if r["win"] == 0:
            open_.append(r)
        else:
            closed.append(r)

    if not closed:
        print("BRAK ZAMKNIĘTYCH TRANSAKCJI")
        return

    # =========================
    # R-MULTIPLE
    # =========================

    R = [float(r["win"]) for r in closed]

    total = len(R)
    wins = sum(1 for x in R if x > 0)
    losses = sum(1 for x in R if x < 0)

    winrate = wins / total * 100
    profit_R = sum(R)

    avg_win_R = sum(x for x in R if x > 0) / wins if wins else 0
    avg_loss_R = abs(sum(x for x in R if x < 0) / losses) if losses else 0

    expectancy_R = (winrate / 100) * avg_win_R - \
                   (1 - winrate / 100) * avg_loss_R

    gross_win_R = sum(x for x in R if x > 0)
    gross_loss_R = abs(sum(x for x in R if x < 0))
    profit_factor_R = gross_win_R / gross_loss_R if gross_loss_R else 0

    max_dd_R = compute_drawdown(R)
    max_win_streak, max_loss_streak = compute_streaks(R)

    # =========================
    # REALNY PnL
    # =========================

    PnL = [float(r["realny_zysk_strata"]) for r in closed]

    profit_money = sum(PnL)

    wins_money = [x for x in PnL if x > 0]
    losses_money = [x for x in PnL if x < 0]

    avg_win_money = sum(wins_money) / len(wins_money) if wins_money else 0
    avg_loss_money = abs(sum(losses_money) / len(losses_money)) if losses_money else 0

    gross_win_money = sum(wins_money)
    gross_loss_money = abs(sum(losses_money))
    profit_factor_money = gross_win_money / gross_loss_money if gross_loss_money else 0

    expectancy_money = (
        (len(wins_money) / total) * avg_win_money -
        (len(losses_money) / total) * avg_loss_money
    )

    max_dd_money = compute_drawdown(PnL)

    mean = profit_money / total
    variance = sum((x - mean) ** 2 for x in PnL) / total
    std = math.sqrt(variance)
    sharpe = mean / std if std != 0 else 0

    # =========================
    # ANALIZA CZASU TRWANIA
    # =========================

    krotkie, sredni_czas = policz_krotkie_pozycje(closed, minuty=10)

    # =========================
    # RAPORT
    # =========================

    print("\n===== RAPORT FULL =====\n")

    print(f"Wszystkie: {len(rows)}")
    print(f"Zamknięte: {total}")
    print(f"Otwarte: {len(open_)}")

    print("\n===== R-MULTIPLE =====\n")

    print(f"TP: {wins}")
    print(f"SL: {losses}")
    print(f"Winrate: {winrate:.2f}%")
    print(f"Profit (R): {profit_R:.2f}")
    print(f"Expectancy (R): {expectancy_R:.3f}")
    print(f"Profit Factor (R): {profit_factor_R:.2f}")
    print(f"Max Drawdown (R): {max_dd_R:.2f}")
    print(f"Max win streak: {max_win_streak}")
    print(f"Max loss streak: {max_loss_streak}")

    print("\n===== REALNY PnL =====\n")

    print(f"Profit: {profit_money:.2f}")
    print(f"Expectancy: {expectancy_money:.4f}")
    print(f"Profit Factor: {profit_factor_money:.2f}")
    print(f"Max Drawdown: {max_dd_money:.2f}")
    print(f"Sharpe: {sharpe:.3f}")

    print("\n===== ANALIZA CZASU TRWANIA =====\n")

    print(f"Pozycje trwające < 10 min: {krotkie}")
    print(f"Średni czas trwania pozycji (min): {sredni_czas:.2f}")

    conn.close()


if __name__ == "__main__":
    main()
