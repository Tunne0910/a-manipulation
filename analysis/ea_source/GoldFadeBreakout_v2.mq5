//+------------------------------------------------------------------+
//| GoldFadeBreakout.mq5                                             |
//| Phase 7 (roadmap.md) - code hoa phase6_strategy_spec.md.         |
//| Phase 8b (2026-07-02): them risk-based sizing, funnel counters,  |
//| trailing stop + partial exit (tat ca la INPUT bat/tat, khong doi |
//| logic entry goc) - xem phase8b_next_steps.md muc 0, 0b, 2.       |
//|                                                                    |
//| Thesis (phase6_strategy_spec.md muc 1): XAUUSD H1 khong co        |
//| momentum ngan han (F3 Rejected) nhung bien dong co cau truc du    |
//| bao duoc (C1/C2/E3). Diem giao thoa co edge CO HUONG duy nhat la  |
//| G2: swing bi pha (close vuot qua) voi tick_volume THAP hon muc    |
//| tham chieu gan day co xac suat dao chieu cao hon - fade huong pha.|
//| LUU Y (phase7_8_backtest_results.md muc 5): permutation test cho  |
//| thay edge nay CHUA dat y nghia thong ke (p=0.20 o doan tot nhat)  |
//| - EA nay la cong cu nghien cuu/backtest, KHONG phai xac nhan co   |
//| edge that.                                                        |
//|                                                                    |
//| Logic entry (khong doi tu ban Phase 7, xem file .mq5 cu neu can   |
//| doi chieu):                                                       |
//| 1. Swing high/low: fractal 5-bar (2 bar moi ben) - giong het      |
//|    analysis/swing_utils.py (E1/G1/G2).                            |
//| 2. Break: close[1] vuot qua 1 swing con hieu luc.                 |
//| 3. Nguong volume "thap": rolling median N bar HOAC median mo rong |
//|    (InpUseRollingVolume).                                         |
//| 4. Entry: volume thap -> fade huong pha. Volume cao -> khong vao. |
//| 5-6. Session filter (12-16 GMT) + News filter (NFP/CPI/FOMC).     |
//| 7. SL/TP: ATR * multiplier, doi xung BUY/SELL.                    |
//| 8. Khong code rule nao trong bang "Loai tru co chu dich".         |
//|                                                                    |
//| MOI (Phase 8b):                                                   |
//| 9. Position sizing: InpUseRiskSizing=true -> lot = (equity *      |
//|    risk%) / (SL_distance_$ * gia_tri_1_diem_1_lot). Neu lot tinh  |
//|    ra < lot toi thieu broker -> BO QUA lenh (khong tu lam tron    |
//|    len 0.01 de ne van de - phase8b_next_steps.md muc 0 yeu cau ro).|
//| 10. Funnel counters: dem so su kien qua tung buoc loc (in ra      |
//|     OnDeinit) - phase8b_next_steps.md muc 2.                      |
//| 11. Trailing stop (InpUseTrailing) va partial exit                |
//|     (InpUsePartialExit) - tuy chon BAT/TAT, khong doi logic entry.|
//+------------------------------------------------------------------+
#property strict
#include <Trade/Trade.mqh>
CTrade trade;

//------------------------------ Inputs ------------------------------//
input group "=== Volume threshold ==="
input bool   InpUseRollingVolume = true;    // true=rolling median N bar; false=median mo rong (ban goc G2)
input int    InpVolumeN          = 500;     // So bar cho rolling median (~3 tuan H1)

input group "=== Filters ==="
input bool   InpUseSessionFilter = true;    // Chi entry trong 12:00-16:00 GMT
input bool   InpUseNewsFilter    = true;    // Tranh entry quanh NFP/CPI/FOMC
input string InpNewsFile         = "GoldFadeBreakout\\news_blackout.csv";

input group "=== Risk (ATR-based, doi xung) ==="
input int    InpATRPeriod  = 14;
input double InpSLATRMult  = 2.0;
input double InpTPATRMult  = 3.0;

input group "=== Position sizing ==="
input bool   InpUseRiskSizing = false;   // true = risk-based lot; false = InpLots co dinh
input double InpRiskPercent   = 1.0;     // % equity risk moi lenh (chi dung khi InpUseRiskSizing=true)

