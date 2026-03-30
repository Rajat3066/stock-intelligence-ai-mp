import streamlit as st
import json
import os
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Stock Market Portfolio",
    page_icon="📈",
    layout="wide",
)

# ── Global CSS (exact replica of the HTML styles) ────────────────────────────
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;600&family=DM+Mono:wght@300;400;500&display=swap" rel="stylesheet"/>
<style>
/* ── CSS Variables ── */
:root {
  --navy:  #080f1f;
  --navy2: #0d1a30;
  --navy3: #112040;
  --gold:  #c9a84c;
  --gold2: #e8cd85;
  --gold3: #f5e6b8;
  --text:  #d4c9a8;
  --dim:   #7a8fa6;
  --green: #4caf82;
  --red:   #e05c5c;
  --border: rgba(201,168,76,0.18);
}

/* ── Base Reset ── */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
  background: var(--navy) !important;
  color: var(--text) !important;
  font-family: 'DM Mono', monospace !important;
}

[data-testid="stAppViewContainer"]::before {
  content: '';
  position: fixed;
  inset: 0;
  z-index: 0;
  background-image:
    radial-gradient(1px 1px at 15% 20%, rgba(201,168,76,0.3) 0%, transparent 100%),
    radial-gradient(1px 1px at 72%  8%, rgba(201,168,76,0.2) 0%, transparent 100%),
    radial-gradient(1px 1px at 40% 55%, rgba(201,168,76,0.15) 0%, transparent 100%),
    radial-gradient(1px 1px at 85% 40%, rgba(201,168,76,0.25) 0%, transparent 100%),
    radial-gradient(1px 1px at  5% 80%, rgba(201,168,76,0.2)  0%, transparent 100%),
    radial-gradient(600px 400px at 50% 0%, rgba(12,30,60,0.8)  0%, transparent 70%);
  pointer-events: none;
}

