
==========================================================================================
SLUG bullish-bollinger-breakout-long-1-hour-strategy  symbol=AMD tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Echo"
  60min Chart Break Through 60min Bollinger Bands ® (20, 2, 2, 0, close), Up
  60min Exponential Moving Average (20, 0, close) > 60min Exponential Moving Average (50, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    PRICE-VERB: {'verb': 'Break Through', 'ent': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Up]off=0", 'off': 0}
    CMP ent: {'a': "Exponential Moving Average(['20', '0', 'close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.15, 'after_close': False}, {'kind': 'sl', 'pct': 0.03, 'after_close': False}]

==========================================================================================
SLUG macd-crossover-long-1-hour-strategy  symbol=SHOP tf=60m side=long special=None
RAW ENTRY:
All of the following: # "X-ray"
  D MACD (12, 26, 9, close), MACD Crosses ↗ D MACD (12, 26, 9, close), Signal
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': 'Crosses ↗', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.21, 'after_close': True}, {'kind': 'sl', 'pct': 0.07, 'after_close': True}]

==========================================================================================
SLUG dema-crossover-long-30-min-strategy  symbol=QQQ tf=30m side=long special=None
RAW ENTRY:
All of the following: # "Lima"
  30min Exponential Moving Average, Double (25, 0, close) Crosses ↗ 30min Exponential Moving Average, Double (50, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average, Double(['25', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average, Double(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Delta"
  30min Exponential Moving Average, Double (25, 0, close) Crosses ↘ 30min Exponential Moving Average, Double (50, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average, Double(['25', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Exponential Moving Average, Double(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG hammer-candlestick-reversal-long-1-hour-strategy  symbol=OXY tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Quebec"
  60min Chart(close) (3 candles ago) < 60min Chart(open) (3 candles ago)
  60min Chart(close) (2 candles ago) < 60min Chart(open) (2 candles ago)
  60min Hammer Evolves (1 candles ago)
  60min Chart(close) > 60min Chart(high) (1 candles ago)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=3", 'op': '<', 'b': "Chart(['open'])[None]off=3", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=2", 'op': '<', 'b': "Chart(['open'])[None]off=2", 'off': 0}
    PATTERN: {'pat': 'Hammer', 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Chart(['high'])[None]off=1", 'off': 0}
EXIT TABLE -> [{'kind': 'timeout', 'n': 10, 'pnl_cond': None}, {'kind': 'trail', 'pct': 0.02, 'after_close': False}]

==========================================================================================
SLUG williams-r-reversal-long-daily-strategy  symbol=META tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Alpha"
  D Williams %R (14, -20, -80) > -25
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP const: {'a': "Williams %R(['14', '-20', '-80'])[None]off=0", 'op': '>', 'const': -25.0, 'off': 0}
RAW EXIT:
All of the following: # "Sierra"
  D Williams %R (14, -20, -80) < -75
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP const: {'a': "Williams %R(['14', '-20', '-80'])[None]off=0", 'op': '<', 'const': -75.0, 'off': 0}
(special: DSL kept as source of record only)

==========================================================================================
SLUG 68bf4f-turtle-trader-long-daily-both-systems  symbol=BTCUSDT tf=1d side=long special={'kind': 'turtle', 'atr_mult': 2.0}
RAW ENTRY:
Any of the following: # X-ray
  All of the following: # System 1 Entry
      D Turtle Trading Strategy (Long-Only) (yes, yes, yes, yes, 2), System 1 Entry Signal emerged
  All of the following: # System 2 Entry
      D Turtle Trading Strategy (Long-Only) (yes, yes, yes, yes, 2), System 2 Entry Signal emerged
PARSED ENTRY:
RAW EXIT:
Any of the following: # Tango
  All of the following: # ATR Stop Hit
      D Turtle Trading Strategy (Long-Only) (yes, yes, yes, yes, 2), ATR Stop Exit Signal emerged
  All of the following: # System 1 Exit
      D Turtle Trading Strategy (Long-Only) (yes, yes, yes, yes, 2), System 1 Exit Signal emerged
  All of the following: # System 2 Exit
      D Turtle Trading Strategy (Long-Only) (yes, yes, yes, yes, 2), System 2 Exit Signal emerged
PARSED EXIT:

==========================================================================================
SLUG 683755-5-20-ema-bull-cross-long-1-hour  symbol=SPY tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Lima"
  60min Exponential Moving Average (5, 0, close) Crosses ↗ 60min Exponential Moving Average (20, 0, close)
  All of the following:
      60min Chart(close) > 60min Exponential Moving Average (5, 0, close)
      All of the following:
          60min Chart(close) > 60min Exponential Moving Average (20, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['5', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average(['20', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
    ALL of the following
      CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['5', '0', 'close'])[None]off=0", 'off': 0}
      ALL of the following
        CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['20', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.03, 'after_close': False}, {'kind': 'sl', 'pct': 0.015, 'after_close': False}]

==========================================================================================
SLUG 683750-turtle-traders-long-daily  symbol=AVGO tf=1d side=long special=None
RAW ENTRY:
Any of the following: # Turtle Traders Long
  All of the following:
      D Chart Break Through D Donchian Channels (20, 0), Up (1 candles ago)
      D Chart(open) < D Donchian Channels (20, 0), Up (1 candles ago)
  All of the following:
      D Chart Break Through D Donchian Channels (55, 0), Up (1 candles ago)
      D Chart(open) < D Donchian Channels (55, 0), Up (1 candles ago)
PARSED ENTRY:
ALL of the following
  ANY of the following
    ALL of the following
      PRICE-VERB: {'verb': 'Break Through', 'ent': "Donchian Channels(['20', '0'])[Up]off=1", 'off': 0}
      CMP ent: {'a': "Chart(['open'])[None]off=0", 'op': '<', 'b': "Donchian Channels(['20', '0'])[Up]off=1", 'off': 0}
    ALL of the following
      PRICE-VERB: {'verb': 'Break Through', 'ent': "Donchian Channels(['55', '0'])[Up]off=1", 'off': 0}
      CMP ent: {'a': "Chart(['open'])[None]off=0", 'op': '<', 'b': "Donchian Channels(['55', '0'])[Up]off=1", 'off': 0}
RAW EXIT:
Any of the following: # "Golf"
  D Chart(low) < D Range (10, 0), Low (1 candles ago)
  D Chart(low) < D Range (20, 0), Low (1 candles ago)
PARSED EXIT:
ALL of the following
  ANY of the following
    CMP ent: {'a': "Chart(['low'])[None]off=0", 'op': '<', 'b': "Range(['10', '0'])[Low]off=1", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=0", 'op': '<', 'b': "Range(['20', '0'])[Low]off=1", 'off': 0}

==========================================================================================
SLUG 68374c-macd-cross-long-daily  symbol=TSLA tf=1d side=long special=None
RAW ENTRY:
All of the following: # Mike
  D MACD (12, 26, 9, close) Crosses ↗ D MACD (12, 26, 9, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "MACD(['12', '26', '9', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # X-ray
  D MACD (12, 26, 9, close), MACD Crosses ↘ D MACD (12, 26, 9, close), Signal
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': 'Crosses ↘', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG 69e37d-daily-stock-pick-tqqq-long-term-winner  symbol=TQQQ tf=1w side=long special=None
RAW ENTRY:
All of the following: # Closing price above 50-week SMA and 9-week SMA turns positive
  W Chart(close) > W SMA(50,bars)
  W SMA(9,bars) > W SMA(9,bars) (1 candles ago)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "SMA(['50', 'bars'])[None]off=0", 'off': 0}
    CMP ent: {'a': "SMA(['9', 'bars'])[None]off=0", 'op': '>', 'b': "SMA(['9', 'bars'])[None]off=1", 'off': 0}
RAW EXIT:
All of the following: # Price closes below 50 SMA and 9 SMA turns negative
  W Chart(close) < W SMA(50,bars)
  W SMA(9,bars) < W SMA(9,bars) (1 candles ago)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "SMA(['50', 'bars'])[None]off=0", 'off': 0}
    CMP ent: {'a': "SMA(['9', 'bars'])[None]off=0", 'op': '<', 'b': "SMA(['9', 'bars'])[None]off=1", 'off': 0}

==========================================================================================
SLUG 69e37c-daily-stock-pick-buy-the-dip-from-goldman-sachs  symbol=SPY tf=1d side=long special=None
RAW ENTRY:
All of the following: # Zulu
  D Chart(close) ≤ D Range (50, 0), High by at least 5 %
PARSED ENTRY:
ALL of the following
  ALL of the following
    BY-AT-LEAST: {'a': "Chart(['close'])[None]off=0", 'op': '≤', 'b': "Range(['50', '0'])[High]off=0", 'pct': 5.0, 'off': 0}
EXIT TABLE -> [{'kind': 'timeout', 'n': 63, 'pnl_cond': None}]

==========================================================================================
SLUG 69dfe3-daily-stock-pick-vwap-strategy  symbol=SPY tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Charlie"
  D Chart(close) < D Volume Weighted Average Price (14, 0, hlc3)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Volume Weighted Average Price(['14', '0', 'hlc3'])[None]off=0", 'off': 0}
RAW EXIT:
Any of the following: # Echo
  D RSI (14, 70, 30, close) > 60
PARSED EXIT:
ALL of the following
  ANY of the following
    CMP const: {'a': "RSI(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'const': 60.0, 'off': 0}

==========================================================================================
SLUG 69dfe4-daily-stock-pick-tesla-strategy-daily  symbol=TSLA tf=1d side=long special=None
RAW ENTRY:
All of the following: # Quebec
  D RSI (14, 70, 30, close) > 50
  D MACD (12, 26, 9, close) Increased
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP const: {'a': "RSI(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'const': 50.0, 'off': 0}
    INCR: {'ent': "MACD(['12', '26', '9', 'close'])[None]off=0", 'up': True, 'off': 0}
RAW EXIT:
All of the following: # Foxtrot
  D RSI (14, 70, 30, close) < 50
  D MACD (12, 26, 9, close) Decreased
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP const: {'a': "RSI(['14', '70', '30', 'close'])[None]off=0", 'op': '<', 'const': 50.0, 'off': 0}
    INCR: {'ent': "MACD(['12', '26', '9', 'close'])[None]off=0", 'up': False, 'off': 0}

==========================================================================================
SLUG 6851c4-udow-15-min-money-maker  symbol=UDOW tf=15m side=long special=None
RAW ENTRY:
Any of the following: # Kevin In Candles
  All of the following: # Engulf IN
      15min Engulfing Bullish Evolves
      15min Relative Volume (20, SMA, 1) ≥ 0.66
      All of the following: # Everything BAD
          15min MACD (12, 26, 9, close), MACD > 15min MACD (12, 26, 9, close), Signal
  All of the following: # ENTER-Kicker
      15min Kicker Bullish Evolves
      15min Relative Volume (20, SMA, 1) > 1.25
      All of the following: # Everything BAD
          15min MACD (12, 26, 9, close), MACD > 15min MACD (12, 26, 9, close), Signal
          15min Simple Moving Average (20, 0, close) > 15min Simple Moving Average (50, 0, close)
  All of the following: # ENTER-Tweezer
      15min Tweezer Bottom Evolves
      15min RSI with Bollinger Bands® (14, 20, 2, 2, close), RSI ≤ 65
      All of the following: # Everything BAD
          15min MACD (12, 26, 9, close), MACD > 15min MACD (12, 26, 9, close), Signal
          15min Simple Moving Average (20, 0, close) > 15min Simple Moving Average (50, 0, close)
All of the following: # dragon
  15min Dragon Fly Doji Evolves
  All of the following: # Everything BAD
      15min MACD (12, 26, 9, close), MACD > 15min MACD (12, 26, 9, close), Signal
      15min Simple Moving Average (20, 0, close) > 15min Simple Moving Average (50, 0, close)
All of the following: # 01Enter-4hr
  15min MACD (12, 26, 9, close), MACD Crosses ↗ 15min MACD (12, 26, 9, close), Signal
  All of the following: # Everything BAD
      15min Exponential Moving Average (8, 0, close) > 15min Simple Moving Average (20, 0, close)
      15min Simple Moving Average (20, 0, close) > 15min Simple Moving Average (50, 0, close)
      15min Simple Moving Average (50, 0, close) > 15min Simple Moving Average (200, 0, close)
PARSED ENTRY:
ALL of the following
  ANY of the following
    ALL of the following
      PATTERN: {'pat': 'Engulfing Bullish', 'off': 0}
      CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '≥', 'const': 0.66, 'off': 0}
      ALL of the following
        CMP ent: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': '>', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'off': 0}
    ALL of the following
      PATTERN: {'pat': 'Kicker Bullish', 'off': 0}
      CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '>', 'const': 1.25, 'off': 0}
      ALL of the following
        CMP ent: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': '>', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'off': 0}
        CMP ent: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
    ALL of the following
      PATTERN: {'pat': 'Tweezer Bottom', 'off': 0}
      CMP const: {'a': "RSI with Bollinger Bands®(['14', '20', '2', '2', 'close'])[RSI]off=0", 'op': '≤', 'const': 65.0, 'off': 0}
      ALL of the following
        CMP ent: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': '>', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'off': 0}
        CMP ent: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
  ALL of the following
    PATTERN: {'pat': 'Dragon Fly Doji', 'off': 0}
    ALL of the following
      CMP ent: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': '>', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'off': 0}
      CMP ent: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
  ALL of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': 'Crosses ↗', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'const': None, 'off': 0}
    ALL of the following
      CMP ent: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'off': 0}
      CMP ent: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
      CMP ent: {'a': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['200', '0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
Any of the following: # Kevins Bears
  All of the following: # Exit-Harami
      15min Harami Bearish Evolves
  All of the following: # Exit-Kicker
      15min Kicker Bearish Evolves
      15min Relative Volume (20, SMA, 1) > 0.75
  All of the following: # Tweez Out
      15min Tweezer Top Evolves
      15min RSI with Bollinger Bands® (14, 20, 2, 2, close), RSI ≥ 50
  All of the following: # Hanging Man
      15min Hanging Man Evolves
All of the following: # Everything BAD
  15min Exponential Moving Average (8, 0, close) < 15min Simple Moving Average (20, 0, close)
  15min Simple Moving Average (20, 0, close) < 15min Simple Moving Average (50, 0, close)
  15min MACD (12, 26, 9, close), MACD Crosses ↘ 15min MACD (12, 26, 9, close), Signal
All of the following: # To the GRAVE
  15min Gravestone Doji Evolves
  15min Relative Strength Index (14, 70, 30, close) > 60
PARSED EXIT:
ALL of the following
  ANY of the following
    ALL of the following
      PATTERN: {'pat': 'Harami Bearish', 'off': 0}
    ALL of the following
      PATTERN: {'pat': 'Kicker Bearish', 'off': 0}
      CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '>', 'const': 0.75, 'off': 0}
    ALL of the following
      PATTERN: {'pat': 'Tweezer Top', 'off': 0}
      CMP const: {'a': "RSI with Bollinger Bands®(['14', '20', '2', '2', 'close'])[RSI]off=0", 'op': '≥', 'const': 50.0, 'off': 0}
    ALL of the following
      PATTERN: {'pat': 'Hanging Man', 'off': 0}
  ALL of the following
    CMP ent: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': '<', 'b': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': '<', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': 'Crosses ↘', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'const': None, 'off': 0}
  ALL of the following
    PATTERN: {'pat': 'Gravestone Doji', 'off': 0}
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'const': 60.0, 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.09, 'after_close': True}, {'kind': 'sl', 'pct': 0.03, 'after_close': False}]

==========================================================================================
SLUG 69dfe3-daily-stock-pick-liberation-day-weekly-strategy  symbol=VOO tf=1w side=long special=None
RAW ENTRY:
All of the following: # X-ray
  W Chart(close) > W Simple Moving Average (15, 0, close) (2 candles ago)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['15', '0', 'close'])[None]off=2", 'off': 0}
RAW EXIT:
All of the following: # Tango
  W Chart(close) < W Simple Moving Average (21, 0, close)
  W MACD (12, 26, 9, close) Decreased
  W RSI (14, 70, 30, close) < 60
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Simple Moving Average(['21', '0', 'close'])[None]off=0", 'off': 0}
    INCR: {'ent': "MACD(['12', '26', '9', 'close'])[None]off=0", 'up': False, 'off': 0}
    CMP const: {'a': "RSI(['14', '70', '30', 'close'])[None]off=0", 'op': '<', 'const': 60.0, 'off': 0}

==========================================================================================
SLUG 68374d-8-21-ema-cross-long-daily  symbol=TSLA tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Delta"
  D Exponential Moving Average (8, 0, close) Crosses ↗ D Exponential Moving Average (21, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Oscar"
  D Exponential Moving Average (8, 0, close) Crosses ↘ D Exponential Moving Average (21, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG 68371a-orb-long-15-min  symbol=SPY tf=15m side=long special=None
RAW ENTRY:
All of the following: # "Zulu"
  15min Chart(close) > 15min Range/Today's opening, High
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Range/Today's opening, High([])[None]off=0", 'off': 0}
RAW EXIT:
Any of the following: # "Sierra"
  15min Candle Time > 1500
PARSED EXIT:
ALL of the following
  ANY of the following
    CANDLETIME: {'hhmm': 1500, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.01, 'after_close': True}]

==========================================================================================
SLUG momentum-reversal-long-15-min-strategy  symbol=DIA tf=15m side=long special=None
RAW ENTRY:
All of the following: # "Yankee"
  15min Momentum (5, close) Increased
  Any of the following: # Reversal Candle Entry 2
      15min Doji Evolves
      15min Hammer Evolves
      15min Engulfing Bullish Evolves
PARSED ENTRY:
ALL of the following
  ALL of the following
    INCR: {'ent': "Momentum(['5', 'close'])[None]off=0", 'up': True, 'off': 0}
    ANY of the following
      PATTERN: {'pat': 'Doji', 'off': 0}
      PATTERN: {'pat': 'Hammer', 'off': 0}
      PATTERN: {'pat': 'Engulfing Bullish', 'off': 0}
RAW EXIT:
All of the following: # "Uniform"
  15min Momentum (5, close) Decreased
  Any of the following: # Reversal Candle: Exit Condition
      15min Doji Evolves
      15min Engulfing Bearish Evolves
      15min Inverted Hammer Evolves
PARSED EXIT:
ALL of the following
  ALL of the following
    INCR: {'ent': "Momentum(['5', 'close'])[None]off=0", 'up': False, 'off': 0}
    ANY of the following
      PATTERN: {'pat': 'Doji', 'off': 0}
      PATTERN: {'pat': 'Engulfing Bearish', 'off': 0}
      PATTERN: {'pat': 'Inverted Hammer', 'off': 0}
(special: DSL kept as source of record only)

==========================================================================================
SLUG 6977b4-orb-trading-strategy-backtest-3r-short  symbol=SPY tf=5m side=SHORT special={'kind': 'orb3r', 'direction': -1}
RAW ENTRY:
All of the following: # Papa
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Entry: Short (Strategy) Signal emerged
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Safe Entry Window Signal active
PARSED ENTRY:
RAW EXIT:
Any of the following: # Lima
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Session Exit Signal emerged
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Stop: Short Signal emerged
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Target: Short 3R Signal emerged
PARSED EXIT:

==========================================================================================
SLUG ema-crossover-long-30-min-strategy  symbol=TSLA tf=30m side=long special=None
RAW ENTRY:
All of the following: # "Mike"
  30min Exponential Moving Average (13, 0, close) Crosses ↗ 30min Exponential Moving Average (26, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['13', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average(['26', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Kilo"
  30min Exponential Moving Average (13, 0, close) Crosses ↘ 30min Exponential Moving Average (26, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['13', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Exponential Moving Average(['26', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.015, 'after_close': False}]

==========================================================================================
SLUG candle-pattern-volume-long-15-min-strategy  symbol=AAPL tf=15m side=long special=None
RAW ENTRY:
All of the following: # "X-ray"
  15min Relative Volume (20, SMA, 1) > 2
  Any of the following:
      15min Hammer Evolves
      15min Engulfing Bullish Evolves
      15min Doji Evolves
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '>', 'const': 2.0, 'off': 0}
    ANY of the following
      PATTERN: {'pat': 'Hammer', 'off': 0}
      PATTERN: {'pat': 'Engulfing Bullish', 'off': 0}
      PATTERN: {'pat': 'Doji', 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.05, 'after_close': False}, {'kind': 'sl', 'pct': 0.02, 'after_close': False}]

==========================================================================================
SLUG williams-r-and-macd-long-15-min-strategy  symbol=AAPL tf=15m side=long special=None
RAW ENTRY:
All of the following: # "Lima"
  15min Williams %R (14, -20, -80) Crosses ↗ -80
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Williams %R(['14', '-20', '-80'])[None]off=0", 'op': 'Crosses ↗', 'b': '-80([])[None]off=0', 'const': -80.0, 'off': 0}
RAW EXIT:
Any of the following: # "India"
  15min MACD (12, 26, 9, close), MACD Crosses ↘ 15min MACD (12, 26, 9, close), Signal
  15min Relative Strength Index (14, 70, 30, close) > 80
PARSED EXIT:
ALL of the following
  ANY of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': 'Crosses ↘', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'const': None, 'off': 0}
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'const': 80.0, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.07, 'after_close': False}]
(special: DSL kept as source of record only)

==========================================================================================
SLUG 6977b3-orb-trading-strategy-backtest-3r-long  symbol=SPY tf=5m side=long special={'kind': 'orb3r', 'direction': 1}
RAW ENTRY:
All of the following: # Papa
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Entry: Long (Strategy) Signal emerged
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Safe Entry Window Signal active
PARSED ENTRY:
RAW EXIT:
Any of the following: # Lima
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Session Exit Signal emerged
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Stop: Long Signal emerged
  All of the following:
      5min ORB Trading Strategy Indicator (New York (9:30 AM ET), Auto, no, yes, yes, yes, no, yes, no, no), Target: Long 3R Signal emerged
PARSED EXIT:

==========================================================================================
SLUG 683724-20-50-sma-cross-long-daily  symbol=BTCUSDT tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Zulu"
  D Simple Moving Average (20, 0, close) Crosses ↗ D Simple Moving Average (50, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Hotel"
  D Simple Moving Average (20, 0, close) Crosses ↘ D Simple Moving Average (50, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG 68404c-golden-cross-trader-long-daily  symbol=QQQ tf=1d side=long special=None
RAW ENTRY:
All of the following: # India
  All of the following:
      D Golden/Death Cross Painter (50, 200), Fast SMA Crosses ↗ D Golden/Death Cross Painter (50, 200), Slow SMA
PARSED ENTRY:
ALL of the following
  ALL of the following
    ALL of the following
      CROSS: {'a': "Golden/Death Cross Painter(['50', '200'])[Fast SMA]off=0", 'op': 'Crosses ↗', 'b': "Golden/Death Cross Painter(['50', '200'])[Slow SMA]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # Papa
  All of the following:
      D Golden/Death Cross Painter (50, 200), Fast SMA Crosses ↘ D Golden/Death Cross Painter (50, 200), Slow SMA
PARSED EXIT:
ALL of the following
  ALL of the following
    ALL of the following
      CROSS: {'a': "Golden/Death Cross Painter(['50', '200'])[Fast SMA]off=0", 'op': 'Crosses ↘', 'b': "Golden/Death Cross Painter(['50', '200'])[Slow SMA]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG 68375c-rvol-reversal-long-15-min  symbol=HOOD tf=15m side=long special=None
RAW ENTRY:
All of the following: # RVOL Entry
  15min Relative Volume (20, SMA, 1) > 2.5
  15min Chart(close) < 15min Exponential Moving Average (8, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '>', 'const': 2.5, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.015, 'after_close': True}, {'kind': 'tp', 'pct': 0.055, 'after_close': True}, {'kind': 'trail', 'pct': 0.04, 'after_close': True}, {'kind': 'timeout', 'n': 70, 'pnl_cond': None}]

==========================================================================================
SLUG 683756-supertrend-swing-long-4-hour  symbol=AAPL tf=120m side=long special=None
RAW ENTRY:
All of the following: # "Romeo"
  120min Chart(close) > 120min iST (Ladder TR, sma, true, 30, 4, high/low, true)
  120min Relative Strength Index (14, 70, 30, close) > 45
  120min Chart(close) > 120min Simple Moving Average (80, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "iST(['Ladder TR', 'sma', 'true', '30', '4', 'high/low', 'true'])[None]off=0", 'off': 0}
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'const': 45.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['80', '0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "Sierra"
  120min Chart(close) < 120min iST (Ladder TR, sma, true, 30, 4, high/low, true)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "iST(['Ladder TR', 'sma', 'true', '30', '4', 'high/low', 'true'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.015, 'after_close': True}, {'kind': 'tp', 'pct': 0.15, 'after_close': True}, {'kind': 'timeout', 'n': 80, 'pnl_cond': None}]

==========================================================================================
SLUG rsi-and-vwap-crossover-long-daily-strategy  symbol=QQQ tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Charlie"
  60min Relative Strength Index (14, 70, 30, close) > 45
  60min Chart(close) > 60min Volume Weighted Average Price (2, 0, hlc3)
  60min Chart(close) > 60min Exponential Moving Average (15, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'const': 45.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Volume Weighted Average Price(['2', '0', 'hlc3'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['15', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.035, 'after_close': True}, {'kind': 'sl', 'pct': 0.005, 'after_close': True}, {'kind': 'trail', 'pct': 0.01, 'after_close': True}]

==========================================================================================
SLUG rsi-price-divergence-long-short-1-hour-strategy  symbol=GOOG tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Bravo"
  60min Relative Strength Index (14, 70, 30, close) > 60min Relative Strength Index (14, 70, 30, close) (5 candles ago)
  60min Chart(close) < 60min Chart(close) (5 candles ago)
  60min Relative Strength Index (14, 70, 30, close) < 50
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'b': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=5", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Chart(['close'])[None]off=5", 'off': 0}
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '<', 'const': 50.0, 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.06, 'after_close': False}, {'kind': 'sl', 'pct': 0.02, 'after_close': False}, {'kind': 'trail', 'pct': 0.03, 'after_close': False}]

==========================================================================================
SLUG candlestick-reversal-long-15-min-strategy  symbol=DIA tf=15m side=long special=None
RAW ENTRY:
Any of the following: # Reversal Candle Entry 2
  15min Doji Evolves
  15min Hammer Evolves
  15min Engulfing Bullish Evolves
PARSED ENTRY:
ALL of the following
  ANY of the following
    PATTERN: {'pat': 'Doji', 'off': 0}
    PATTERN: {'pat': 'Hammer', 'off': 0}
    PATTERN: {'pat': 'Engulfing Bullish', 'off': 0}
RAW EXIT:
Any of the following: # Reversal Candle: Exit Condition
  15min Doji Evolves
  15min Engulfing Bearish Evolves
  15min Inverted Hammer Evolves
PARSED EXIT:
ALL of the following
  ANY of the following
    PATTERN: {'pat': 'Doji', 'off': 0}
    PATTERN: {'pat': 'Engulfing Bearish', 'off': 0}
    PATTERN: {'pat': 'Inverted Hammer', 'off': 0}

==========================================================================================
SLUG multiple-ema-crossover-long-15-min-strategy  symbol=F tf=15m side=long special=None
RAW ENTRY:
All of the following: # "Sierra"
  15min GMMA (3, 5, 8, 10, 12, 15, 30, 35, 40, 45, 50, 60, sma, close, 0), Fast 1 Crosses ↗ 15min GMMA (3, 5, 8, 10, 12, 15, 30, 35, 40, 45, 50, 60, sma, close, 0), Slow 1
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "GMMA(['3', '5', '8', '10', '12', '15', '30', '35', '40', '45', '50', '60', 'sma', 'close', '0'])[Fast 1]off=0", 'op': 'Crosses ↗', 'b': "GMMA(['3', '5', '8', '10', '12', '15', '30', '35', '40', '45', '50', '60', 'sma', 'close', '0'])[Slow 1]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Charlie"
  15min GMMA (3, 5, 8, 10, 12, 15, 30, 35, 40, 45, 50, 60, sma, close, 0), Fast 1 Crosses ↘ 15min GMMA (3, 5, 8, 10, 12, 15, 30, 35, 40, 45, 50, 60, sma, close, 0), Fast 2
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "GMMA(['3', '5', '8', '10', '12', '15', '30', '35', '40', '45', '50', '60', 'sma', 'close', '0'])[Fast 1]off=0", 'op': 'Crosses ↘', 'b': "GMMA(['3', '5', '8', '10', '12', '15', '30', '35', '40', '45', '50', '60', 'sma', 'close', '0'])[Fast 2]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.015, 'after_close': False}, {'kind': 'tp', 'pct': 0.05, 'after_close': False}, {'kind': 'trail', 'pct': 0.035, 'after_close': False}]

==========================================================================================
SLUG 683752-vwap-scalper-long-30-min  symbol=AAPL tf=30m side=long special=None
RAW ENTRY:
All of the following: # "Charlie"
  30min Chart(close) > 30min Volume Weighted Average Price (2, 0, hlc3)
  30min Exponential Moving Average (20, 0, close) > 30min Exponential Moving Average (50, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Volume Weighted Average Price(['2', '0', 'hlc3'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Exponential Moving Average(['20', '0', 'close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.01, 'after_close': False}, {'kind': 'tp', 'pct': 0.03, 'after_close': False}]

==========================================================================================
SLUG smoothed-ma-crossover-crypto-long-daily-strategy  symbol=BTCUSDT tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Tango"
  D Chart(close) > D Smoothed Moving Average (20, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Smoothed Moving Average(['20', '0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "Oscar"
  D Chart(close) < D Smoothed Moving Average (20, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Smoothed Moving Average(['20', '0', 'close'])[None]off=0", 'off': 0}

==========================================================================================
SLUG rsi-bullish-crossover-long-daily-strategy  symbol=QQQ tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Whiskey"
  D Relative Strength Index (2, 50, 45, close) < 5
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP const: {'a': "Relative Strength Index(['2', '50', '45', 'close'])[None]off=0", 'op': '<', 'const': 5.0, 'off': 0}
RAW EXIT:
All of the following: # "Golf"
  D Relative Strength Index (2, 50, 45, close) > 95
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP const: {'a': "Relative Strength Index(['2', '50', '45', 'close'])[None]off=0", 'op': '>', 'const': 95.0, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.04, 'after_close': True}]

==========================================================================================
SLUG vwap-crossover-long-15-min-strategy  symbol=QQQ tf=15m side=long special=None
RAW ENTRY:
All of the following: # "X-ray"
  15min Volume-Weighted Moving Average (8, 0, close) Crosses ↗ 15min Volume-Weighted Moving Average (50, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Volume-Weighted Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Volume-Weighted Moving Average(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Victor"
  15min Volume-Weighted Moving Average (8, 0, close) Crosses ↘ 15min Volume-Weighted Moving Average (50, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Volume-Weighted Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Volume-Weighted Moving Average(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.004, 'after_close': False}]

==========================================================================================
SLUG ripster-cloud-crossover-long-15-min-strategy  symbol=ADBE tf=15m side=long special=None
RAW ENTRY:
All of the following: # "Hotel"
  15min MA Cloud by Ripster (EMA, 8, 21, 0, close), MA1 Crosses ↗ 15min MA Cloud by Ripster (EMA, 8, 21, 0, close), MA2
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "MA Cloud by Ripster(['EMA', '8', '21', '0', 'close'])[MA1]off=0", 'op': 'Crosses ↗', 'b': "MA Cloud by Ripster(['EMA', '8', '21', '0', 'close'])[MA2]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Golf"
  15min MA Cloud by Ripster (EMA, 8, 21, 0, close), MA1 Crosses ↘ 15min MA Cloud by Ripster (EMA, 8, 21, 0, close), MA2
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "MA Cloud by Ripster(['EMA', '8', '21', '0', 'close'])[MA1]off=0", 'op': 'Crosses ↘', 'b': "MA Cloud by Ripster(['EMA', '8', '21', '0', 'close'])[MA2]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.015, 'after_close': False}]

==========================================================================================
SLUG 68371c-supertrend-scalper-long-30-min  symbol=QQQ tf=30m side=long special=None
RAW ENTRY:
All of the following: # "Juliett"
  30min Chart(close) > 30min iST (Ladder TR, sma, true, 20, 3, high/low, true)
  30min Relative Strength Index (14, 70, 30, close) > 50
  30min Chart(close) > 30min Simple Moving Average (90, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "iST(['Ladder TR', 'sma', 'true', '20', '3', 'high/low', 'true'])[None]off=0", 'off': 0}
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '>', 'const': 50.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['90', '0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "Mike"
  30min Chart(close) < 30min iST (Ladder TR, sma, true, 20, 4, high/low, true)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "iST(['Ladder TR', 'sma', 'true', '20', '4', 'high/low', 'true'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.01, 'after_close': True}, {'kind': 'timeout', 'n': 90, 'pnl_cond': None}, {'kind': 'tp', 'pct': 0.045, 'after_close': True}]

==========================================================================================
SLUG simple-trailing-stop-long-1-hour-strategy  symbol=AAPL tf=60m side=long special=None
RAW ENTRY:
All of the following: # Webster Power Trend Entry
  60min Exponential Moving Average (21, 0, close) > 60min Simple Moving Average (50, 0, close)
  60min Exponential Moving Average (21, 0, close) (1 candles ago) > 60min Simple Moving Average (50, 0, close) (1 candles ago)
  60min Exponential Moving Average (21, 0, close) (2 candles ago) > 60min Simple Moving Average (50, 0, close) (2 candles ago)
  60min Exponential Moving Average (21, 0, close) (3 candles ago) > 60min Simple Moving Average (50, 0, close) (3 candles ago)
  60min Exponential Moving Average (21, 0, close) (4 candles ago) > 60min Simple Moving Average (50, 0, close) (4 candles ago)
  60min Chart(low) > 60min Exponential Moving Average (21, 0, close)
  60min Chart(low) (1 candles ago) > 60min Exponential Moving Average (21, 0, close) (1 candles ago)
  60min Chart(low) (2 candles ago) > 60min Exponential Moving Average (21, 0, close) (2 candles ago)
  60min Chart(low) (3 candles ago) > 60min Exponential Moving Average (21, 0, close) (3 candles ago)
  60min Chart(low) (4 candles ago) > 60min Exponential Moving Average (21, 0, close) (4 candles ago)
  60min Chart(low) (5 candles ago) > 60min Exponential Moving Average (21, 0, close) (5 candles ago)
  60min Chart(low) (6 candles ago) > 60min Exponential Moving Average (21, 0, close) (6 candles ago)
  60min Chart(low) (7 candles ago) > 60min Exponential Moving Average (21, 0, close) (7 candles ago)
  60min Chart(low) (8 candles ago) > 60min Exponential Moving Average (21, 0, close) (8 candles ago)
  60min Chart(low) (9 candles ago) > 60min Exponential Moving Average (21, 0, close) (9 candles ago)
  60min Simple Moving Average (50, 0, close) > 60min Simple Moving Average (50, 0, close) (1 candles ago)
  60min Chart(close) > 60min Chart(open)
  60min Volume (20, SMA), MA > 1000000
  60min Chart(close) > 20
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Exponential Moving Average(['21', '0', 'close'])[None]off=1", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=1", 'off': 0}
    CMP ent: {'a': "Exponential Moving Average(['21', '0', 'close'])[None]off=2", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=2", 'off': 0}
    CMP ent: {'a': "Exponential Moving Average(['21', '0', 'close'])[None]off=3", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=3", 'off': 0}
    CMP ent: {'a': "Exponential Moving Average(['21', '0', 'close'])[None]off=4", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=4", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=1", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=1", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=2", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=2", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=3", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=3", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=4", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=4", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=5", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=5", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=6", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=6", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=7", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=7", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=8", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=8", 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=9", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=9", 'off': 0}
    CMP ent: {'a': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=1", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Chart(['open'])[None]off=0", 'off': 0}
    CMP const: {'a': "Volume(['20', 'SMA'])[MA]off=0", 'op': '>', 'const': 1000000.0, 'off': 0}
    CMP const: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'const': 20.0, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.045, 'after_close': True}, {'kind': 'trail', 'pct': 0.06, 'after_close': True}, {'kind': 'tp', 'pct': 0.25, 'after_close': True}]

==========================================================================================
SLUG 683757-any-bullish-ma-cross-long-1-hour  symbol=SPY tf=60m side=long special=None
RAW ENTRY:
Any of the following: # Sierra
  60min Exponential Moving Average (8, 0, close) Crosses ↗ 60min Exponential Moving Average (21, 0, close)
  60min Simple Moving Average (5, 0, close) Crosses ↗ 60min Simple Moving Average (20, 0, close)
  60min Simple Moving Average (20, 0, close) Crosses ↗ 60min Simple Moving Average (50, 0, close)
PARSED ENTRY:
ALL of the following
  ANY of the following
    CROSS: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
    CROSS: {'a': "Simple Moving Average(['5', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
    CROSS: {'a': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # Echo
  60min Chart(close) < 60min Simple Moving Average (100, 0, close)
  60min Simple Moving Average (5, 0, close) Crosses ↘ 60min Simple Moving Average (20, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Simple Moving Average(['100', '0', 'close'])[None]off=0", 'off': 0}
    CROSS: {'a': "Simple Moving Average(['5', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Simple Moving Average(['20', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'timeout', 'n': 155, 'pnl_cond': None}]

==========================================================================================
SLUG squeeze-entry-long-1-hour-strategy  symbol=QQQ tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Whiskey"
  60min Chart(close) > 60min Chart(open)
  60min Bollinger Bands ® (20, 2, 2, 0, close), Up (1 candles ago) < 60min Keltner Channel (20, SMA, 10, 2, 0, close), Up (1 candles ago)
  60min Bollinger Bands ® (20, 2, 2, 0, close), Up < 60min Keltner Channel (20, SMA, 10, 2, 0, close), Up
  60min Bollinger Bands ® (20, 2, 2, 0, close), Low (1 candles ago) > 60min Keltner Channel (20, SMA, 10, 2, 0, close), Low (1 candles ago)
  60min Bollinger Bands ® (20, 2, 2, 0, close), Low > 60min Keltner Channel (20, SMA, 10, 2, 0, close), Low
  60min Bollinger Bands ® (20, 2, 2, 0, close), Up (2 candles ago) < 60min Keltner Channel (20, SMA, 10, 2, 0, close), Up (2 candles ago)
  60min Bollinger Bands ® (20, 2, 2, 0, close), Low (2 candles ago) > 60min Keltner Channel (20, SMA, 10, 2, 0, close), Low (2 candles ago)
  60min Relative Volume (10, SMA, 1) ≥ 1
  60min Average True Range (20) < 5
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Chart(['open'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Up]off=1", 'op': '<', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Up]off=1", 'off': 0}
    CMP ent: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Up]off=0", 'op': '<', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Up]off=0", 'off': 0}
    CMP ent: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Low]off=1", 'op': '>', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Low]off=1", 'off': 0}
    CMP ent: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Low]off=0", 'op': '>', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Low]off=0", 'off': 0}
    CMP ent: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Up]off=2", 'op': '<', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Up]off=2", 'off': 0}
    CMP ent: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Low]off=2", 'op': '>', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Low]off=2", 'off': 0}
    CMP const: {'a': "Relative Volume(['10', 'SMA', '1'])[None]off=0", 'op': '≥', 'const': 1.0, 'off': 0}
    CMP const: {'a': "Average True Range(['20'])[None]off=0", 'op': '<', 'const': 5.0, 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.14, 'after_close': True}, {'kind': 'sl', 'pct': 0.01, 'after_close': True}]

==========================================================================================
SLUG rsi-and-bollinger-bands-long-daily-strategy  symbol=CAT tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Golf"
  D RSI with Bollinger Bands® (14, 20, 2, 2, close), RSI Crosses ↗ D RSI with Bollinger Bands® (14, 20, 2, 2, close), BB/Low
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "RSI with Bollinger Bands®(['14', '20', '2', '2', 'close'])[RSI]off=0", 'op': 'Crosses ↗', 'b': "RSI with Bollinger Bands®(['14', '20', '2', '2', 'close'])[BB/Low]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Zulu"
  D RSI with Bollinger Bands® (14, 20, 2, 2, close), RSI Crosses ↘ D RSI with Bollinger Bands® (10, 20, 2, 2, hl2), BB/Up
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "RSI with Bollinger Bands®(['14', '20', '2', '2', 'close'])[RSI]off=0", 'op': 'Crosses ↘', 'b': "RSI with Bollinger Bands®(['10', '20', '2', '2', 'hl2'])[BB/Up]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.05, 'after_close': False}, {'kind': 'trail', 'pct': 0.05, 'after_close': False}]

==========================================================================================
SLUG 68375a-sell-in-may-and-go-away-long-monthly  symbol=SPY tf=1M side=long special=None
RAW ENTRY:
Any of the following: # Hotel
  M Date&time, Month of year = 9
PARSED ENTRY:
ALL of the following
  ANY of the following
    MONTH: {'month': 9, 'off': 0}
RAW EXIT:
All of the following: # Kilo
  M Date&time, Month of year = 6
PARSED EXIT:
ALL of the following
  ALL of the following
    MONTH: {'month': 6, 'off': 0}

==========================================================================================
SLUG hma-sma-crossover-long-30-min-strategy  symbol=CMG tf=30m side=long special=None
RAW ENTRY:
All of the following: # "India"
  30min Hull Moving Average (9, 0, close) Crosses ↗ 30min Simple Moving Average (21, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Hull Moving Average(['9', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Simple Moving Average(['21', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Sierra"
  30min Hull Moving Average (9, 0, close) Crosses ↘ 30min Simple Moving Average (21, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Hull Moving Average(['9', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Simple Moving Average(['21', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.01, 'after_close': False}, {'kind': 'trail', 'pct': 0.03, 'after_close': False}]

==========================================================================================
SLUG 68375b-ichimoku-oversold-long-30-min  symbol=QQQ tf=30m side=long special=None
RAW ENTRY:
All of the following: # "November"
  30min Chart(close) < 30min Ichimoku Cloud (9, 26, 26, 52), Senkou A
  30min Chart(close) < 30min Ichimoku Cloud (9, 26, 26, 52), Senkou B
  30min Chart(close) < 30min Ichimoku Cloud (9, 26, 26, 52), Kijun-Sen
  30min Chart(close) < 30min Ichimoku Cloud (9, 26, 26, 52), Tenkan-Sen
  30min Ichimoku Cloud (9, 26, 26, 52), Senkou B > 30min Ichimoku Cloud (9, 26, 26, 52), Kijun-Sen
  30min Relative Strength Index (14, 70, 30, close) < 60
  30min Chart(close) > 30min Range (250, 0), Low (1 candles ago)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Senkou A]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Senkou B]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Kijun-Sen]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Tenkan-Sen]off=0", 'off': 0}
    CMP ent: {'a': "Ichimoku Cloud(['9', '26', '26', '52'])[Senkou B]off=0", 'op': '>', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Kijun-Sen]off=0", 'off': 0}
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '<', 'const': 60.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Range(['250', '0'])[Low]off=1", 'off': 0}
RAW EXIT:
All of the following: # "Yankee"
  30min Ichimoku Cloud (9, 26, 26, 52), Senkou A > 30min Ichimoku Cloud (9, 26, 26, 52), Senkou B
  30min Ichimoku Cloud (9, 26, 26, 52), Senkou A > 30min Ichimoku Cloud (9, 26, 26, 52), Tenkan-Sen
  30min Ichimoku Cloud (9, 26, 26, 52), Tenkan-Sen > 30min Ichimoku Cloud (9, 26, 26, 52), Kijun-Sen
  30min Chart(close) > 30min Ichimoku Cloud (9, 26, 26, 52), Senkou A
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Ichimoku Cloud(['9', '26', '26', '52'])[Senkou A]off=0", 'op': '>', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Senkou B]off=0", 'off': 0}
    CMP ent: {'a': "Ichimoku Cloud(['9', '26', '26', '52'])[Senkou A]off=0", 'op': '>', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Tenkan-Sen]off=0", 'off': 0}
    CMP ent: {'a': "Ichimoku Cloud(['9', '26', '26', '52'])[Tenkan-Sen]off=0", 'op': '>', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Kijun-Sen]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Ichimoku Cloud(['9', '26', '26', '52'])[Senkou A]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.005, 'after_close': True}, {'kind': 'tp', 'pct': 0.04, 'after_close': True}]

==========================================================================================
SLUG inside-bar-breakout-long-1-hour-strategy  symbol=AMZN tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Delta"
  60min Inside Bar (1) (thestrat) Evolves (1 candles ago)
  60min Chart(close) > 60min Chart(high) (1 candles ago)
PARSED ENTRY:
ALL of the following
  ALL of the following
    PATTERN: {'pat': 'Inside Bar (1) (thestrat)', 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Chart(['high'])[None]off=1", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.12, 'after_close': True}, {'kind': 'trail', 'pct': 0.03, 'after_close': True}]

==========================================================================================
SLUG slow-ma-bollinger-band-long-1-hour-strategy  symbol=AMZN tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Tango"
  60min TDI (21, 34, 1.618, 1.618, 2, 7, 30, 50, 70, close), Slow MA Crosses ↗ 60min TDI (21, 34, 1.618, 1.618, 2, 7, 30, 50, 70, close), BB/Mid
  60min TDI (21, 34, 1.618, 1.618, 2, 7, 30, 50, 70, close), BB/Up > 50
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "TDI(['21', '34', '1.618', '1.618', '2', '7', '30', '50', '70', 'close'])[Slow MA]off=0", 'op': 'Crosses ↗', 'b': "TDI(['21', '34', '1.618', '1.618', '2', '7', '30', '50', '70', 'close'])[BB/Mid]off=0", 'const': None, 'off': 0}
    CMP const: {'a': "TDI(['21', '34', '1.618', '1.618', '2', '7', '30', '50', '70', 'close'])[BB/Up]off=0", 'op': '>', 'const': 50.0, 'off': 0}
RAW EXIT:
Any of the following: # "X-ray"
  60min TDI (21, 34, 1.618, 1.618, 2, 7, 30, 50, 70, close), Slow MA Crosses ↘ 60min TDI (21, 34, 1.618, 1.618, 2, 7, 30, 50, 70, close), BB/Mid
PARSED EXIT:
ALL of the following
  ANY of the following
    CROSS: {'a': "TDI(['21', '34', '1.618', '1.618', '2', '7', '30', '50', '70', 'close'])[Slow MA]off=0", 'op': 'Crosses ↘', 'b': "TDI(['21', '34', '1.618', '1.618', '2', '7', '30', '50', '70', 'close'])[BB/Mid]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG bollinger-keltner-squeeze-ttm-long-daily-strategy  symbol=GOOG tf=120m side=long special=None
RAW ENTRY:
All of the following: # "Yankee"
  120min Bollinger Bands ® (20, 2, 2, 0, close), Up Crosses ↗ 120min Keltner Channel (20, SMA, 10, 2, 0, close), Up
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Up]off=0", 'op': 'Crosses ↗', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Up]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Papa"
  120min Bollinger Bands ® (20, 2, 2, 0, close), Up Crosses ↘ 120min Keltner Channel (20, SMA, 10, 2, 0, close), Up
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Up]off=0", 'op': 'Crosses ↘', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Up]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG sma-pullback-bullish-long-30-min-strategy  symbol=TSLA tf=30m side=long special=None
RAW ENTRY:
All of the following: # "Lima"
  30min Chart(close) > 30min Exponential Moving Average (21, 0, close) (1 candles ago)
  30min Chart(close) is within range of ± 0.2 % from 30min Exponential Moving Average (21, 0, close)
  30min Chart(close) > 30min Exponential Moving Average (40, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=1", 'off': 0}
    WITHIN-RANGE: {'col': 'close', 'pct': 0.2, 'ent': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['40', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.1, 'after_close': True}, {'kind': 'trail', 'pct': 0.025, 'after_close': True}]

==========================================================================================
SLUG lower-bollinger-breakthrough-short-1-hour-strategy  symbol=TSLA tf=60m side=SHORT special=None
RAW ENTRY:
All of the following: # "Echo"
  60min Exponential Moving Average (20, 0, close) < 60min Exponential Moving Average (50, 0, close)
  60min Chart Break Through 60min Bollinger Bands ® (20, 2, 2, 0, close), Low
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Exponential Moving Average(['20', '0', 'close'])[None]off=0", 'op': '<', 'b': "Exponential Moving Average(['50', '0', 'close'])[None]off=0", 'off': 0}
    PRICE-VERB: {'verb': 'Break Through', 'ent': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Low]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.12, 'after_close': False}, {'kind': 'sl', 'pct': 0.04, 'after_close': False}]

==========================================================================================
SLUG 683721-blood-in-the-streets-long-weekly  symbol=QQQ tf=1w side=long special=None
RAW ENTRY:
All of the following: # Hotel
  W Range (20, 0), High > W Chart(close) by at least 10 %
PARSED ENTRY:
ALL of the following
  ALL of the following
    BY-AT-LEAST: {'a': "Range(['20', '0'])[High]off=0", 'op': '>', 'b': "Chart(['close'])[None]off=0", 'pct': 10.0, 'off': 0}
EXIT TABLE -> [{'kind': 'timeout', 'n': 24, 'pnl_cond': None}]

==========================================================================================
SLUG bollinger-rsi-reversal-short-30-min-strategy  symbol=SQ tf=30m side=SHORT special=None
RAW ENTRY:
All of the following: # "Charlie"
  30min Chart(close) < 30min Bollinger Bands ® (20, 2, 2, 0, close), Low
  30min Relative Strength Index (14, 70, 30, close) < 50
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Low]off=0", 'off': 0}
    CMP const: {'a': "Relative Strength Index(['14', '70', '30', 'close'])[None]off=0", 'op': '<', 'const': 50.0, 'off': 0}
RAW EXIT:
All of the following: # "Lima"
  30min Chart(close) > 30min Bollinger Bands ® (20, 2, 2, 0, close), Mid
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Bollinger Bands ®(['20', '2', '2', '0', 'close'])[Mid]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.05, 'after_close': True}, {'kind': 'tp', 'pct': 0.15, 'after_close': True}]

==========================================================================================
SLUG mid-donchian-buy-long-30-min-strategy  symbol=NVDA tf=30m side=long special=None
RAW ENTRY:
All of the following: # PA Entry
  30min Donchian Channels (3, 0), Low > 30min Donchian Channels (13, 0), Low
  30min Donchian Channels (3, 0), Up ≥ 30min Donchian Channels (13, 0), Up (1 candles ago)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Donchian Channels(['3', '0'])[Low]off=0", 'op': '>', 'b': "Donchian Channels(['13', '0'])[Low]off=0", 'off': 0}
    CMP ent: {'a': "Donchian Channels(['3', '0'])[Up]off=0", 'op': '≥', 'b': "Donchian Channels(['13', '0'])[Up]off=1", 'off': 0}
RAW EXIT:
All of the following: # Example
  30min Donchian Channels (3, 0), Up < 30min Donchian Channels (13, 0), Up
  30min Donchian Channels (3, 0), Low ≤ 30min Donchian Channels (13, 0), Low (1 candles ago)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Donchian Channels(['3', '0'])[Up]off=0", 'op': '<', 'b': "Donchian Channels(['13', '0'])[Up]off=0", 'off': 0}
    CMP ent: {'a': "Donchian Channels(['3', '0'])[Low]off=0", 'op': '≤', 'b': "Donchian Channels(['13', '0'])[Low]off=1", 'off': 0}

==========================================================================================
SLUG donchian-channel-bounce-long-short-various-strategy  symbol=QQQ tf=15m side=long special=None
RAW ENTRY:
All of the following: # PA Entry
  15min Chart Bounce Off 15min Donchian Channels (20, 0), Low
PARSED ENTRY:
ALL of the following
  ALL of the following
    PRICE-VERB: {'verb': 'Bounce Off', 'ent': "Donchian Channels(['20', '0'])[Low]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.01, 'after_close': False}, {'kind': 'sl', 'pct': 0.01, 'after_close': False}]

==========================================================================================
SLUG lsma-vwap-crossover-long-5-min-strategy  symbol=CRM tf=5m side=long special=None
RAW ENTRY:
All of the following: # "Zulu"
  5min Least Squares Moving Average (25, 0, close) Crosses ↗ 5min Volume Weighted Average Price (14, 0, hlc3)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Least Squares Moving Average(['25', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Volume Weighted Average Price(['14', '0', 'hlc3'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "X-ray"
  5min Least Squares Moving Average (25, 0, close) Crosses ↘ 5min Volume Weighted Average Price (14, 0, hlc3)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Least Squares Moving Average(['25', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Volume Weighted Average Price(['14', '0', 'hlc3'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG 68375e-donchian-channel-long-30-min  symbol=GOOG tf=30m side=long special=None
RAW ENTRY:
All of the following: # PA Entry
  30min Chart Bounce Off 30min Donchian Channels (20, 0), Low
PARSED ENTRY:
ALL of the following
  ALL of the following
    PRICE-VERB: {'verb': 'Bounce Off', 'ent': "Donchian Channels(['20', '0'])[Low]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.04, 'after_close': False}, {'kind': 'sl', 'pct': 0.01, 'after_close': False}]

==========================================================================================
SLUG sma-crossover-short-daily-strategy  symbol=SPY tf=1d side=SHORT special=None
RAW ENTRY:
All of the following: # "Mike"
  D Simple Moving Average (50, 0, close) Crosses ↘ D Simple Moving Average (200, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Simple Moving Average(['200', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Charlie"
  D Simple Moving Average (50, 0, close) Crosses ↗ D Simple Moving Average (200, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Simple Moving Average(['200', '0', 'close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG 6aa1ca-daily-stock-pick-vwap-ema-momentum  symbol=AAPL tf=240m side=long special=None
RAW ENTRY:
All of the following: # Price above VWAP and 9 EMA
  240min Chart(close) > 240min VWAP(14,bars)
  240min Chart(close) > 240min EMA(9,bars)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "VWAP(['14', 'bars'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "EMA(['9', 'bars'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # Close below VWAP and 9 EMA
  240min Chart(close) < 240min VWAP(14,bars)
  240min Chart(close) < 240min EMA(9,bars)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "VWAP(['14', 'bars'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "EMA(['9', 'bars'])[None]off=0", 'off': 0}

==========================================================================================
SLUG twap-crossover-long-5-min-strategy  symbol=XLE tf=5m side=long special=None
RAW ENTRY:
All of the following: # "Hotel"
  5min Chart(close) > 5min Time Weighted Average Price (ohlc4, 0), Previous day
  5min Chart(close) > 5min Time Weighted Average Price (ohlc4, 0), Current
  5min Time Weighted Average Price (ohlc4, 0), Current > 5min Time Weighted Average Price (ohlc4, 0), Previous day
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Time Weighted Average Price(['ohlc4', '0'])[Previous day]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Time Weighted Average Price(['ohlc4', '0'])[Current]off=0", 'off': 0}
    CMP ent: {'a': "Time Weighted Average Price(['ohlc4', '0'])[Current]off=0", 'op': '>', 'b': "Time Weighted Average Price(['ohlc4', '0'])[Previous day]off=0", 'off': 0}
RAW EXIT:
All of the following: # "Yankee"
  5min Chart(close) < 5min Time Weighted Average Price (ohlc4, 0), Current
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Time Weighted Average Price(['ohlc4', '0'])[Current]off=0", 'off': 0}

==========================================================================================
SLUG hammer-volume-and-ema-long-1-hour-strategy  symbol=BABA tf=60m side=long special=None
RAW ENTRY:
All of the following: # "November"
  60min Hammer Evolves (1 candles ago)
  60min Relative Volume (20, SMA, 1) > 2
  60min Chart(close) > 60min Exponential Moving Average (8, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    PATTERN: {'pat': 'Hammer', 'off': 0}
    CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '>', 'const': 2.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "Golf"
  60min Chart(close) < 60min Exponential Moving Average (8, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'trail', 'pct': 0.03, 'after_close': False}]

==========================================================================================
SLUG tema-crossover-long-30-min-strategy  symbol=QQQ tf=30m side=long special=None
RAW ENTRY:
All of the following: # "Lima"
  30min Exponential Moving Average, Triple (25, 0, close) Crosses ↗ 30min Exponential Moving Average, Triple (50, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average, Triple(['25', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average, Triple(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Delta"
  30min Exponential Moving Average, Triple (25, 0, close) Crosses ↘ 30min Exponential Moving Average, Triple (50, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average, Triple(['25', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Exponential Moving Average, Triple(['50', '0', 'close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG mesa-adaptive-long-1-hour-strategy  symbol=DIA tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Juliett"
  60min MESA Adaptive Moving Average (0.5, 0.05, 0, close), MAMA Crosses ↗ 60min MESA Adaptive Moving Average (0.5, 0.05, 0, close), FAMA
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "MESA Adaptive Moving Average(['0.5', '0.05', '0', 'close'])[MAMA]off=0", 'op': 'Crosses ↗', 'b': "MESA Adaptive Moving Average(['0.5', '0.05', '0', 'close'])[FAMA]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Victor"
  60min MESA Adaptive Moving Average (0.5, 0.05, 0, close), MAMA Crosses ↘ 60min MESA Adaptive Moving Average (0.5, 0.05, 0, close), FAMA
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "MESA Adaptive Moving Average(['0.5', '0.05', '0', 'close'])[MAMA]off=0", 'op': 'Crosses ↘', 'b': "MESA Adaptive Moving Average(['0.5', '0.05', '0', 'close'])[FAMA]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG relative-volume-spike-below-ema-long-15-min-strategy  symbol=AAPL tf=15m side=long special=None
RAW ENTRY:
All of the following: # RVOL Entry
  15min Relative Volume (20, SMA, 1) > 3
  15min Chart(close) < 15min Exponential Moving Average (8, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '>', 'const': 3.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.015, 'after_close': True}, {'kind': 'tp', 'pct': 0.05, 'after_close': True}, {'kind': 'trail', 'pct': 0.02, 'after_close': True}]

==========================================================================================
SLUG ema-crossover-and-sar-long-65-min-strategy  symbol=MSFT tf=65m side=long special=None
RAW ENTRY:
All of the following: # "Mike"
  65min Exponential Moving Average (8, 0, close) Crosses ↗ 65min Exponential Moving Average (15, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average(['15', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Quebec"
  65min Parabolic SAR (0.02, 0.02, 0.2, 0) > 65min Chart(close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Parabolic SAR(['0.02', '0.02', '0.2', '0'])[None]off=0", 'op': '>', 'b': "Chart(['close'])[None]off=0", 'off': 0}

==========================================================================================
SLUG sma-crossover-long-daily-strategy  symbol=SPY tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Mike"
  D Simple Moving Average (50, 0, close) Crosses ↗ D Simple Moving Average (200, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Simple Moving Average(['200', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Charlie"
  D Simple Moving Average (50, 0, close) Crosses ↘ D Simple Moving Average (200, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Simple Moving Average(['200', '0', 'close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG obv-positive-trend-long-65-min-strategy  symbol=JPM tf=65m side=long special=None
RAW ENTRY:
All of the following: # "Charlie"
  65min Anchored OBV (week to date, yes), Line Crosses ↗ 0
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Anchored OBV(['week to date', 'yes'])[Line]off=0", 'op': 'Crosses ↗', 'b': '0([])[None]off=0', 'const': 0.0, 'off': 0}
RAW EXIT:
All of the following: # "Oscar"
  65min Anchored OBV (week to date, yes), Line Crosses ↘ 0
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Anchored OBV(['week to date', 'yes'])[Line]off=0", 'op': 'Crosses ↘', 'b': '0([])[None]off=0', 'const': 0.0, 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.05, 'after_close': False}, {'kind': 'timeout', 'n': 200, 'pnl_cond': None}]

==========================================================================================
SLUG hilbert-transform-reversal-long-65-min-strategy  symbol=TSLA tf=65m side=long special=None
RAW ENTRY:
All of the following: # "Alpha"
  65min Chart(close) > 65min Hilbert Transform (0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Hilbert Transform(['0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "Oscar"
  65min Chart(close) < 65min Hilbert Transform (0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Hilbert Transform(['0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.03, 'after_close': False}]

==========================================================================================
SLUG keltner-bounce-long-daily-strategy  symbol=FANG tf=1d side=long special=None
RAW ENTRY:
All of the following: # "November"
  D Chart(close) > D Keltner Channel (20, SMA, 10, 2, 0, close), Low
  Any of the following:
      D Chart Touch D Keltner Channel (20, SMA, 10, 2, 0, close), Low
      D Chart Bounce Off D Keltner Channel (20, SMA, 10, 2, 0, close), Low
      D Chart Break Through D Keltner Channel (20, SMA, 10, 2, 0, close), Low
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Low]off=0", 'off': 0}
    ANY of the following
      PRICE-VERB: {'verb': 'Touch', 'ent': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Low]off=0", 'off': 0}
      PRICE-VERB: {'verb': 'Bounce Off', 'ent': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Low]off=0", 'off': 0}
      PRICE-VERB: {'verb': 'Break Through', 'ent': "Keltner Channel(['20', 'SMA', '10', '2', '0', 'close'])[Low]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.1, 'after_close': False}, {'kind': 'sl', 'pct': 0.04, 'after_close': False}]

==========================================================================================
SLUG ema-crossover-long-daily-strategy  symbol=AAPL tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Delta"
  D Exponential Moving Average (8, 0, close) Crosses ↗ D Exponential Moving Average (21, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Oscar"
  D Exponential Moving Average (8, 0, close) Crosses ↘ D Exponential Moving Average (21, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Exponential Moving Average(['21', '0', 'close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG sma-and-stochastic-long-daily-strategy  symbol=SBUX tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Quebec"
  D Stochastic (14, 3, 14, 3, 80, 20), K Crosses ↗ D Stochastic (14, 3, 14, 3, 80, 20), D
  D Chart(low) > D Simple Moving Average (100, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Stochastic(['14', '3', '14', '3', '80', '20'])[K]off=0", 'op': 'Crosses ↗', 'b': "Stochastic(['14', '3', '14', '3', '80', '20'])[D]off=0", 'const': None, 'off': 0}
    CMP ent: {'a': "Chart(['low'])[None]off=0", 'op': '>', 'b': "Simple Moving Average(['100', '0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "November"
  D Chart(close) < D Simple Moving Average (100, 0, close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Simple Moving Average(['100', '0', 'close'])[None]off=0", 'off': 0}

==========================================================================================
SLUG rvol-and-ema-long-65-min-strategy  symbol=SPY tf=65m side=long special=None
RAW ENTRY:
All of the following: # "Hotel"
  65min Relative Volume (20, SMA, 1) (1 candles ago) Increased
  65min Relative Volume (20, SMA, 1) Increased
  65min Relative Volume (20, SMA, 1) > 0
  65min Chart(close) > 65min Exponential Moving Average (8, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    INCR: {'ent': "Relative Volume(['20', 'SMA', '1'])[None]off=1", 'up': True, 'off': 0}
    INCR: {'ent': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'up': True, 'off': 0}
    CMP const: {'a': "Relative Volume(['20', 'SMA', '1'])[None]off=0", 'op': '>', 'const': 0.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Exponential Moving Average(['8', '0', 'close'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.08, 'after_close': False}, {'kind': 'trail', 'pct': 0.02, 'after_close': False}]

==========================================================================================
SLUG vortex-indicator-long-daily-strategy  symbol=COST tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Entry"
  D Vortex (20), Pos. Crosses ↗ D Vortex (20), Neg
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "Vortex(['20'])[Pos.]off=0", 'op': 'Crosses ↗', 'b': "Vortex(['20'])[Neg]off=0", 'const': None, 'off': 0}
RAW EXIT:
All of the following: # "Exit"
  D Vortex (20), Pos. Crosses ↘ D Vortex (20), Neg
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "Vortex(['20'])[Pos.]off=0", 'op': 'Crosses ↘', 'b': "Vortex(['20'])[Neg]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG parabolic-sar-long-daily-strategy  symbol=CVX tf=1d side=long special=None
RAW ENTRY:
All of the following: # "Mike"
  D Chart(close) > D Parabolic SAR (0.02, 0.02, 0.2, 0)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "Parabolic SAR(['0.02', '0.02', '0.2', '0'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "Kilo"
  D Chart(close) < D Parabolic SAR (0.02, 0.02, 0.2, 0)
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '<', 'b': "Parabolic SAR(['0.02', '0.02', '0.2', '0'])[None]off=0", 'off': 0}

==========================================================================================
SLUG alma-price-above-long-1-hour-strategy  symbol=NVDA tf=60m side=long special=None
RAW ENTRY:
All of the following: # "Bravo"
  60min Chart(low) > 60min ALMA (12, 6, 0.85, 0, close)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['low'])[None]off=0", 'op': '>', 'b': "ALMA(['12', '6', '0.85', '0', 'close'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # "November"
  60min ALMA (12, 6, 0.85, 0, close) Decreased
  60min ALMA (12, 6, 0.85, 0, close) (1 candles ago) Decreased
PARSED EXIT:
ALL of the following
  ALL of the following
    INCR: {'ent': "ALMA(['12', '6', '0.85', '0', 'close'])[None]off=0", 'up': False, 'off': 0}
    INCR: {'ent': "ALMA(['12', '6', '0.85', '0', 'close'])[None]off=1", 'up': False, 'off': 0}

==========================================================================================
SLUG 6ac52b-daily-stock-pick-tqqq-baseline-7-time-cut  symbol=TQQQ tf=240m side=long special=None
RAW ENTRY:
All of the following: # SMA filter + RSI cross
  240min Chart(close) > 240min SMA(100,bars)
  240min RSI(5,bars) Crosses ↗ 30
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "SMA(['100', 'bars'])[None]off=0", 'off': 0}
    CROSS: {'a': "RSI(['5', 'bars'])[None]off=0", 'op': 'Crosses ↗', 'b': '30([])[None]off=0', 'const': 30.0, 'off': 0}
EXIT TABLE -> [{'kind': 'sl', 'pct': 0.07, 'after_close': True}, {'kind': 'timeout', 'n': 10, 'pnl_cond': None}, {'kind': 'timeout', 'n': 5, 'pnl_cond': -0.03}]

==========================================================================================
SLUG 6ad60a-daily-stock-pick-crwv-macd-cross-vol-any-zone  symbol=CRWV tf=65m side=long special=None
RAW ENTRY:
All of the following: # MACD cross + volume + EMA
  65min MACD(12,26,9,bars),outMACD Crosses ↗ 65min MACD(12,26,9,bars),outMACDSignal
  65min VOLUME(20,SMA,bars),volume ≥ 65min VOLUME(20,SMA,bars),sma by at least 30 %
  65min Chart(close) > 65min EMA(50,bars)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'bars'])[outMACD]off=0", 'op': 'Crosses ↗', 'b': "MACD(['12', '26', '9', 'bars'])[outMACDSignal]off=0", 'const': None, 'off': 0}
    BY-AT-LEAST: {'a': "VOLUME(['20', 'SMA', 'bars'])[volume]off=0", 'op': '≥', 'b': "VOLUME(['20', 'SMA', 'bars'])[sma]off=0", 'pct': 30.0, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "EMA(['50', 'bars'])[None]off=0", 'off': 0}
EXIT TABLE -> [{'kind': 'timeout', 'n': 12, 'pnl_cond': None}]

==========================================================================================
SLUG 683753-macd-bull-cross-below-0-long-1-hour  symbol=PLTR tf=60m side=long special=None
RAW ENTRY:
All of the following: # Mike
  60min MACD (12, 26, 9, close) Crosses ↗ 60min MACD (12, 26, 9, close)
  60min MACD (12, 26, 9, close), MACD < 0
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[None]off=0", 'op': 'Crosses ↗', 'b': "MACD(['12', '26', '9', 'close'])[None]off=0", 'const': None, 'off': 0}
    CMP const: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': '<', 'const': 0.0, 'off': 0}
RAW EXIT:
Any of the following: # X-ray
  60min MACD (12, 26, 9, close), MACD Crosses ↘ 60min MACD (12, 26, 9, close), Signal
  60min Simple Moving Average (50, 0, close) Crosses ↘ 60min Simple Moving Average (200, 0, close)
PARSED EXIT:
ALL of the following
  ANY of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'close'])[MACD]off=0", 'op': 'Crosses ↘', 'b': "MACD(['12', '26', '9', 'close'])[Signal]off=0", 'const': None, 'off': 0}
    CROSS: {'a': "Simple Moving Average(['50', '0', 'close'])[None]off=0", 'op': 'Crosses ↘', 'b': "Simple Moving Average(['200', '0', 'close'])[None]off=0", 'const': None, 'off': 0}
EXIT TABLE -> [{'kind': 'timeout', 'n': 35, 'pnl_cond': None}]

==========================================================================================
SLUG 5ecff8-daily-stock-pick-fix-st-7x3-sma150  symbol=FIX tf=1d side=long special=None
RAW ENTRY:
All of the following: # Supertrend and SMA trend
  D Chart(close) > D SUPERTREND(7,3,false,bars)
  D Chart(close) > D SMA(150,bars)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "SUPERTREND(['7', '3', 'false', 'bars'])[None]off=0", 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "SMA(['150', 'bars'])[None]off=0", 'off': 0}
RAW EXIT:
All of the following: # Close crosses below Supertrend
  D SUPERTREND(7,3,true,bars) Crosses ↗ D Chart(close)
PARSED EXIT:
ALL of the following
  ALL of the following
    CROSS: {'a': "SUPERTREND(['7', '3', 'true', 'bars'])[None]off=0", 'op': 'Crosses ↗', 'b': "Chart(['close'])[None]off=0", 'const': None, 'off': 0}

==========================================================================================
SLUG 6ac176-crash-guard-trend-final  symbol=AAPL tf=120m side=long special=None
RAW ENTRY:
All of the following: # EMA60 + low HVR
  120min Chart(close) (1 candles ago) > 120min EMA(60,candles) (1 candles ago)
  120min HISTORICAL_VOLTILITY_RATIO(5,20,1,candles) (1 candles ago) < 1.5
PARSED ENTRY:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=1", 'op': '>', 'b': "EMA(['60', 'candles'])[None]off=1", 'off': 0}
    CMP const: {'a': "HISTORICAL_VOLTILITY_RATIO(['5', '20', '1', 'candles'])[None]off=1", 'op': '<', 'const': 1.5, 'off': 0}
RAW EXIT:
All of the following: # Price < EMA60 & HVR > 1.5
  120min Chart(close) (1 candles ago) < 120min EMA(60,candles) (1 candles ago)
  120min HISTORICAL_VOLTILITY_RATIO(10,30,1,candles) (1 candles ago) > 1.5
PARSED EXIT:
ALL of the following
  ALL of the following
    CMP ent: {'a': "Chart(['close'])[None]off=1", 'op': '<', 'b': "EMA(['60', 'candles'])[None]off=1", 'off': 0}
    CMP const: {'a': "HISTORICAL_VOLTILITY_RATIO(['10', '30', '1', 'candles'])[None]off=1", 'op': '>', 'const': 1.5, 'off': 0}

==========================================================================================
SLUG 6adaad-daily-stock-pick-bwet-1h-macd-tight-tp  symbol=BWET tf=60m side=long special=None
RAW ENTRY:
All of the following: # MACD cross up, below zero
  60min MACD(12,26,9,bars),outMACD Crosses ↗ 60min MACD(12,26,9,bars),outMACDSignal
  60min MACD(12,26,9,bars),outMACD < 0
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "MACD(['12', '26', '9', 'bars'])[outMACD]off=0", 'op': 'Crosses ↗', 'b': "MACD(['12', '26', '9', 'bars'])[outMACDSignal]off=0", 'const': None, 'off': 0}
    CMP const: {'a': "MACD(['12', '26', '9', 'bars'])[outMACD]off=0", 'op': '<', 'const': 0.0, 'off': 0}
EXIT TABLE -> [{'kind': 'tp', 'pct': 0.015, 'after_close': True}, {'kind': 'sl', 'pct': 0.03, 'after_close': True}]

==========================================================================================
SLUG 2ef482-daily-stock-pick-tecl-rising-sma100-20-bar-cut  symbol=TECL tf=65m side=long special=None
RAW ENTRY:
All of the following: # EMA cross + trend filter
  65min EMA(9,bars) Crosses ↗ 65min EMA(21,bars)
  65min Chart(close) > 65min SMA(100,bars)
  65min SMA(100,bars) > 65min SMA(100,bars) (10 candles ago)
PARSED ENTRY:
ALL of the following
  ALL of the following
    CROSS: {'a': "EMA(['9', 'bars'])[None]off=0", 'op': 'Crosses ↗', 'b': "EMA(['21', 'bars'])[None]off=0", 'const': None, 'off': 0}
    CMP ent: {'a': "Chart(['close'])[None]off=0", 'op': '>', 'b': "SMA(['100', 'bars'])[None]off=0", 'off': 0}
    CMP ent: {'a': "SMA(['100', 'bars'])[None]off=0", 'op': '>', 'b': "SMA(['100', 'bars'])[None]off=10", 'off': 0}
EXIT TABLE -> [{'kind': 'timeout', 'n': 20, 'pnl_cond': None}, {'kind': 'timeout', 'n': 8, 'pnl_cond': -0.03}]
