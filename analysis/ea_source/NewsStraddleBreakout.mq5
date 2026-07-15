//+------------------------------------------------------------------+
//| NewsStraddleBreakout.mq5                                        |
//| Code hoa dung theo phase6_strategy_spec_news_straddle.md (Nhom I,|
//| 2026-07-03/04) - nguon su that DUY NHAT cho logic entry/exit,     |
//| KHONG tu suy dien them ngoai dac ta.                              |
//|                                                                    |
//| Thesis: trigger la THOI DIEM LEN LICH TRUOC (gio cong bo tin vi    |
//| mo NFP/CPI/FOMC/Jobless Claims), KHONG phai price-action/swing     |
//| (khac GoldFadeBreakout). Da qua permutation test p=0.00000,        |
//| walk-forward 2 nua deu duong, bootstrap CI duong, long/short can   |
//| bang - xem hypotheses_to_test.md muc Nhom I (I1-I8).               |
//|                                                                    |
//| Logic (dac ta muc 1-4):                                            |
//| 1. Nguon su kien: 4 loai (NFP/CPI/FOMC/Claims), doc tu 1 file CSV   |
//|    da tinh san bar UTC (gen_news_events.py, tai su dung DUNG logic |
//|    ET->UTC DST-aware cua gen_news_blackout.py, khong viet lai).    |
//|    LUU Y (rule_corrections.md [2026-07-04]): CPI/NFP trung bar voi |
//|    Claims 29/797 lan (3.6%, khac gia dinh goc "khong chong lan"    |
//|    cua dac ta) - da xu ly O BUOC SINH FILE (gen_news_events.py uu  |
//|    tien NFP>CPI>FOMC>Claims khi trung bar), EA nay chi doc file da |
//|    dedup san, khong tu xu ly trung lap trong code MQL5.            |
//|    LUU Y 2: file su kien co ca cac ngay RAT XA VE TRUOC pham vi    |
//|    backtest (NFP tu 1955, CPI tu 1949) - da them fast-forward      |
//|    (InpStaleEventHours, mac dinh 48h) de bo qua am tham backlog    |
//|    nay o bar dau backtest, khong dung sai gia bar dau cho hang     |
//|    tram su kien qua khu (bug phat hien qua funnel counter khi test)|
//| 2. Entry: tai bar su kien, dat dong thoi buy-stop tai high bar     |
//|    truoc + sell-stop tai low bar truoc, lot co dinh 0.01. Cho toi  |
//|    da K bar (K=2 macro, K=1 Claims). Ben nao khop truoc -> huy ben |
//|    con lai NGAY (qua OnTradeTransaction). Het K bar khong ben nao  |
//|    khop -> huy ca 2. Ca 2 cung khop (gia nhay qua ca 2 muc gan     |
//|    dong thoi) -> huy ca 2 vi tri, khong tinh la lenh.              |
//| 3. Exit: SL = gia vao ATR(14 tai bar su kien) * 2.0, KHONG TP co    |
//|    dinh - giu toi khi cham SL HOAC het N bar ke tu bar VAO LENH    |
//|    (N=10 macro, N=1 Claims) thi dong tai gia thi truong.           |
//| 4. Risk: lot co dinh 0.01 (KHONG risk-based sizing - khac voi      |
//|    GoldFadeBreakout, dac ta muc 4 noi ro da dung dung so nay trong |
//|    Monte Carlo). Khong mo lenh moi khi dang co lenh/dang cho -     |
//|    BAO DAM CAU TRUC boi state machine tuan tu (IDLE->PENDING->     |
//|    INTRADE->IDLE), khong can input rieng. Safety net MOI (chua co  |
//|    trong Python backtest goc): spread bat thuong tai bar su kien   |
//|    (>InpMaxSpreadPoints) -> huy, khong giao dich su kien do.       |
//| 5. KHONG dung PPI/Retail Sales/ISM PMI (dac ta muc 5).             |
//|                                                                    |
//| MOI (prompt_claude_code_test_buffer_entry.md, 2026-07-14): them    |
//| InpEntryBufferATRMult - dat bracket cach xa range goc 1 khoang     |
//| =mult*ATR thay vi dung tai range, de giam ty le "ca 2 muc cung     |
//| cham 1 bar" (nhom lo nang da xac dinh). Mac dinh 0 = hanh vi goc.  |
//+------------------------------------------------------------------+
#property strict
#include <Trade/Trade.mqh>
CTrade trade;

