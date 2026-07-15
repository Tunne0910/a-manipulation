"""Buoc 1 task DXY intraday: kiem tra broker (Exness MT5 demo) co symbol
US Dollar Index khong. Chi do symbol + thu select, KHONG keo du lieu o buoc nay.

Chay: python check_dxy_symbol.py  (terminal MT5 dang mo, da dang nhap)
"""
import MetaTrader5 as mt5

KEYWORDS = ["DXY", "USDX", "DOLLAR", "USDIDX", "USIDX", "USDINDEX", "DX"]

if not mt5.initialize():
    raise RuntimeError(f"mt5.initialize() failed: {mt5.last_error()}")

info = mt5.account_info()
print(f"Tai khoan: {info.login} @ {info.server} ({info.company})")

symbols = mt5.symbols_get()
print(f"Tong so symbol broker cung cap: {len(symbols)}")

hits = []
for s in symbols:
    name_u = s.name.upper()
    desc_u = (s.description or "").upper()
    path_u = (s.path or "").upper()
    if any(k in name_u for k in KEYWORDS) or "DOLLAR INDEX" in desc_u or "USD INDEX" in desc_u:
        hits.append(s)

if not hits:
    print("\nKHONG tim thay symbol nao khop DXY/USDX/DOLLAR/USDIDX/DX trong ten,")
    print("va khong co 'DOLLAR INDEX'/'USD INDEX' trong description.")
else:
    print(f"\nTim thay {len(hits)} ung vien:")
    for s in hits:
        print(f"  name={s.name!r:20s} desc={s.description!r} path={s.path!r} visible={s.visible}")

# in them cac nhom path chua 'INDEX'/'INDICES' de chac khong bo sot
paths = sorted({(s.path or "").split("\\")[0] for s in symbols})
print(f"\nCac nhom path cap 1 cua broker: {paths}")
idx_syms = [s for s in symbols if "INDEX" in (s.path or "").upper() or "INDICES" in (s.path or "").upper()]
print(f"Symbol nam trong nhom Index/Indices: {len(idx_syms)}")
for s in idx_syms[:40]:
    print(f"  {s.name:15s} {s.description}")

mt5.shutdown()