input group "=== Exit logic (tuy chon, mac dinh TAT - giu nguyen hanh vi cu) ==="
input bool   InpUseTrailing      = false;
input double InpTrailingATRMult  = 1.5;   // khoang cach trailing tinh theo ATR
input bool   InpUsePartialExit   = false;
input double InpPartialExitRMult = 1.0;   // chot 1 phan tai bao nhieu x R (R = SL distance ban dau)
input double InpPartialExitPct   = 50.0;  // % khoi luong chot tai partial

input group "=== Money management ==="
input double InpLots  = 0.01;
input ulong  InpMagic = 20260702;
input bool   InpOnlyOnePosition = true;

//------------------------------ Swing state ------------------------------//
double SwingHighPrice[];
datetime SwingHighTime[];
double SwingLowPrice[];
datetime SwingLowTime[];

//------------------------------ Volume threshold state ------------------------------//
double ExpandingVolumes[];   // dung khi InpUseRollingVolume=false
int    ExpandingCount = 0;
double CachedExpandingMedian = 0.0;
int    BarsSinceMedianRecalc = 0;
#define MEDIAN_RECALC_INTERVAL 100

//------------------------------ News blackout state ------------------------------//
datetime NewsStart[];
datetime NewsEnd[];

//------------------------------ Position tracking (cho partial/trailing) ------------------------------//
double gEntrySLDistance = 0;
bool   gPartialDone = false;

//------------------------------ Funnel counters (phase8b muc 2) ------------------------------//
long gCountRawBreakLowVol = 0;      // break + volume thap, TRUOC moi filter
long gCountAfterSession = 0;        // sau session filter
long gCountAfterNews = 0;           // sau news filter
long gCountAfterOnlyOnePosition = 0; // sau OnlyOnePosition (= so lan THUC SU goi TryEnter)
long gCountActualEntry = 0;         // so lenh THUC SU vao duoc (risk sizing co the tu choi)
long gCountRiskSizingRejected = 0;  // so lenh bi risk sizing tu choi vi lot < min

int hATR = INVALID_HANDLE;
datetime last_bar_time = 0;

//+------------------------------------------------------------------+
double Median(double &arr[], int count)
{
   if(count <= 0) return 0.0;
   double tmp[];
   ArrayResize(tmp, count);
   ArrayCopy(tmp, arr, 0, 0, count);
   ArraySort(tmp);
   if(count % 2 == 1)
      return tmp[count / 2];
   else
      return (tmp[count / 2 - 1] + tmp[count / 2]) / 2.0;
}

//+------------------------------------------------------------------+
double NormalizeLots(double lots)
{
   double minlot = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double maxlot = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   double lotstep = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   if(lotstep <= 0.0) lotstep = 0.01;
   lots = MathMax(minlot, MathMin(lots, maxlot));
   double steps = MathFloor((lots - minlot + 1e-12) / lotstep);
   return (minlot + steps * lotstep);
}

//+------------------------------------------------------------------+
//| Risk-based lot sizing. Neu InpUseRiskSizing=false, tra ve         |
//| InpLots co dinh (hanh vi cu, khong doi). Neu true, tinh lot theo  |
//| % equity / SL distance - neu KET QUA < lot toi thieu broker, TRA  |
//| VE -1 (khong tu lam tron len) de bao hieu "bo qua lenh nay".      |
//+------------------------------------------------------------------+
double CalcRiskLot(double slDistancePrice)
{
   if(!InpUseRiskSizing) return NormalizeLots(InpLots);

   double equity = AccountInfoDouble(ACCOUNT_EQUITY);
   double riskMoney = equity * InpRiskPercent / 100.0;

   double tickValue = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE);
   double tickSize = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   double point = _Point;

   if(tickSize <= 0.0 || point <= 0.0 || slDistancePrice <= 0.0)
      return NormalizeLots(InpLots);

   double valuePerPoint1Lot = tickValue * (point / tickSize);
   double estimatedLoss1Lot = (slDistancePrice / point) * valuePerPoint1Lot;
   if(estimatedLoss1Lot <= 0.0) return NormalizeLots(InpLots);

   double rawLots = riskMoney / estimatedLoss1Lot;
   double minLot = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);

   if(rawLots < minLot)
   {
      PrintFormat("GoldFadeBreakout: BO QUA lenh - lot tinh theo risk (%.5f lot) THAP HON lot toi thieu broker (%.2f) "
                  "- risk_percent=%.2f, equity=%.2f, SL_distance=%.3f. Von/risk hien tai chua du an toan cho SL nay.",
                  rawLots, minLot, InpRiskPercent, equity, slDistancePrice);
      gCountRiskSizingRejected++;
      return -1;
   }
   return NormalizeLots(rawLots);
}