#define EVENT_NFP    0
#define EVENT_CPI    1
#define EVENT_FOMC   2
#define EVENT_CLAIMS 3

enum ENUM_EA_STATE { STATE_IDLE, STATE_PENDING, STATE_INTRADE };

//------------------------------ Inputs ------------------------------//
input group "=== Nguon su kien ==="
input string InpEventsFile = "NewsStraddleBreakout\\news_events.csv";

input group "=== Cua so cho khop (K bar ke tu bar su kien) ==="
input int InpK_Macro  = 2;   // NFP/CPI/FOMC
input int InpK_Claims = 1;   // Jobless Claims

input group "=== Thoat lenh (N bar ke tu bar VAO LENH) ==="
input int InpN_Macro  = 10;  // NFP/CPI/FOMC
input int InpN_Claims = 1;   // Jobless Claims

input group "=== Risk (ATR-based SL, khong co TP co dinh) ==="
input int    InpATRPeriod = 14;
input double InpSLATRMult = 2.0;

input group "=== Money management ==="
input double InpLots  = 0.01;
input ulong  InpMagic = 20260704;

input group "=== Safety net (de xuat moi, chua co trong Python backtest goc - dac ta muc 4) ==="
input int InpMaxSpreadPoints = 1000; // spread tai bar su kien > nguong nay -> huy, khong giao dich

input group "=== Noi bo (khong thuoc dac ta - fix bug backlog su kien cu) ==="
input int InpStaleEventHours = 48; // su kien cu hon nguong nay so voi bar hien tai -> bo qua am tham (khong tinh la giao dich), tranh xu ly nham backlog su kien truoc FromDate cua backtest

input group "=== Buffer entry (thu nghiem moi - prompt_claude_code_test_buffer_entry.md) ==="
input double InpEntryBufferATRMult = 0.0; // 0=hanh vi goc (bracket dung tai range). >0: dat bracket CACH XA range 1 khoang = mult*ATR, giam ty le "ca 2 muc cung cham 1 bar"

//------------------------------ Event schedule state ------------------------------//
datetime EventBarTime[];
int      EventTypeArr[];
int      gEventCount = 0;
int      gEventCursor = 0;

//------------------------------ State machine ------------------------------//
ENUM_EA_STATE gState = STATE_IDLE;
ulong    gBuyStopTicket = 0;
ulong    gSellStopTicket = 0;
int      gCurrentEventType = -1;
int      gBarsSincePending = 0;
int      gBarsInTrade = 0;

int      hATR = INVALID_HANDLE;
datetime last_bar_time = 0;

//------------------------------ Funnel counters ------------------------------//
long gCountEventsTotal    = 0;
long gCountSkippedSpread  = 0;
long gCountSkippedATR     = 0;
long gCountPendingExpired = 0;
long gCountBothFilled     = 0;
long gCountEntries        = 0;
long gCountSkippedStale   = 0;

//+------------------------------------------------------------------+
string EventTypeName(int t)
{
   if(t == EVENT_NFP)    return "NFP";
   if(t == EVENT_CPI)    return "CPI";
   if(t == EVENT_FOMC)   return "FOMC";
   if(t == EVENT_CLAIMS) return "CLAIMS";
   return "UNKNOWN";
}

int EventTypeFromString(string s)
{
   if(s == "NFP")    return EVENT_NFP;
   if(s == "CPI")    return EVENT_CPI;
   if(s == "FOMC")   return EVENT_FOMC;
   if(s == "CLAIMS") return EVENT_CLAIMS;
   return -1;
}

