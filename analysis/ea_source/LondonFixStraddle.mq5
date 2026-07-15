//+------------------------------------------------------------------+
//| LondonFixStraddle.mq5                                            |
//| Nhom J (2026-07-05) - domain MOI: London Gold Fix (LBMA PM fix,   |
//| 15:00 Europe/London, MOI NGAY LAM VIEC) - dua theo dung 2 tuyen bo|
//| literature da web-search verify (ScienceDirect, Cambridge         |
//| Financial History Review, LBMA Alchemist): bien dong mo rong quanh|
//| gio fix (Confirmed rat manh, p=1.5e-230 - test_group_j1) va dao   |
//| chieu 1 phan sau fix. AM fix (10:30) KHONG co tin hieu theo pilot -|
//| CHI code PM fix, dung yeu cau task.                                |
//|                                                                    |
//| Kien truc COPY tu NewsStraddleBreakout.mq5 (da qua kiem chung tick |
//| that/Model=0 that) - don gian hoa vi CHI 1 loai su kien (PMFIX),   |
//| khong can phan biet macro/claims. Logic entry/exit GIONG HET       |
//| NewsStraddleBreakout muc 2-3 (bracket order tai high/low bar TRUOC |
//| bar fix, K bar cho khop, SL=2xATR(14), dong cung N bar sau entry). |
//|                                                                    |
//| K/N test dung 4 cap CU THE Cowork da pre-register (khong phai full |
//| cross product K in {1,2} x N in {1,3,6,10}): (1,1)(2,3)(1,6)(2,10) |
//| - chinh qua input InpK/InpN cho tung lan chay rieng.               |
//+------------------------------------------------------------------+
#property strict
#include <Trade/Trade.mqh>
CTrade trade;

enum ENUM_EA_STATE { STATE_IDLE, STATE_PENDING, STATE_INTRADE };

//------------------------------ Inputs ------------------------------//
input group "=== Nguon su kien ==="
input string InpEventsFile = "LondonFixStraddle\\london_fix_events.csv";

input group "=== K/N (dung 1 trong 4 cap da pre-register: (1,1)(2,3)(1,6)(2,10)) ==="
input int InpK = 1;   // cua so cho khop (bar ke tu bar fix)
input int InpN = 1;   // giu lenh (bar ke tu bar VAO LENH)

input group "=== Risk (ATR-based SL, khong co TP co dinh) ==="
input int    InpATRPeriod = 14;
input double InpSLATRMult = 2.0;

input group "=== Money management ==="
input double InpLots  = 0.01;
input ulong  InpMagic = 20260705;

input group "=== Safety net (giong NewsStraddleBreakout muc 4) ==="
input int InpMaxSpreadPoints = 1000;

input group "=== Noi bo (fast-forward backlog su kien cu, giong NewsStraddleBreakout) ==="
input int InpStaleEventHours = 48;

//------------------------------ Event schedule state ------------------------------//
datetime EventBarTime[];
int      gEventCount = 0;
int      gEventCursor = 0;

//------------------------------ State machine ------------------------------//
ENUM_EA_STATE gState = STATE_IDLE;
ulong    gBuyStopTicket = 0;
ulong    gSellStopTicket = 0;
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
bool LoadEvents()
{
   int handle = FileOpen(InpEventsFile, FILE_READ | FILE_CSV | FILE_ANSI | FILE_COMMON, ',');
   if(handle == INVALID_HANDLE)
   {
      Print("LondonFixStraddle: khong mo duoc file su kien '", InpEventsFile, "' - err=", GetLastError());
      return false;
   }
   if(!FileIsEnding(handle))
   {
      FileReadString(handle); // header col1
      FileReadString(handle); // header col2
   }
   int n = 0;
   ArrayResize(EventBarTime, 1000);
   while(!FileIsEnding(handle))
   {
      string s1 = FileReadString(handle);
      if(StringLen(s1) == 0) break;
      FileReadString(handle); // event_type - luon "PMFIX", khong can luu
      datetime t = StringToTime(s1);
      if(n >= ArraySize(EventBarTime)) ArrayResize(EventBarTime, n + 1000);
      EventBarTime[n] = t;
      n++;
   }
   FileClose(handle);
   ArrayResize(EventBarTime, n);
   gEventCount = n;
   Print("LondonFixStraddle: da doc ", n, " su kien PM fix tu ", InpEventsFile);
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
      Print("LondonFixStraddle: khong tao duoc ATR handle");
      return(INIT_FAILED);
   }

   if(!LoadEvents())
   {
      Print("LondonFixStraddle: KHONG doc duoc file su kien - dung lai.");
      return(INIT_FAILED);
   }

   gEventCursor = 0;
   gState = STATE_IDLE;
   gBuyStopTicket = 0;
   gSellStopTicket = 0;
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
   PrintFormat("LondonFixStraddle FUNNEL: events_total=%d skipped_stale=%d skipped_spread=%d skipped_atr=%d "
               "pending_expired=%d both_filled_voided=%d actual_entries=%d",
               gCountEventsTotal, gCountSkippedStale, gCountSkippedSpread, gCountSkippedATR,
               gCountPendingExpired, gCountBothFilled, gCountEntries);
}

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

   if(CountPositionsForMagic() >= 2)
   {
      CloseAllPositionsForMagic();
      if(CountPositionsForMagic() <= 1)
      {
         // Chi tinh la "ca 2 cung khop" khi da dong het VE 1 vi the con lai (that su ca 2
         // cung khop 1 bracket) - neu dong that bai (Market closed), giu nguyen INTRADE de
         // OnTick bar tiep theo tu xu ly qua nhanh N-bar-exit retry logic, tranh dem sai.
         gCountEntries--;
         gCountBothFilled++;
         gState = STATE_IDLE;
         gBuyStopTicket = 0;
         gSellStopTicket = 0;
         Print("LondonFixStraddle: CA 2 BEN cung khop trong cung 1 cap lenh cho - huy ca 2 vi the");
      }
   }
}