//+------------------------------------------------------------------+
bool LoadNewsBlackout()
{
   // FILE_COMMON: Strategy Tester agent chay sandbox rieng, khong thay MQL5/Files cua
   // terminal chinh - phai dung thu muc dung chung Common/Files (da xac nhan qua smoke
   // test, xem rule_corrections.md) de agent doc duoc file nay.
   int handle = FileOpen(InpNewsFile, FILE_READ | FILE_CSV | FILE_ANSI | FILE_COMMON, ',');
   if(handle == INVALID_HANDLE)
   {
      Print("GoldFadeBreakout: khong mo duoc file news blackout '", InpNewsFile, "' - err=", GetLastError());
      return false;
   }
   // bo qua header
   if(!FileIsEnding(handle))
   {
      FileReadString(handle); // start_utc
      FileReadString(handle); // end_utc
   }
   int n = 0;
   ArrayResize(NewsStart, 1000);
   ArrayResize(NewsEnd, 1000);
   while(!FileIsEnding(handle))
   {
      string s1 = FileReadString(handle);
      if(StringLen(s1) == 0) break;
      string s2 = FileReadString(handle);
      datetime t1 = StringToTime(s1);
      datetime t2 = StringToTime(s2);
      if(n >= ArraySize(NewsStart))
      {
         ArrayResize(NewsStart, n + 1000);
         ArrayResize(NewsEnd, n + 1000);
      }
      NewsStart[n] = t1;
      NewsEnd[n] = t2;
      n++;
   }
   FileClose(handle);
   ArrayResize(NewsStart, n);
   ArrayResize(NewsEnd, n);
   Print("GoldFadeBreakout: da doc ", n, " cua so news blackout tu ", InpNewsFile);
   return true;
}

//+------------------------------------------------------------------+
bool InNewsBlackout(datetime t)
{
   for(int i = 0; i < ArraySize(NewsStart); i++)
   {
      if(t >= NewsStart[i] && t <= NewsEnd[i])
         return true;
   }
   return false;
}

//+------------------------------------------------------------------+
int OnInit()
{
   trade.SetExpertMagicNumber(InpMagic);

   hATR = iATR(_Symbol, PERIOD_CURRENT, InpATRPeriod);
   if(hATR == INVALID_HANDLE)
   {
      Print("GoldFadeBreakout: khong tao duoc ATR handle");
      return(INIT_FAILED);
   }

   ArrayResize(SwingHighPrice, 0);
   ArrayResize(SwingHighTime, 0);
   ArrayResize(SwingLowPrice, 0);
   ArrayResize(SwingLowTime, 0);
   ArrayResize(ExpandingVolumes, 0);
   ExpandingCount = 0;
   CachedExpandingMedian = 0.0;
   BarsSinceMedianRecalc = 0;

   gEntrySLDistance = 0;
   gPartialDone = false;
   gCountRawBreakLowVol = 0;
   gCountAfterSession = 0;
   gCountAfterNews = 0;
   gCountAfterOnlyOnePosition = 0;
   gCountActualEntry = 0;
   gCountRiskSizingRejected = 0;

   if(InpUseNewsFilter)
   {
      if(!LoadNewsBlackout())
         Print("GoldFadeBreakout: CANH BAO - news filter bat nhung khong doc duoc file, se KHONG chan entry nao theo tin.");
   }

   last_bar_time = iTime(_Symbol, PERIOD_CURRENT, 0);
   return(INIT_SUCCEEDED);
}

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   if(hATR != INVALID_HANDLE) IndicatorRelease(hATR);
   PrintFormat("GoldFadeBreakout FUNNEL: raw_break_lowvol=%d after_session=%d after_news=%d "
               "after_onlyoneposition=%d actual_entry=%d risk_sizing_rejected=%d",
               gCountRawBreakLowVol, gCountAfterSession, gCountAfterNews,
               gCountAfterOnlyOnePosition, gCountActualEntry, gCountRiskSizingRejected);
}

