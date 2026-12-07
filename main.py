"""BTC Ledger trend bot (btc-ledger/v1): selective trend entry + pyramid + guard.

Per asset: buy 20% of holdings when EMA12 > EMA48 and the 6h return exceeds
+1.5%; add 20% once when price is 2% above the entry fill. Only exit is the
equity guard: holdings 2% below peak -> sell all, pause buys 24 steps.
Score = final BTC x (1 - worst drawdown), so no whipsaw exits. Integer math
only (deterministic); stdlib only. One candle line in, one decision out.
"""
import json
import sys

STEP = 900000
FAST, SLOW = 12, 48
RET_N, RET_MIN_NUM, RET_MIN_DEN = 24, 1015, 1000
BUY, ADD = 20, 20
ADD_NUM, ADD_DEN = 102, 100
GUARD_NUM, GUARD_DEN = 98, 100
LOCKOUT = 24
PBTC = 10 ** 12
HOLD = '{"action":"hold"}'


def val(q, p):
    return q * p // PBTC


def after_fee(x):
    return x * 9970 // 10000


class Bot:
    def __init__(self):
        self.cash = PBTC
        self.qty = {}
        self.latest = {}
        self.pend = []  # [asset, side, amount]
        self.peak = PBTC
        self.step = -1
        self.locked = -1
        self.st = {}  # asset -> [ema_f, ema_s, hist, held, pend_t, entry_px, added]

    def equity(self):
        e = self.cash
        for a, q in self.qty.items():
            if q:
                e += val(q, self.latest[a])
        return e

    def fill(self, a, o):
        for p in list(self.pend):
            if p[0] != a:
                continue
            self.pend.remove(p)
            if p[1] == "buy":
                q = after_fee(p[2]) * PBTC // o
                if q:
                    self.cash -= p[2]
                    self.qty[a] = self.qty.get(a, 0) + q
            else:
                self.cash += after_fee(val(p[2], o))
                self.qty[a] = self.qty.get(a, 0) - p[2]

    def buy(self, a, pct):
        w = self.equity() * pct // 100
        wait = sum(p[2] for p in self.pend if p[1] == "buy")
        if w <= 0 or w > self.cash - wait:
            return False
        self.pend.append([a, "buy", w])
        return True

    def sell(self, a):
        s = sum(p[2] for p in self.pend if p[1] == "sell" and p[0] == a)
        left = self.qty.get(a, 0) - s
        if left <= 0:
            return False
        w = self.equity()
        q = w * PBTC // self.latest[a]
        if not q:
            return False
        self.pend.append([a, "sell", q if q < left else left])
        return True

    def decide(self, line):
        try:
            c = json.loads(line)
            a, t = c["asset"], c["t"]
            o, k = int(c["open"]), int(c["close"])
            if not isinstance(a, str) or type(t) is not int or o <= 0 or k <= 0:
                return HOLD
        except Exception:
            return HOLD
        st = self.st.setdefault(a, [None, None, [], False, None, None, False])
        if t // STEP != self.step:
            self.step = t // STEP
        self.latest[a] = k
        self.fill(a, o)
        e = self.equity()
        if e > self.peak:
            self.peak = e
        p = st[4]
        if p is not None and t == p[1] + STEP:
            st[3] = p[0] == "buy"
            if p[0] == "buy" and st[5] is None:
                st[5] = o
        st[4] = None
        h = st[2]
        h.append(k)
        f, s = st[0], st[1]
        f = k if f is None else f + 2 * (k - f) // (FAST + 1)
        s = k if s is None else s + 2 * (k - s) // (SLOW + 1)
        st[0], st[1] = f, s
        if e * GUARD_DEN < self.peak * GUARD_NUM:
            self.locked = self.step + LOCKOUT
            if st[3] and self.sell(a):
                st[4] = ("sell", t)
                st[5] = None
                st[6] = False
                return '{"action":"sell","pct":100}'
            return HOLD
        if self.step < self.locked:
            return HOLD
        if not st[3] and f > s and len(h) > RET_N and k * RET_MIN_DEN > h[-RET_N - 1] * RET_MIN_NUM:
            if self.buy(a, BUY):
                st[4] = ("buy", t)
                return '{"action":"buy","pct":20}'
            return HOLD
        if st[3] and not st[6] and st[5] and k * ADD_DEN > st[5] * ADD_NUM:
            st[6] = True
            if self.buy(a, ADD):
                st[4] = ("buy", t)
                return '{"action":"buy","pct":20}'
        return HOLD


def main():
    b = Bot()
    out = sys.stdout
    for raw in sys.stdin.buffer:
        out.write(b.decide(raw.decode("utf-8", "replace").rstrip("\r\n")) + "\n")
        out.flush()


main()
