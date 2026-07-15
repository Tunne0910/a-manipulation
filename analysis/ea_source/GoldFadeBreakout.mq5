//+------------------------------------------------------------------+
//| GoldFadeBreakout.mq5                                             |
//| Phase 7 (roadmap.md) - code hoa phase6_strategy_spec.md.         |
//|                                                                    |
//| Thesis (phase6_strategy_spec.md muc 1): XAUUSD H1 khong co        |
//| momentum ngan han (F3 Rejected) nhung bien dong co cau truc du    |
//| bao duoc (C1/C2/E3). Diem giao thoa co edge CO HUONG duy nhat la  |
//| G2: swing bi pha (close vuot qua) voi tick_volume THAP hon muc    |
//| tham chieu gan day co xac suat dao chieu cao hon - fade huong pha.|
//|                                                                    |
//| Logic (dung nguyen ban dac ta, khong tu them rule ngoai spec):    |
//| 1. Swing high/low: fractal 5-bar (2 bar moi ben) - dung dinh      |
//|    nghia GIONG HET analysis/swing_utils.py (E1/G1/G2) - khong doi.|
//| 2. Break: close[1] vuot qua 1 swing con hieu luc (chua bi pha).   |
//| 3. Nguong volume "thap": InpUseRollingVolume=true -> median cua   |
//|    N bar gan nhat (InpVolumeN, KHONG bao gom bar pha) - mac dinh  |
//|    500 (~3 tuan). InpUseRollingVolume=false -> median MO RONG     |
//|    (expanding) tu dau lich su test toi bar hien tai, xap xi ban   |
//|    goc G2 "median toan mau" trong gioi han khong nhin truoc du    |
//|    lieu tuong lai (Strategy Tester xu ly tuan tu theo thoi gian,  |
//|    khong the biet du lieu sau nay) - tinh lai dinh ky moi 100 bar |
//|    (khong phai moi bar) vi ly do hieu nang, khong lam thay doi    |
//|    ban chat "median toan mau tinh den hien tai".                  |
//| 4. Entry: volume tai bar pha THAP hon nguong -> vao NGUOC huong   |
//|    pha (pha len -> SELL, pha xuong -> BUY). Volume CAO -> khong   |
//|    vao lenh.                                                      |
//| 5. Session filter (InpUseSessionFilter): neu bat, CHI cho phep    |
//|    entry moi trong khung gio bar pha thuoc [12,13,14,15] GMT      |
//|    (London-NY overlap, A1/A3).                                    |
//| 6. News filter (InpUseNewsFilter): neu bat, chan entry moi neu    |
//|    thoi diem hien tai nam trong 1 cua so blackout doc tu file     |
//|    news_blackout.csv (sinh boi analysis/gen_news_blackout.py tu   |
//|    du lieu NFP/CPI/FOMC that da keo o E2 - KHONG tu bia ngay).    |
//| 7. SL/TP: ATR(InpATRPeriod) * multiplier, DOI XUNG theo huong     |
//|    lenh (F1 Rejected - khong co ly do co gian khac nhau BUY/SELL).|
//| 8. KHONG code bat ky rule nao trong bang "Loai tru co chu dich"   |
//|    (phase6_strategy_spec.md muc 5): khong touch-bat-ky-swing      |
//|    (chi break+volume), khong equal-highs dac biet, khong          |
//|    breakout-momentum-theo, khong IB-hep-lo-xo-nen, khong pin      |
//|    bar/engulfing rieng, khong gia dinh DXY/real-yield/CB-news lam |
//|    tin hieu, khong SL/TP bat doi xung.                            |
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
   if(InpOnlyOnePosition && PositionSelect(_Symbol)) return;

   double atr[1];
   if(CopyBuffer(hATR, 0, 1, 1, atr) != 1) return; // ATR cua bar vua dong (shift1), khong dung bar dang hinh thanh
   double atrVal = atr[0];
   if(atrVal <= 0) return;

   double slDist = atrVal * InpSLATRMult;
   double tpDist = atrVal * InpTPATRMult;

   if(direction > 0) // BUY
   {
      double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      double sl = ask - slDist;
      double tp = ask + tpDist;
      trade.Buy(InpLots, _Symbol, ask, sl, tp, "GoldFadeBreakout BUY");
   }
   else if(direction < 0) // SELL
   {
      double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
      double sl = bid + slDist;
      double tp = bid - tpDist;
      trade.Sell(InpLots, _Symbol, bid, sl, tp, "GoldFadeBreakout SELL");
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

   // 3. kiem tra pha muc + lay tin hieu huong
   double breakVolume = 0;
   int signal = CheckBreaksAndGetSignal(breakVolume);
   if(signal == 0) return;

   // 4. nguong volume thap
   double thresholdVolume = InpUseRollingVolume ? GetRollingMedianVolume() : GetExpandingMedianVolume();
   if(thresholdVolume <= 0) return; // chua du du lieu de tinh nguong
   if(breakVolume >= thresholdVolume) return; // volume CAO -> khong vao lenh (chua co edge)

   // 5+6. filters (dung thoi gian cua bar pha = bar vua dong, shift1)
   datetime breakBarTime = iTime(_Symbol, PERIOD_CURRENT, 1);
   if(!SessionFilterOK(breakBarTime)) return;
   if(!NewsFilterOK(breakBarTime)) return;

   // 7. entry (SL/TP ATR doi xung tinh trong TryEnter)
   TryEnter(signal);
}