//+------------------------------------------------------------------+
void AddSwingHigh(double price, datetime t)
{
   int n = ArraySize(SwingHighPrice);
   ArrayResize(SwingHighPrice, n + 1);
   ArrayResize(SwingHighTime, n + 1);
   SwingHighPrice[n] = price;
   SwingHighTime[n] = t;
}

void AddSwingLow(double price, datetime t)
{
   int n = ArraySize(SwingLowPrice);
   ArrayResize(SwingLowPrice, n + 1);
   ArrayResize(SwingLowTime, n + 1);
   SwingLowPrice[n] = price;
   SwingLowTime[n] = t;
}

void RemoveSwingHighAt(int idx)
{
   int n = ArraySize(SwingHighPrice);
   for(int i = idx; i < n - 1; i++)
   {
      SwingHighPrice[i] = SwingHighPrice[i + 1];
      SwingHighTime[i] = SwingHighTime[i + 1];
   }
   ArrayResize(SwingHighPrice, n - 1);
   ArrayResize(SwingHighTime, n - 1);
}

void RemoveSwingLowAt(int idx)
{
   int n = ArraySize(SwingLowPrice);
   for(int i = idx; i < n - 1; i++)
   {
      SwingLowPrice[i] = SwingLowPrice[i + 1];
      SwingLowTime[i] = SwingLowTime[i + 1];
   }
   ArrayResize(SwingLowPrice, n - 1);
   ArrayResize(SwingLowTime, n - 1);
}

//+------------------------------------------------------------------+
//| Detect fractal confirmed at shift=3 (can bar shift 1,2 da dong)  |
//+------------------------------------------------------------------+
void DetectNewFractal()
{
   double h1 = iHigh(_Symbol, PERIOD_CURRENT, 1);
   double h2 = iHigh(_Symbol, PERIOD_CURRENT, 2);
   double h3 = iHigh(_Symbol, PERIOD_CURRENT, 3);
   double h4 = iHigh(_Symbol, PERIOD_CURRENT, 4);
   double h5 = iHigh(_Symbol, PERIOD_CURRENT, 5);
   double l1 = iLow(_Symbol, PERIOD_CURRENT, 1);
   double l2 = iLow(_Symbol, PERIOD_CURRENT, 2);
   double l3 = iLow(_Symbol, PERIOD_CURRENT, 3);
   double l4 = iLow(_Symbol, PERIOD_CURRENT, 4);
   double l5 = iLow(_Symbol, PERIOD_CURRENT, 5);
   datetime t3 = iTime(_Symbol, PERIOD_CURRENT, 3);

   bool isSwingHigh = (h3 > h1 && h3 > h2 && h3 > h4 && h3 > h5);
   bool isSwingLow  = (l3 < l1 && l3 < l2 && l3 < l4 && l3 < l5);

   if(isSwingHigh) AddSwingHigh(h3, t3);
   if(isSwingLow)  AddSwingLow(l3, t3);
}

//+------------------------------------------------------------------+
//| Kiem tra swing nao bi pha boi close[1], tra ve tin hieu entry    |
//| (huong = -1 SELL sau khi pha len, +1 BUY sau khi pha xuong,      |
//| 0 = khong co su kien pha nao). Chi xu ly 1 su kien pha dau tien  |
//| tim thay trong bar nay (hiem khi co nhieu, don gian hoa).        |
//+------------------------------------------------------------------+
int CheckBreaksAndGetSignal(double &breakVolumeOut)
{
   double close1 = iClose(_Symbol, PERIOD_CURRENT, 1);
   long vol1 = iVolume(_Symbol, PERIOD_CURRENT, 1);
   int signal = 0;
   breakVolumeOut = 0;

   // swing high bi pha: close[1] > swingPrice
   for(int i = ArraySize(SwingHighPrice) - 1; i >= 0; i--)
   {
      if(close1 > SwingHighPrice[i])
      {
         if(signal == 0)
         {
            signal = -1; // pha len -> fade -> SELL
            breakVolumeOut = (double)vol1;
         }
         RemoveSwingHighAt(i);
      }
   }
   // swing low bi pha: close[1] < swingPrice
   for(int i = ArraySize(SwingLowPrice) - 1; i >= 0; i--)
   {
      if(close1 < SwingLowPrice[i])
      {
         if(signal == 0)
         {
            signal = 1; // pha xuong -> fade -> BUY
            breakVolumeOut = (double)vol1;
         }
         RemoveSwingLowAt(i);
      }
   }
   return signal;
}