bool IsMacroEvent(int t) { return t != EVENT_CLAIMS; }
int  KFor(int t) { return IsMacroEvent(t) ? InpK_Macro : InpK_Claims; }
int  NFor(int t) { return IsMacroEvent(t) ? InpN_Macro : InpN_Claims; }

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
//| Doc file su kien qua FILE_COMMON (bai hoc tu GoldFadeBreakout -   |
//| Strategy Tester agent sandbox rieng, khong thay MQL5/Files cua    |
//| terminal chinh, chi thay Common/Files - rule_corrections.md).     |
//+------------------------------------------------------------------+
bool LoadEvents()
{
   int handle = FileOpen(InpEventsFile, FILE_READ | FILE_CSV | FILE_ANSI | FILE_COMMON, ',');
   if(handle == INVALID_HANDLE)
   {
      Print("NewsStraddleBreakout: khong mo duoc file su kien '", InpEventsFile, "' - err=", GetLastError());
      return false;
   }
   if(!FileIsEnding(handle))
   {
      FileReadString(handle); // header col1: event_bar_utc
      FileReadString(handle); // header col2: event_type
   }
   int n = 0;
   ArrayResize(EventBarTime, 1000);
   ArrayResize(EventTypeArr, 1000);
   while(!FileIsEnding(handle))
   {
      string s1 = FileReadString(handle);
      if(StringLen(s1) == 0) break;
      string s2 = FileReadString(handle);
      datetime t = StringToTime(s1);
      int et = EventTypeFromString(s2);
      if(et == -1)
      {
         PrintFormat("NewsStraddleBreakout: CANH BAO - loai su kien khong nhan dien '%s' tai dong %d, bo qua", s2, n);
         continue;
      }
      if(n >= ArraySize(EventBarTime))
      {
         ArrayResize(EventBarTime, n + 1000);
         ArrayResize(EventTypeArr, n + 1000);
      }
      EventBarTime[n] = t;
      EventTypeArr[n] = et;
      n++;
   }
   FileClose(handle);
   ArrayResize(EventBarTime, n);
   ArrayResize(EventTypeArr, n);
   gEventCount = n;
   Print("NewsStraddleBreakout: da doc ", n, " su kien tu ", InpEventsFile);
   return true;
}

//+------------------------------------------------------------------+
int CountPositionsForMagic()
{
   int cnt = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(ticket == 0) continue;
      if(PositionGetInteger(POSITION_MAGIC) == (long)InpMagic && PositionGetString(POSITION_SYMBOL) == _Symbol)
         cnt++;
   }
   return cnt;
}

void CloseAllPositionsForMagic()
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(ticket == 0) continue;
      if(PositionGetInteger(POSITION_MAGIC) == (long)InpMagic && PositionGetString(POSITION_SYMBOL) == _Symbol)
         trade.PositionClose(ticket);
   }
}

void CancelPendingOrders()
{
   if(gBuyStopTicket != 0 && OrderSelect(gBuyStopTicket)) trade.OrderDelete(gBuyStopTicket);
   if(gSellStopTicket != 0 && OrderSelect(gSellStopTicket)) trade.OrderDelete(gSellStopTicket);
   gBuyStopTicket = 0;
   gSellStopTicket = 0;
}

//+------------------------------------------------------------------+
int OnInit()
{
   trade.SetExpertMagicNumber(InpMagic);

   hATR = iATR(_Symbol, PERIOD_CURRENT, InpATRPeriod);
   if(hATR == INVALID_HANDLE)
   {
      Print("NewsStraddleBreakout: khong tao duoc ATR handle");
      return(INIT_FAILED);
   }

   if(!LoadEvents())
   {
      // Khac GoldFadeBreakout (news filter la 1 filter TUY CHON trong nhieu filter) - o day
      // file su kien la TRIGGER DUY NHAT cho toan bo EA, khong doc duoc thi EA vo nghia
      // hoan toan -> that bai khoi tao thay vi chay "im lang khong lam gi".
      Print("NewsStraddleBreakout: KHONG doc duoc file su kien - EA se KHONG giao dich duoc gi, dung lai.");
      return(INIT_FAILED);
   }

   gEventCursor = 0;
   gState = STATE_IDLE;
   gBuyStopTicket = 0;
   gSellStopTicket = 0;
   gCurrentEventType = -1;
   gBarsSincePending = 0;
   gBarsInTrade = 0;

   gCountEventsTotal = 0;
   gCountSkippedSpread = 0;
   gCountSkippedATR = 0;
   gCountPendingExpired = 0;
   gCountBothFilled = 0;
   gCountEntries = 0;
   gCountSkippedStale = 0;

   last_bar_time = 0;
   return(INIT_SUCCEEDED);
}

void OnDeinit(const int reason)
{
   if(hATR != INVALID_HANDLE) IndicatorRelease(hATR);
   PrintFormat("NewsStraddleBreakout FUNNEL: events_total=%d skipped_stale=%d skipped_spread=%d skipped_atr=%d "
               "pending_expired=%d both_filled_voided=%d actual_entries=%d",
               gCountEventsTotal, gCountSkippedStale, gCountSkippedSpread, gCountSkippedATR,
               gCountPendingExpired, gCountBothFilled, gCountEntries);
}