//+------------------------------------------------------------------+
void OnTick()
{
   datetime t0 = iTime(_Symbol, PERIOD_CURRENT, 0);
   if(t0 == last_bar_time) return;
   last_bar_time = t0;

   if(gState == STATE_INTRADE)
   {
      gBarsInTrade++;
      if(gBarsInTrade >= InpN)
      {
         // BUG THAT (phat hien 2026-07-05): trade.PositionClose() co the THAT BAI im lang
         // (vd "Market closed" - MT5 co khoang dung bao tri hang ngay luc 21:00 UTC, gap
         // ~335/337 lan trong toan bo backtest). Neu khong kiem tra ket qua, EA cu tuong da
         // dong xong, chuyen ve IDLE, roi vao lenh MOI cho su kien tiep theo - vi the CU con
         // sot lai sau do bi "don" chung voi vi the MOI, bi nham thanh "ca 2 ben cung khop"
         // (gia mao - khong phai 2 canh cua CUNG 1 cap lenh cho cung khop that). Da xac nhan
         // qua rerun deterministic (Model=0 cho ra ket qua GIONG HET khi chay lai cung config)
         // - khong phai do tick gia lap ngau nhien, la bug that trong code nay.
         CloseAllPositionsForMagic();
         if(CountPositionsForMagic() == 0)
         {
            gBuyStopTicket = 0;
            gSellStopTicket = 0;
            gState = STATE_IDLE;
         }
         // Neu van con vi the (dong that bai) - KHONG chuyen IDLE, giu nguyen INTRADE de
         // OnTick bar tiep theo tu dong thu lai (gBarsInTrade van >= InpN nen dieu kien van
         // dung), cho toi khi dong thanh cong that su.
      }
      return;
   }

   if(gState == STATE_PENDING)
   {
      gBarsSincePending++;
      if(gBarsSincePending >= InpK)
      {
         CancelPendingOrders();
         gCountPendingExpired++;
         gState = STATE_IDLE;
      }
      return;
   }

   int staleThresholdSec = InpStaleEventHours * 3600;
   while(gEventCursor < gEventCount && (long)(t0 - EventBarTime[gEventCursor]) > staleThresholdSec)
   {
      gCountSkippedStale++;
      gEventCursor++;
   }

   if(gEventCursor >= gEventCount) return;
   if(t0 < EventBarTime[gEventCursor]) return;

   gEventCursor++;
   gCountEventsTotal++;

   double rangeHigh = iHigh(_Symbol, PERIOD_CURRENT, 1);
   double rangeLow  = iLow(_Symbol, PERIOD_CURRENT, 1);

   long spreadPts = SymbolInfoInteger(_Symbol, SYMBOL_SPREAD);
   if(spreadPts > InpMaxSpreadPoints)
   {
      PrintFormat("LondonFixStraddle: BO QUA su kien luc %s - spread %d diem > nguong %d",
                  TimeToString(t0), spreadPts, InpMaxSpreadPoints);
      gCountSkippedSpread++;
      return;
   }

   double atrBuf[1];
   if(CopyBuffer(hATR, 0, 1, 1, atrBuf) != 1 || atrBuf[0] <= 0)
   {
      Print("LondonFixStraddle: BO QUA su kien - khong lay duoc ATR hop le");
      gCountSkippedATR++;
      return;
   }
   double slDist = atrBuf[0] * InpSLATRMult;

   double lots = NormalizeLots(InpLots);
   double buySL  = NormalizeDouble(rangeHigh - slDist, _Digits);
   double sellSL = NormalizeDouble(rangeLow  + slDist, _Digits);

   bool okBuy = trade.BuyStop(lots, rangeHigh, _Symbol, buySL, 0.0, ORDER_TIME_GTC, 0, "PMFIX BUYSTOP");
   ulong buyTicket = trade.ResultOrder();
   bool okSell = trade.SellStop(lots, rangeLow, _Symbol, sellSL, 0.0, ORDER_TIME_GTC, 0, "PMFIX SELLSTOP");
   ulong sellTicket = trade.ResultOrder();

   if(!okBuy || !okSell)
   {
      if(okBuy  && OrderSelect(buyTicket))  trade.OrderDelete(buyTicket);
      if(okSell && OrderSelect(sellTicket)) trade.OrderDelete(sellTicket);
      PrintFormat("LondonFixStraddle: LOI dat lenh cho luc %s - okBuy=%d okSell=%d", TimeToString(t0), okBuy, okSell);
      return;
   }

   gBuyStopTicket = buyTicket;
   gSellStopTicket = sellTicket;
   gBarsSincePending = 0;
   gState = STATE_PENDING;
}