//+------------------------------------------------------------------+
double GetRollingMedianVolume()
{
   int n = InpVolumeN;
   long volArr[];
   int copied = CopyTickVolume(_Symbol, PERIOD_CURRENT, 2, n, volArr); // shift 2..n+1, KHONG gom bar pha (shift1)
   if(copied <= 0) return -1;
   double darr[];
   ArrayResize(darr, copied);
   for(int i = 0; i < copied; i++) darr[i] = (double)volArr[i];
   return Median(darr, copied);
}

double GetExpandingMedianVolume()
{
   // cap nhat dinh ky (khong phai moi bar) vi ly do hieu nang - xem comment dau file
   if(BarsSinceMedianRecalc >= MEDIAN_RECALC_INTERVAL || CachedExpandingMedian <= 0)
   {
      if(ExpandingCount > 0)
         CachedExpandingMedian = Median(ExpandingVolumes, ExpandingCount);
      BarsSinceMedianRecalc = 0;
   }
   return CachedExpandingMedian;
}

void AppendExpandingVolume(double v)
{
   if(ExpandingCount >= ArraySize(ExpandingVolumes))
      ArrayResize(ExpandingVolumes, ExpandingCount + 1000);
   ExpandingVolumes[ExpandingCount] = v;
   ExpandingCount++;
   BarsSinceMedianRecalc++;
}

//+------------------------------------------------------------------+
bool SessionFilterOK(datetime t)
{
   if(!InpUseSessionFilter) return true;
   MqlDateTime dt;
   TimeToStruct(t, dt);
   return (dt.hour >= 12 && dt.hour <= 15);
}

bool NewsFilterOK(datetime t)
{
   if(!InpUseNewsFilter) return true;
   return !InNewsBlackout(t);
}

//+------------------------------------------------------------------+
void TryEnter(int direction)
{
   double atr[1];
   if(CopyBuffer(hATR, 0, 1, 1, atr) != 1) return; // ATR cua bar vua dong (shift1), khong dung bar dang hinh thanh
   double atrVal = atr[0];
   if(atrVal <= 0) return;

   double slDist = atrVal * InpSLATRMult;
   double tpDist = atrVal * InpTPATRMult;

   double lots = CalcRiskLot(slDist);
   if(lots <= 0) return; // risk sizing tu choi (lot < min) hoac loi tinh toan

   if(direction > 0) // BUY
   {
      double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      double sl = ask - slDist;
      double tp = ask + tpDist;
      if(trade.Buy(lots, _Symbol, ask, sl, tp, "GoldFadeBreakout BUY"))
      {
         gEntrySLDistance = slDist;
         gPartialDone = false;
         gCountActualEntry++;
      }
   }
   else if(direction < 0) // SELL
   {
      double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
      double sl = bid + slDist;
      double tp = bid - tpDist;
      if(trade.Sell(lots, _Symbol, bid, sl, tp, "GoldFadeBreakout SELL"))
      {
         gEntrySLDistance = slDist;
         gPartialDone = false;
         gCountActualEntry++;
      }
   }
}