//+------------------------------------------------------------------+
//| Phan ung khi 1 lenh cho khop (deal DEAL_ENTRY_IN) - huy ben con   |
//| lai NGAY. Neu ca 2 deu khop (gia nhay qua ca 2 muc gan nhu dong   |
//| thoi, huy lenh khong kip) -> phat hien qua dem vi the con mo,     |
//| huy ca 2 theo dac ta muc 2.                                       |
//+------------------------------------------------------------------+
void OnTradeTransaction(const MqlTradeTransaction &trans,
                         const MqlTradeRequest &request,
                         const MqlTradeResult &result)
{
   if(trans.type != TRADE_TRANSACTION_DEAL_ADD) return;
   if(!HistoryDealSelect(trans.deal)) return;
   if((int)HistoryDealGetInteger(trans.deal, DEAL_ENTRY) != DEAL_ENTRY_IN) return;
   if(HistoryDealGetInteger(trans.deal, DEAL_MAGIC) != (long)InpMagic) return;

   ulong dealOrder = HistoryDealGetInteger(trans.deal, DEAL_ORDER);
   bool isBuyFill  = (gBuyStopTicket  != 0 && dealOrder == gBuyStopTicket);
   bool isSellFill = (gSellStopTicket != 0 && dealOrder == gSellStopTicket);
   if(!isBuyFill && !isSellFill) return;

   if(isBuyFill  && gSellStopTicket != 0 && OrderSelect(gSellStopTicket)) trade.OrderDelete(gSellStopTicket);
   if(isSellFill && gBuyStopTicket  != 0 && OrderSelect(gBuyStopTicket))  trade.OrderDelete(gBuyStopTicket);

   if(gState == STATE_PENDING)
   {
      gState = STATE_INTRADE;
      gBarsInTrade = 0;
      gCountEntries++;
   }

   // Kiem tra ca 2 ben cung khop truoc khi kip huy (gia gap qua ca 2 muc gan nhu dong thoi)
   if(CountPositionsForMagic() >= 2)
   {
      CloseAllPositionsForMagic();
      if(CountPositionsForMagic() <= 1)
      {
         gCountEntries--;
         gCountBothFilled++;
         gState = STATE_IDLE;
         gBuyStopTicket = 0;
         gSellStopTicket = 0;
         Print("NewsStraddleBreakout: CA 2 BEN cung khop trong cung 1 cap lenh cho - huy ca 2 vi the theo dac ta muc 2");
      }
   }
}