[data-testid="stMainBlockContainer"] {
  max-width: 1100px !important;
  margin: 0 auto !important;
  padding: 0 28px 60px !important;
  position: relative;
  z-index: 1;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header, [data-testid="stHeader"],
[data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"] { display: none !important; }

/* ── Number input ── */
[data-testid="stNumberInput"] input {
  background: rgba(8,15,31,0.7) !important;
  border: 1px solid var(--border) !important;
  border-radius: 3px !important;
  color: var(--gold3) !important;
  font-family: 'DM Mono', monospace !important;
  font-size: 15px !important;
  padding: 13px 18px !important;
}
[data-testid="stNumberInput"] input:focus {
  border-color: var(--gold) !important;
  box-shadow: none !important;
}
[data-testid="stNumberInput"] label {
  font-size: 9px !important;
  letter-spacing: .3em !important;
  color: var(--gold) !important;
  text-transform: uppercase !important;
  font-family: 'DM Mono', monospace !important;
}
[data-testid="stNumberInput"] > div {
  background: transparent !important;
}
[data-testid="stNumberInputStepDown"],
[data-testid="stNumberInputStepUp"] {
  background: rgba(201,168,76,0.08) !important;
  border-color: var(--border) !important;
  color: var(--gold) !important;
}

/* ── Buttons (pills + submit) ── */
.stButton > button {
  background: rgba(8,15,31,0.6) !important;
  border: 1px solid var(--border) !important;
  border-radius: 3px !important;
  color: var(--dim) !important;
  font-family: 'DM Mono', monospace !important;
  font-size: 11px !important;
  letter-spacing: .15em !important;
  text-transform: uppercase !important;
  padding: 12px 0 !important;
  transition: all .2s !important;
  width: 100% !important;
}
.stButton > button:hover {
  border-color: var(--gold) !important;
  color: var(--gold2) !important;
}

/* Active pill override */
.pill-active > .stButton > button {
  background: linear-gradient(135deg, rgba(201,168,76,0.15), rgba(201,168,76,0.05)) !important;
  border-color: var(--gold) !important;
  color: var(--gold2) !important;
}

/* Submit button */
.submit-wrap .stButton > button {
  background: linear-gradient(135deg, rgba(201,168,76,0.15), rgba(201,168,76,0.08)) !important;
  border: 1px solid var(--gold) !important;
  color: var(--gold2) !important;
  font-size: 11px !important;
  letter-spacing: .3em !important;
  padding: 15px !important;
  margin-top: 8px !important;
}
.submit-wrap .stButton > button:hover {
  background: linear-gradient(135deg, rgba(201,168,76,0.25), rgba(201,168,76,0.12)) !important;
  box-shadow: 0 0 24px rgba(201,168,76,0.15) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Spinner ── */
[data-testid="stSpinner"] { color: var(--dim) !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "period" not in st.session_state:
    st.session_state.period = "3month"
if "dashboard_data" not in st.session_state:
    st.session_state.dashboard_data = None
if "dashboard_amount" not in st.session_state:
    st.session_state.dashboard_amount = None
if "error_msg" not in st.session_state:
    st.session_state.error_msg = ""

# ── Helper: fmt ───────────────────────────────────────────────────────────────
def fmt(n):
    n = float(n)
    if abs(n) >= 1000:
        return "₹{:,.0f}".format(n)
    return "₹{:.2f}".format(n)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<header style="text-align:center;padding:52px 0 40px;border-bottom:1px solid var(--border);margin-bottom:44px;">
  <div style="font-size:10px;letter-spacing:.35em;color:var(--gold);text-transform:uppercase;margin-bottom:14px;">
    AI-Powered Analysis
  </div>
  <h1 style="font-family:'Cormorant Garamond',serif;font-weight:300;font-size:clamp(2rem,5vw,3.4rem);
             color:var(--gold3);letter-spacing:.06em;line-height:1.1;">
    Stock Market<br/><span style="color:var(--gold);">Portfolio</span> Creation
  </h1>
  <div style="margin-top:12px;font-size:11px;color:var(--dim);letter-spacing:.12em;">
    BiLSTM · XGBoost · LightGBM · GRU · Transformer · CAGR
  </div>
</header>
""", unsafe_allow_html=True)

# ── Input Card ────────────────────────────────────────────────────────────────
st.markdown("""
<div style="background:linear-gradient(135deg,var(--navy2),var(--navy3));
            border:1px solid var(--border);border-radius:4px;padding:36px 40px;
            margin-bottom:8px;position:relative;overflow:hidden;">
  <div style="position:absolute;top:0;left:0;right:0;height:1px;
              background:linear-gradient(90deg,transparent,var(--gold),transparent);"></div>
""", unsafe_allow_html=True)

amount = st.number_input(
    "Investment Amount (₹ / $)",
    min_value=0.0,
    value=None,
    placeholder="e.g. 100000",
    format="%.2f",
    label_visibility="visible",
)

# Period pills
st.markdown('<div style="display:flex;gap:10px;margin-top:8px;">', unsafe_allow_html=True)
periods = [("3month", "3 Months"), ("1year", "1 Year"), ("5year", "5 Years")]
cols = st.columns(3)
for col, (key, label) in zip(cols, periods):
    css_class = "pill-active" if st.session_state.period == key else ""
    with col:
        st.markdown(f'<div class="{css_class}">', unsafe_allow_html=True)
        if st.button(label, key=f"pill_{key}"):
            st.session_state.period = key
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Submit
st.markdown('<div class="submit-wrap">', unsafe_allow_html=True)
generate_clicked = st.button("GENERATE PORTFOLIO", key="generate_btn")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)  # close input-card

# ── Generate logic ────────────────────────────────────────────────────────────
if generate_clicked:
    if not amount or amount <= 0:
        st.session_state.error_msg = "Please enter a valid investment amount."
        st.session_state.dashboard_data = None
    else:
        st.session_state.error_msg = ""
        cache_path = "predictions_cache.json"
        data = None
        with st.spinner("Loading predictions from cache…"):
            if os.path.exists(cache_path):
                try:
                    with open(cache_path, "r") as f:
                        data = json.load(f)
                except Exception:
                    data = None
        if data is None:
            st.session_state.error_msg = "Cache not found. Run scheduler.py first to train the models."
            st.session_state.dashboard_data = None
        else:
            st.session_state.dashboard_data = data
            st.session_state.dashboard_amount = amount

if st.session_state.error_msg:
    st.markdown(
        f'<div style="text-align:center;font-size:11px;letter-spacing:.15em;'
        f'color:var(--dim);padding:12px 0;">{st.session_state.error_msg}</div>',
        unsafe_allow_html=True,
    )

# ── Dashboard ─────────────────────────────────────────────────────────────────
if st.session_state.dashboard_data:
    data   = st.session_state.dashboard_data
    amount = st.session_state.dashboard_amount
    period = st.session_state.period

    TICKERS   = data.get("tickers", ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN", "NVDA"])
    trained_raw = data.get("trained_at")
    trained_at  = datetime.fromisoformat(trained_raw).strftime("%d %b %Y, %I:%M %p") if trained_raw else "Unknown"

    stocks = []

    if period == "3month":
        d = data.get("3month", {})
        for t in TICKERS:
            s = d.get(t, {})
            cum_ret = (s.get("cumulative_return_pct", 0)) / 100
            profit  = amount * cum_ret
            stocks.append(dict(
                ticker=t,
                returnPct=s.get("cumulative_return_pct", 0),
                annPct=s.get("annualized_pct", 0),
                sharpe=s.get("sharpe", 0),
                volPct=s.get("volatility_pct", 0),
                risk=s.get("risk", "Medium"),
                price=s.get("current_price", 0),
                profit=round(profit * 100) / 100,
                final=round((amount + profit) * 100) / 100,
                score=s.get("score", 0),
                daily=s.get("daily_returns", []),
                extra="sharpe",
                sentiment=None,
                cagr=0,
                futurePrice=0,
            ))
        stocks.sort(key=lambda x: x["score"], reverse=True)

    elif period == "1year":
        d = data.get("1year", {})
        for t in TICKERS:
            s = d.get(t, {})
            cum_ret = (s.get("cumulative_return_pct", 0)) / 100
            profit  = amount * cum_ret
            stocks.append(dict(
                ticker=t,
                returnPct=s.get("cumulative_return_pct", 0),
                annPct=s.get("annualized_pct", 0),
                sharpe=s.get("sharpe", 0),
                volPct=s.get("volatility_pct", 0),
                risk=s.get("risk", "Medium"),
                price=s.get("current_price", 0),
                profit=round(profit * 100) / 100,
                final=round((amount + profit) * 100) / 100,
                score=s.get("score", 0),
                daily=[],
                extra="sentiment",
                sentiment=s.get("sentiment", 0),
                cagr=0,
                futurePrice=0,
            ))
        stocks.sort(key=lambda x: x["score"], reverse=True)

    elif period == "5year":
        d = data.get("5year", {})
        for t in TICKERS:
            s = d.get(t, {})
            ret5   = (s.get("total_return_pct", 0)) / 100
            profit = amount * ret5
            ann    = s.get("annual_return_pct", 0)
            stocks.append(dict(
                ticker=t,
                returnPct=s.get("total_return_pct", 0),
                annPct=ann,
                cagr=s.get("cagr_pct", 0),
                dlPred=s.get("dl_pred_pct", 0),
                price=s.get("current_price", 0),
                futurePrice=s.get("future_price", 0),
                risk="High" if abs(ann) > 25 else ("Medium" if abs(ann) > 12 else "Low"),
                profit=round(profit * 100) / 100,
                final=round((amount + profit) * 100) / 100,
                score=s.get("total_return_pct", 0),
                daily=[],
                extra="cagr",
                sentiment=None,
                sharpe=0,
                volPct=0,
            ))
        stocks.sort(key=lambda x: x["score"], reverse=True)

    period_label = {"3month": "3-Month", "1year": "1-Year", "5year": "5-Year"}[period]

    # ── No data fallback ─────────────────────────────────────────────────────
    if not stocks:
        st.markdown(f"""
        <div style="text-align:center;padding:60px 20px;color:var(--dim);">
          <div style="font-size:2rem;margin-bottom:16px;">⚠️</div>
          <div style="font-family:'Cormorant Garamond',serif;font-size:1.4rem;
                      color:var(--gold2);margin-bottom:10px;">No data yet for this period</div>
          <div style="font-size:11px;letter-spacing:.1em;line-height:1.8;">
            Run scheduler.py and wait for training to finish.<br/>Then refresh this page.
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    top = stocks[0]
    avg_return = sum(s["returnPct"] for s in stocks) / len(stocks)

    # ── Section title ─────────────────────────────────────────────────────────
    st.markdown(f"""
    <div style="font-family:'Cormorant Garamond',serif;font-weight:400;font-size:1.4rem;
                color:var(--gold2);letter-spacing:.08em;margin-bottom:20px;margin-top:24px;
                display:flex;align-items:center;gap:12px;">
      {period_label} Portfolio Recommendations
      <div style="flex:1;height:1px;background:linear-gradient(90deg,var(--border),transparent);"></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Top Banner ────────────────────────────────────────────────────────────
    prof_color = "var(--green)" if top["profit"] >= 0 else "var(--red)"
    prof_sign  = "+" if top["profit"] >= 0 else ""
    ret_sign   = "+" if top["returnPct"] >= 0 else ""
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,rgba(76,175,130,0.1),rgba(201,168,76,0.05));
                border:1px solid rgba(76,175,130,0.3);border-radius:4px;padding:22px 28px;
                margin-bottom:30px;display:flex;align-items:center;gap:20px;flex-wrap:wrap;">
      <div>
        <div style="background:rgba(76,175,130,0.15);border:1px solid rgba(76,175,130,0.4);
                    border-radius:3px;font-size:9px;letter-spacing:.25em;color:var(--green);
                    padding:4px 10px;text-transform:uppercase;display:inline-block;">Best Pick</div>
        <div style="font-family:'Cormorant Garamond',serif;font-size:2rem;color:var(--gold3);">
          {top["ticker"]}
        </div>
      </div>
      <div style="display:flex;flex-direction:column;gap:4px;">
        <div style="font-size:1.1rem;color:var(--green);font-weight:500;">
          {ret_sign}{top["returnPct"]:.2f}%
        </div>
        <div style="font-size:11px;color:var(--dim);">Projected Return</div>
      </div>
      <div style="margin-left:auto;text-align:right;">
        <div style="font-size:11px;color:var(--dim);">Invest {fmt(amount)} → get</div>
        <div style="font-size:1rem;color:var(--gold3);">{fmt(top["final"])}</div>
        <div style="font-size:11px;color:{prof_color};">
          {prof_sign}{fmt(top["profit"])} profit
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Summary Row ───────────────────────────────────────────────────────────
    avg_color = "var(--green)" if avg_return >= 0 else "var(--red)"
    avg_sign  = "+" if avg_return >= 0 else ""
    st.markdown(f"""
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:36px;">
      <div style="background:var(--navy2);border:1px solid var(--border);border-radius:4px;
                  padding:18px 22px;text-align:center;">
        <div style="font-size:9px;letter-spacing:.25em;color:var(--dim);text-transform:uppercase;
                    display:block;margin-bottom:8px;">Investment</div>
        <div style="font-family:'Cormorant Garamond',serif;font-size:1.6rem;color:var(--gold3);">
          {fmt(amount)}
        </div>
      </div>
      <div style="background:var(--navy2);border:1px solid var(--border);border-radius:4px;
                  padding:18px 22px;text-align:center;">
        <div style="font-size:9px;letter-spacing:.25em;color:var(--dim);text-transform:uppercase;
                    display:block;margin-bottom:8px;">Avg Projected Return</div>
        <div style="font-family:'Cormorant Garamond',serif;font-size:1.6rem;color:{avg_color};">
          {avg_sign}{avg_return:.1f}%
        </div>
      </div>
      <div style="background:var(--navy2);border:1px solid var(--border);border-radius:4px;
                  padding:18px 22px;text-align:center;">
        <div style="font-size:9px;letter-spacing:.25em;color:var(--dim);text-transform:uppercase;
                    display:block;margin-bottom:8px;">Best Stock Est. Value</div>
        <div style="font-family:'Cormorant Garamond',serif;font-size:1.6rem;color:var(--gold3);">
          {fmt(top["final"])}
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Stock Analysis title ───────────────────────────────────────────────────
    st.markdown("""
    <div style="font-family:'Cormorant Garamond',serif;font-weight:400;font-size:1.4rem;
                color:var(--gold2);letter-spacing:.08em;margin-bottom:20px;
                display:flex;align-items:center;gap:12px;">
      Stock Analysis
      <div style="flex:1;height:1px;background:linear-gradient(90deg,var(--border),transparent);"></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Stock Cards ───────────────────────────────────────────────────────────
    period_tag = {"5year": "5Y", "1year": "1Y", "3month": "90d"}[period]

    risk_styles = {
        "Low":    ("rgba(76,175,130,0.12)",  "var(--green)", "rgba(76,175,130,0.25)"),
        "Medium": ("rgba(201,168,76,0.12)",  "var(--gold)",  "rgba(201,168,76,0.25)"),
        "High":   ("rgba(224,92,92,0.12)",   "var(--red)",   "rgba(224,92,92,0.25)"),
    }

    # Render cards in rows of 3
    for row_start in range(0, len(stocks), 3):
        row_stocks = stocks[row_start:row_start + 3]
        cols = st.columns(len(row_stocks))
        for col, (idx_offset, s) in zip(cols, enumerate(row_stocks)):
            i = row_start + idx_offset
            with col:
                risk    = s.get("risk", "Medium")
                rs      = risk_styles.get(risk, risk_styles["Medium"])
                is_best = i == 0
                border  = "rgba(201,168,76,0.5)" if is_best else "var(--border)"
                best_badge = (
                    '<div style="position:absolute;top:10px;right:12px;font-size:8px;'
                    'letter-spacing:.2em;color:var(--gold);background:rgba(201,168,76,0.1);'
                    'border:1px solid rgba(201,168,76,0.25);border-radius:2px;padding:2px 8px;">'
                    'BEST PICK</div>'
                ) if is_best else ""

                ret_cls = "var(--green)" if s["returnPct"] >= 0 else "var(--red)"
                ann_cls = "var(--green)" if s["annPct"]    >= 0 else "var(--red)"
                ret_sign2 = "+" if s["returnPct"] >= 0 else ""
                ann_sign  = "+" if s["annPct"]    >= 0 else ""

                # Extra metrics
                if s["extra"] == "cagr":
                    extra_html = f"""
                    <div class="metric-cell">
                      <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                  color:var(--dim);display:block;margin-bottom:4px;">CAGR</div>
                      <div style="font-size:14px;color:var(--gold2);">{s["cagr"]:.1f}%</div>
                    </div>
                    <div class="metric-cell">
                      <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                  color:var(--dim);display:block;margin-bottom:4px;">5Y Price</div>
                      <div style="font-size:14px;color:var(--text);">${s["futurePrice"]:.2f}</div>
                    </div>"""
                else:
                    extra_html = f"""
                    <div class="metric-cell">
                      <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                  color:var(--dim);display:block;margin-bottom:4px;">Sharpe Ratio</div>
                      <div style="font-size:14px;color:var(--gold2);">{s["sharpe"]:.2f}</div>
                    </div>
                    <div class="metric-cell">
                      <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                  color:var(--dim);display:block;margin-bottom:4px;">Volatility</div>
                      <div style="font-size:14px;color:var(--text);">{s["volPct"]:.1f}%</div>
                    </div>"""

                # Sentiment bar (1-year only)
                sentiment_html = ""
                if s["extra"] == "sentiment" and s.get("sentiment") is not None:
                    sent     = s["sentiment"]
                    sent_pct = round((sent + 1) / 2 * 100)
                    if sent > 0.1:
                        sent_color, sent_label = "var(--green)", "Positive"
                    elif sent < -0.1:
                        sent_color, sent_label = "var(--red)",   "Negative"
                    else:
                        sent_color, sent_label = "var(--gold)",  "Neutral"
                    sentiment_html = f"""
                    <div style="margin-top:14px;border-top:1px solid var(--border);padding-top:12px;">
                      <div style="font-size:8px;letter-spacing:.2em;text-transform:uppercase;
                                  color:var(--dim);margin-bottom:6px;">
                        News Sentiment — {sent_label} ({sent:.3f})
                      </div>
                      <div style="height:6px;background:rgba(255,255,255,0.07);border-radius:3px;overflow:hidden;">
                        <div style="width:{sent_pct}%;height:100%;border-radius:3px;
                                    background:{sent_color};"></div>
                      </div>
                    </div>"""

                prof_color2 = "var(--green)" if s["profit"] >= 0 else "var(--red)"
                prof_sign2  = "+" if s["profit"] >= 0 else ""

                # Sparkline (only 3-month has daily data)
                spark_html = ""
                if s.get("daily"):
                    daily_json = json.dumps(s["daily"])
                    sp_color   = "#4caf82" if s["returnPct"] >= 0 else "#e05c5c"
                    sp_fill    = "rgba(76,175,130,0.35)" if s["returnPct"] >= 0 else "rgba(224,92,92,0.35)"
                    spark_html = f"""
                    <canvas id="spark_{s["ticker"]}" style="margin-top:14px;height:40px;width:100%;display:block;"></canvas>
                    <script>
                    (function(){{
                      var daily = {daily_json};
                      var canvas = document.getElementById('spark_{s["ticker"]}');
                      if(!canvas) return;
                      var ctx = canvas.getContext('2d');
                      canvas.width  = canvas.offsetWidth || 280;
                      canvas.height = 40;
                      var cum = [1];
                      daily.forEach(function(r){{ cum.push(cum[cum.length-1]*(1+r)); }});
                      var min=Math.min.apply(null,cum), max=Math.max.apply(null,cum);
                      var range=max-min||0.001, w=canvas.width, h=40, pad=4;
                      var pts=cum.map(function(v,i){{return{{
                        x:pad+(i/(cum.length-1))*(w-2*pad),
                        y:h-pad-((v-min)/range)*(h-2*pad)
                      }};}});
                      var grad=ctx.createLinearGradient(0,0,0,h);
                      grad.addColorStop(0,'{sp_fill}');
                      grad.addColorStop(1,'rgba(0,0,0,0)');
                      ctx.beginPath(); ctx.moveTo(pts[0].x,pts[0].y);
                      for(var i=1;i<pts.length;i++) ctx.lineTo(pts[i].x,pts[i].y);
                      ctx.lineTo(pts[pts.length-1].x,h); ctx.lineTo(pts[0].x,h);
                      ctx.closePath(); ctx.fillStyle=grad; ctx.fill();
                      ctx.beginPath(); ctx.moveTo(pts[0].x,pts[0].y);
                      for(var j=1;j<pts.length;j++) ctx.lineTo(pts[j].x,pts[j].y);
                      ctx.strokeStyle='{sp_color}'; ctx.lineWidth=1.5; ctx.stroke();
                    }})();
                    </script>"""

                st.markdown(f"""
                <div style="background:linear-gradient(160deg,var(--navy2),var(--navy3));
                            border:1px solid {border};border-radius:4px;padding:24px;
                            position:relative;overflow:hidden;margin-bottom:16px;">
                  {best_badge}
                  <div style="display:flex;align-items:center;gap:12px;margin-bottom:18px;">
                    <div style="background:rgba(201,168,76,0.1);border:1px solid rgba(201,168,76,0.25);
                                border-radius:3px;padding:4px 10px;font-family:'Cormorant Garamond',serif;
                                font-size:1.1rem;color:var(--gold2);">{s["ticker"]}</div>
                    <div style="font-size:9px;letter-spacing:.2em;text-transform:uppercase;
                                padding:3px 8px;border-radius:2px;
                                background:{rs[0]};color:{rs[1]};border:1px solid {rs[2]};">
                      {risk} Risk
                    </div>
                    <div style="margin-left:auto;font-size:10px;color:var(--dim);">Rank #{i+1}</div>
                  </div>
                  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                    <div>
                      <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                  color:var(--dim);display:block;margin-bottom:4px;">{period_tag} Return</div>
                      <div style="font-size:14px;color:{ret_cls};">{ret_sign2}{s["returnPct"]:.2f}%</div>
                    </div>
                    <div>
                      <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                  color:var(--dim);display:block;margin-bottom:4px;">Annual Return</div>
                      <div style="font-size:14px;color:{ann_cls};">{ann_sign}{s["annPct"]:.1f}%</div>
                    </div>
                    {extra_html}
                    <div>
                      <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                  color:var(--dim);display:block;margin-bottom:4px;">Current Price</div>
                      <div style="font-size:14px;color:var(--text);">${s["price"]:.2f}</div>
                    </div>
                  </div>
                  {sentiment_html}
                  <div style="margin-top:16px;border-top:1px solid var(--border);padding-top:14px;">
                    <div style="font-size:8px;letter-spacing:.25em;text-transform:uppercase;
                                color:var(--dim);display:block;margin-bottom:5px;">
                      Based on {fmt(amount)} investment
                    </div>
                    <div style="display:flex;justify-content:space-between;align-items:baseline;">
                      <div style="font-size:1.05rem;color:var(--gold3);">{fmt(s["final"])}</div>
                      <div style="font-size:12px;color:{prof_color2};">{prof_sign2}{fmt(s["profit"])}</div>
                    </div>
                  </div>
                  {spark_html}
                </div>
                """, unsafe_allow_html=True)

    # ── Model Info ─────────────────────────────────────────────────────────────
    models_map = {
        "3month": ["BiLSTM", "XGBoost", "LightGBM", "Ridge Meta-Ensemble"],
        "1year":  ["GRU", "Sentiment Analysis", "Finnhub News", "RobustScaler"],
        "5year":  ["Transformer", "Multi-Head Attention", "CAGR Blend"],
    }
    chips = "".join(
        f'<div style="font-size:9px;letter-spacing:.2em;color:var(--dim);background:rgba(201,168,76,0.05);'
        f'border:1px solid var(--border);border-radius:2px;padding:5px 12px;text-transform:uppercase;">'
        f'{m}</div>'
        for m in models_map[period]
    )
    st.markdown(f"""
    <div style="border-top:1px solid var(--border);margin-top:40px;padding-top:24px;
                display:flex;gap:12px;flex-wrap:wrap;align-items:center;">
      <span style="font-size:9px;letter-spacing:.2em;color:var(--dim);text-transform:uppercase;margin-right:4px;">
        Models:
      </span>
      {chips}
    </div>
    <div style="text-align:center;font-size:10px;color:var(--dim);letter-spacing:.12em;margin-top:18px;">
      Models last trained: {trained_at} &bull; Re-trains automatically every midnight
    </div>
    """, unsafe_allow_html=True)