//+------------------------------------------------------------------+
//| Quan ly lenh dang mo: trailing stop + partial exit (ca 2 deu tuy |
//| chon, mac dinh TAT - khong anh huong hanh vi cu neu khong bat).  |
//+------------------------------------------------------------------+
void ManageOpenPosition()
{
   if(!PositionSelect(_Symbol)) return;
   if(!InpUseTrailing && !InpUsePartialExit) return;

   long type = PositionGetInteger(POSITION_TYPE);
   double entryPrice = PositionGetDouble(POSITION_PRICE_OPEN);
   double currentSL = PositionGetDouble(POSITION_SL);
   double currentTP = PositionGetDouble(POSITION_TP);
   double volume = PositionGetDouble(POSITION_VOLUME);

   // --- Partial exit tai InpPartialExitRMult x R ---
   if(InpUsePartialExit && !gPartialDone && gEntrySLDistance > 0)
   {
      double targetDist = gEntrySLDistance * InpPartialExitRMult;
      double minLot = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);

      if(type == POSITION_TYPE_BUY)
      {
         double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
         if(bid - entryPrice >= targetDist)
         {
            double closeVol = NormalizeLots(volume * InpPartialExitPct / 100.0);
            if(closeVol >= minLot && closeVol < volume)
            {
               trade.PositionClosePartial(_Symbol, closeVol);
               gPartialDone = true;
            }
            else
               gPartialDone = true; // khong the chot 1 phan (lot qua nho) - danh dau da xu ly, tranh lap lai moi bar
         }
      }
      else if(type == POSITION_TYPE_SELL)
      {
         double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
         if(entryPrice - ask >= targetDist)
         {
            double closeVol = NormalizeLots(volume * InpPartialExitPct / 100.0);
            if(closeVol >= minLot && closeVol < volume)
            {
               trade.PositionClosePartial(_Symbol, closeVol);
               gPartialDone = true;
            }
            else
               gPartialDone = true;
         }
      }
   }

   // --- Trailing stop theo ATR ---
   if(InpUseTrailing)
   {
      double atr[1];
      if(CopyBuffer(hATR, 0, 1, 1, atr) != 1) return;
      double atrVal = atr[0];
      if(atrVal <= 0) return;
      double trailDist = atrVal * InpTrailingATRMult;

      if(type == POSITION_TYPE_BUY)
      {
         double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
         double newSL = bid - trailDist;
         if(newSL > entryPrice && (currentSL == 0 || newSL > currentSL))
            trade.PositionModify(_Symbol, newSL, currentTP);
      }
      else if(type == POSITION_TYPE_SELL)
      {
         double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
         double newSL = ask + trailDist;
         if(newSL < entryPrice && (currentSL == 0 || newSL < currentSL))
            trade.PositionModify(_Symbol, newSL, currentTP);
      }
   }
}

//+------------------------------------------------------------------+
void OnTick()
{
   datetime t0 = iTime(_Symbol, PERIOD_CURRENT, 0);
   if(t0 == last_bar_time) return;
   last_bar_time = t0;

   // 1. cap nhat expanding-volume-history bang tick_volume bar vua dong (shift1)
   AppendExpandingVolume((double)iVolume(_Symbol, PERIOD_CURRENT, 1));

   // 2. xac nhan fractal moi (delay 2 bar)
   DetectNewFractal();

   // 3. quan ly lenh dang mo (trailing/partial) TRUOC khi xet lenh moi
   ManageOpenPosition();

   // 4. kiem tra pha muc + lay tin hieu huong
   double breakVolume = 0;
   int signal = CheckBreaksAndGetSignal(breakVolume);
   if(signal == 0) return;

   // 5. nguong volume thap
   double thresholdVolume = InpUseRollingVolume ? GetRollingMedianVolume() : GetExpandingMedianVolume();
   if(thresholdVolume <= 0) return; // chua du du lieu de tinh nguong
   if(breakVolume >= thresholdVolume) return; // volume CAO -> khong vao lenh (chua co edge)

   // ---- FUNNEL: Stage A (phase8b muc 2) ----
   gCountRawBreakLowVol++;

   // 6+7. filters (dung thoi gian cua bar pha = bar vua dong, shift1)
   datetime breakBarTime = iTime(_Symbol, PERIOD_CURRENT, 1);
   if(!SessionFilterOK(breakBarTime)) return;
   gCountAfterSession++; // ---- FUNNEL: Stage B ----

   if(!NewsFilterOK(breakBarTime)) return;
   gCountAfterNews++; // ---- FUNNEL: Stage C ----

   if(InpOnlyOnePosition && PositionSelect(_Symbol)) return;
   gCountAfterOnlyOnePosition++; // ---- FUNNEL: Stage D ----

   // 8. entry (SL/TP ATR doi xung + risk sizing tinh trong TryEnter)
   TryEnter(signal);
}