//+------------------------------------------------------------------+
void OnTick()
{
   datetime t0 = iTime(_Symbol, PERIOD_CURRENT, 0);
   if(t0 == last_bar_time) return;
   last_bar_time = t0;

   //--- Dang co lenh mo: dem N bar, dong tai gia thi truong khi du ---//
   if(gState == STATE_INTRADE)
   {
      gBarsInTrade++;
      if(gBarsInTrade >= NFor(gCurrentEventType))
      {
         // BUG THAT (phat hien 2026-07-05 qua Nhom J LondonFixStraddle, ap dung lai o day
         // vi cung kien truc): trade.PositionClose() co the that bai im lang ("Market
         // closed" - MT5 co khoang dung bao tri hang ngay ~21:00 UTC). Neu khong kiem tra,
         // EA tuong da dong xong, vao lenh MOI cho su kien tiep theo trong khi vi the CU
         // con mo - bi "don" chung voi vi the moi, nham thanh "ca 2 ben cung khop" gia mao.
         CloseAllPositionsForMagic();
         if(CountPositionsForMagic() == 0)
         {
            gBuyStopTicket = 0;
            gSellStopTicket = 0;
            gState = STATE_IDLE;
         }
         // Neu con vi the (dong that bai) - giu nguyen INTRADE, OnTick bar sau tu thu lai.
      }
      return; // khong xu ly su kien moi khi dang co lenh (dac ta muc 4)
   }

   //--- Dang cho khop trong cua so K bar ---//
   if(gState == STATE_PENDING)
   {
      gBarsSincePending++;
      if(gBarsSincePending >= KFor(gCurrentEventType))
      {
         CancelPendingOrders();
         gCountPendingExpired++;
         gState = STATE_IDLE;
      }
      return; // khong xu ly su kien moi khi dang cho
   }

   //--- STATE_IDLE: kiem tra su kien tiep theo ---//
   // File su kien chua ca cac ngay RAT XA VE TRUOC pham vi backtest (vd NFP tu 1955, CPI
   // tu 1949 - chi Claims moi loc san tu 2017). Neu khong fast-forward qua backlog nay,
   // bar DAU TIEN cua backtest se lien tuc "kich hoat" hang tram su kien qua khu don don,
   // dung sai gia bar dau backtest cho tat ca (bug phat hien qua kiem tra funnel counter
   // - events_total ban dau = tong so dong file thay vi so su kien THAT trong khoang test).
   int staleThresholdSec = InpStaleEventHours * 3600;
   while(gEventCursor < gEventCount && (long)(t0 - EventBarTime[gEventCursor]) > staleThresholdSec)
   {
      gCountSkippedStale++;
      gEventCursor++;
   }

   if(gEventCursor >= gEventCount) return;
   if(t0 < EventBarTime[gEventCursor]) return; // chua toi bar su kien tiep theo

   int evType = EventTypeArr[gEventCursor];
   gEventCursor++;
   gCountEventsTotal++;

   // Range tham chieu = high/low cua bar H1 NGAY TRUOC bar su kien (dac ta muc 2)
   double rangeHigh = iHigh(_Symbol, PERIOD_CURRENT, 1);
   double rangeLow  = iLow(_Symbol, PERIOD_CURRENT, 1);

   // Safety net moi: spread bat thuong tai bar su kien -> huy, khong giao dich (dac ta muc 4)
   long spreadPts = SymbolInfoInteger(_Symbol, SYMBOL_SPREAD);
   if(spreadPts > InpMaxSpreadPoints)
   {
      PrintFormat("NewsStraddleBreakout: BO QUA su kien %s luc %s - spread %d diem > nguong %d",
                  EventTypeName(evType), TimeToString(t0), spreadPts, InpMaxSpreadPoints);
      gCountSkippedSpread++;
      return;
   }

   // ATR tai bar su kien, KHONG nhin truoc - dung gia tri ATR da dong tai shift1 (dac ta muc 3)
   double atrBuf[1];
   if(CopyBuffer(hATR, 0, 1, 1, atrBuf) != 1 || atrBuf[0] <= 0)
   {
      PrintFormat("NewsStraddleBreakout: BO QUA su kien %s - khong lay duoc ATR hop le", EventTypeName(evType));
      gCountSkippedATR++;
      return;
   }
   double slDist = atrBuf[0] * InpSLATRMult;

   // Buffer entry (thu nghiem - prompt_claude_code_test_buffer_entry.md): dat bracket CACH
   // XA range goc 1 khoang = InpEntryBufferATRMult * ATR, thay vi dung tai rangeHigh/rangeLow.
   // Muc dich: giam ty le "ca 2 muc cung bi cham trong 1 bar" (dao chieu nhanh - nhom lo nang
   // da xac dinh o rule_corrections.md [2026-07-04]). Buffer=0 = hanh vi goc, khong doi.
   double entryBuffer = atrBuf[0] * InpEntryBufferATRMult;
   double entryHigh = rangeHigh + entryBuffer;
   double entryLow  = rangeLow  - entryBuffer;

   double lots = NormalizeLots(InpLots);
   double buySL  = NormalizeDouble(entryHigh - slDist, _Digits);
   double sellSL = NormalizeDouble(entryLow  + slDist, _Digits);

   bool okBuy = trade.BuyStop(lots, NormalizeDouble(entryHigh, _Digits), _Symbol, buySL, 0.0, ORDER_TIME_GTC, 0,
                               "NSB " + EventTypeName(evType) + " BUYSTOP");
   ulong buyTicket = trade.ResultOrder();
   bool okSell = trade.SellStop(lots, NormalizeDouble(entryLow, _Digits), _Symbol, sellSL, 0.0, ORDER_TIME_GTC, 0,
                                 "NSB " + EventTypeName(evType) + " SELLSTOP");
   ulong sellTicket = trade.ResultOrder();

   if(!okBuy || !okSell)
   {
      // Neu 1 trong 2 that bai, huy ben con lai (neu dat duoc) - tranh mot chieu khong theo dac ta
      if(okBuy  && OrderSelect(buyTicket))  trade.OrderDelete(buyTicket);
      if(okSell && OrderSelect(sellTicket)) trade.OrderDelete(sellTicket);
      PrintFormat("NewsStraddleBreakout: LOI dat lenh cho cho su kien %s luc %s - okBuy=%d okSell=%d",
                  EventTypeName(evType), TimeToString(t0), okBuy, okSell);
      return;
   }

   gBuyStopTicket = buyTicket;
   gSellStopTicket = sellTicket;
   gCurrentEventType = evType;
   gBarsSincePending = 0;
   gState = STATE_PENDING;
}
