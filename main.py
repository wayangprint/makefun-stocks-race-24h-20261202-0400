"""Early-DCA Berbobot + Hold untuk make.fun stocks-race-24h-20261202-0400.

Strategi: beli bertahap (DCA) 10 putaran, satu putaran tiap 30 bar, pada
seq 0, 30, 60, ..., 270, lalu HOLD sampai harness men-flatten di akhir
jendela. Per putaran per aset (dalam quote units; 1 USDC = 1.000.000 unit):

    TSLAX $45, QQQX $35, SPYX $10, NVDAX $10  ->  $100 per putaran,
    $1.000 penuh setelah putaran ke-10 (40 trade yang direncanakan).

Bobot lebih besar ke TSLAX/QQQX karena drift dev window mereka tertinggi
(TSLAX +1,33%, QQQX +0,54%); mekanisme inti (DCA awal + hold, keempat
aset) robust di seluruh plateau backtest, bukan puncak sempit.

Aturan teknis:
  - tiap beli dibatasi min(slice, weight room aset, sisa cash) agar tidak
    kena penolakan max_weight (satu posisi maks 50% ekuitas);
  - lewati bila notional < 1.000.000 unit ($1, min_notional);
  - max_slippage_bps 500; maks 4 order per batch (batas harness 16);
  - hormati state.warming_up (warmup_bars = 0 di kompetisi ini);
  - aritmetika uang integer penuh; tanpa wall clock, random, env, atau
    network -- deterministik penuh, dua eksekusi identik byte-for-byte.
  - "waktu" bot adalah seq batch (waktu bar), bukan jam dinding.

Protokol agent-fun/bars-replay/v1 ditangani SDK vendored
(vendor/makefun_bars.py, salinan byte-identik dari kit).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

# Quote units per USDC (quote_scale 6): semua jumlah uang integer unit ini.
UNITS_PER_USDC = 1_000_000

# Notional tiap putaran per aset, dalam quote units.
ROUND_SLICE_UNITS = {
    "TSLAX": 45 * UNITS_PER_USDC,
    "QQQX": 35 * UNITS_PER_USDC,
    "SPYX": 10 * UNITS_PER_USDC,
    "NVDAX": 10 * UNITS_PER_USDC,
}

# Urutan aset tetap (tuple, bukan set) supaya urutan order deterministik.
ROUND_ASSETS = ("TSLAX", "QQQX", "SPYX", "NVDAX")

# Jadwal putaran: 10 putaran, jarak 30 bar, putaran terakhir di seq 270.
ROUND_COUNT = 10
ROUND_SPACING = 30
LAST_ROUND_SEQ = (ROUND_COUNT - 1) * ROUND_SPACING
ROUND_SEQS = frozenset(range(0, LAST_ROUND_SEQ + 1, ROUND_SPACING))

# Batas bawah notional satu beli (fees.min_notional_quote_units = $1).
MIN_NOTIONAL_UNITS = 1 * UNITS_PER_USDC

# Slippage maksimum yang diizinkan dari close terakhir (bps).
MAX_SLIPPAGE_BPS = 500

# Jumlah fill yang terlihat sejauh ini (dari fills tiap batch); diagnostik
# internal saja, tidak memengaruhi keputusan apa pun.
fills_seen = 0


def _tally_fills(batch):
    """Tambah hitungan fill dari batch ini (hanya status 'filled')."""
    global fills_seen
    for fill in batch.get("fills", []):
        if fill.get("status") == "filled":
            fills_seen += 1


def _capped_spend(state, symbol, cash_left):
    """Notional beli satu aset: slice, dibatasi weight room dan sisa cash."""
    return min(ROUND_SLICE_UNITS[symbol], state.weight_room(symbol), cash_left)


def _build_round_buys(state):
    """Susun order beli satu putaran DCA (maks 4 order, satu per aset)."""
    buys = []
    cash_left = state.cash
    for symbol in ROUND_ASSETS:
        spend = _capped_spend(state, symbol, cash_left)
        if spend < MIN_NOTIONAL_UNITS:
            continue
        buys.append(
            {
                "side": "buy",
                "symbol": symbol,
                "notional_quote_units": spend,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }
        )
        cash_left -= spend
    return buys


def _is_round_batch(state):
    """True bila batch ini adalah salah satu dari 10 seq putaran DCA."""
    return state.seq in ROUND_SEQS


def on_batch(state, batch):
    """Satu jawaban per batch: beli hanya pada seq putaran DCA, lalu hold."""
    _tally_fills(batch)
    if state.warming_up:
        return []
    if not _is_round_batch(state):
        return []
    return _build_round_buys(state)


makefun_bars.run(on_batch)
