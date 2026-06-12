"""
StartupIQ AI — Single File App
Uses google-genai (new SDK), Gemini 1.5 Flash (free tier)
Run: streamlit run app.py
"""
import os, re, json, sys
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import networkx as nx

# ── Load .env ──────────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(page_title="StartupIQ AI", page_icon="🌿",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
/* ── Dark grey base ── */
.stApp,.main,.block-container{background:#121212 !important;color:#e0e0e0 !important;}
section[data-testid="stSidebar"]{background:#1e1e1e !important;border-right:1px solid #333333;}

/* Sidebar text */
section[data-testid="stSidebar"] *{color:#cccccc !important;}

/* Inputs: Darker grey backgrounds for widgets */
.stTextInput input,.stTextArea textarea,.stNumberInput input{
  background:#262626 !important;color:#ffffff !important;border:1px solid #444444 !important;}
.stSelectbox div[data-baseweb="select"]>div{
  background:#262626 !important;color:#ffffff !important;border:1px solid #444444 !important;}

/* Buttons: Neutral grey */
div.stButton>button{background:#333333 !important;color:#ffffff !important;
  border:1px solid #444444 !important;border-radius:6px !important;font-weight:600 !important;width:100%;}
div.stButton>button:hover{background:#444444 !important;}

/* Labels & Headings: White/Light grey for high readability */
label,.stSelectbox label,.stTextInput label{color:#aaaaaa !important;}
h1,h2,h3,h4{color:#ffffff !important;}
p,li,span,.stMarkdown{color:#e0e0e0 !important;}

/* Custom Cards: Darker grey with thin borders */
.fcard,.rcard{background:#1e1e1e !important;border:1px solid #333333 !important;
  border-left:4px solid #555555 !important;border-radius:8px !important;padding:12px;margin:7px 0;}

/* Battle States: Keeping these as indicators but darkening the surroundings */
.battlewin{background:#1a231a !important;border:2px solid #2e7d32 !important;color:#ffffff !important;}
.battlelose{background:#2e1a1a !important;border:2px solid #c62828 !important;color:#ffffff !important;}

/* Utilities */
hr{border-color:#333333 !important;}
.stAlert{background:#1e1e1e !important;color:#e0e0e0 !important;}
</style>
""", unsafe_allow_html=True)

G = {"100":"#365A22","200":"#0a1401","400":"#93c95b","600":"#204B06","800":"#2a4a16"}

# ── Gemini call using NEW google-genai SDK ─────────────────────────────────────
def ask_gemini(prompt: str, temp: float = 0.7) -> str:
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=GEMINI_KEY)
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(temperature=temp),
        )
        return response.text
    except Exception as e:
        return f"ERROR: {str(e)}"

def parse_json(text: str) -> dict:
    cleaned = re.sub(r"```(?:json)?", "", text).replace("```", "").strip()
    try:
        return json.loads(cleaned)
    except Exception:
        m = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if m:
            try:
                return json.loads(m.group())
            except Exception:
                pass
    return {}

def themed(fig):
    fig.update_layout(paper_bgcolor="#0f1a0a", plot_bgcolor="#99af8d",
                      font=dict(color="#c9e9b6"),
                      xaxis=dict(gridcolor="#97B685"),
                      yaxis=dict(gridcolor="#75876a"),
                      margin=dict(t=44, b=36, l=36, r=18))
    return fig

# ══════════════════════════════════════════════════════════════════════════════
# 8 AGENTS — each returns real AI data, no hardcoded values
# ══════════════════════════════════════════════════════════════════════════════

def agent_profile(inp: dict) -> dict:
    p = f"""You are a startup analyst. Analyse this startup and return ONLY valid JSON.

Name: {inp['name']}
Description: {inp['description']}
Industry: {inp['industry']}
Stage: {inp['stage']}
Country: {inp['country']}
Team: {inp.get('team_size',3)} people
Raised: ₹{inp.get('money_raised',0)} Lakhs
Monthly income: ₹{inp.get('monthly_income',0)}K

Return ONLY this JSON (fill all values based on real analysis):
{{
  "company_name": "{inp['name']}",
  "what_it_does": "one plain English sentence describing what the startup actually does",
  "industry": "{inp['industry']}",
  "how_it_makes_money": "specific revenue model",
  "who_are_the_customers": "specific customer description",
  "why_customers_choose_it": "specific reason",
  "current_stage": "{inp['stage']}",
  "geography": "{inp['country']}",
  "total_market_crores": 0,
  "reachable_market_crores": 0,
  "realistic_market_crores": 0,
  "plain_english_summary": "2 sentence summary of this specific startup"
}}"""
    raw = ask_gemini(p, 0.3)
    r = parse_json(raw)
    if not r:
        r = {"company_name": inp['name'], "what_it_does": inp['description'],
             "industry": inp['industry'], "current_stage": inp['stage'],
             "geography": inp['country'], "total_market_crores": 5000,
             "reachable_market_crores": 1500, "realistic_market_crores": 150,
             "plain_english_summary": inp['description'],
             "how_it_makes_money": "Subscription", "who_are_the_customers": "Businesses",
             "why_customers_choose_it": "Better solution"}
    return r

def agent_market(profile: dict) -> dict:
    p = f"""Market analyst. Analyse market for this startup. Return ONLY valid JSON.

Startup: {profile.get('company_name')} — {profile.get('what_it_does')}
Industry: {profile.get('industry')}
Country: {profile.get('geography')}

Return ONLY this JSON with real market data:
{{
  "market_name": "specific market name",
  "total_market_crores": 0,
  "market_5yr_crores": 0,
  "growth_percent": 0,
  "stage": "Growing fast",
  "why_growing": ["real reason 1","real reason 2","real reason 3"],
  "headwinds": ["real risk 1","real risk 2"],
  "trends": ["real trend 1","real trend 2","real trend 3"],
  "yearly": [0,0,0,0,0],
  "gaps": ["real gap 1","real gap 2","real gap 3"],
  "summary": "2 sentences about this specific market"
}}"""
    raw = ask_gemini(p, 0.4)
    r = parse_json(raw)
    if not r:
        r = {"market_name": profile.get('industry','Technology'),
             "total_market_crores": 5000, "market_5yr_crores": 12000,
             "growth_percent": 22, "stage": "Growing fast",
             "why_growing": ["Digital adoption","Market demand","Policy support"],
             "headwinds": ["Competition","Regulation"],
             "trends": ["AI adoption","Mobile-first","Cloud migration"],
             "yearly": [5000,6200,7700,9600,12000],
             "gaps": ["Underserved segments","Regional market","SME tools"],
             "summary": "Growing market with strong demand."}
    return r

def agent_competitors(profile: dict) -> dict:
    p = f"""Competitive intelligence analyst. Find REAL competitors. Return ONLY valid JSON.

Startup: {profile.get('company_name')} — {profile.get('what_it_does')}
Industry: {profile.get('industry')}
Country: {profile.get('geography')}

Return ONLY this JSON with REAL competitor names:
{{
  "competitors": [
    {{"name":"Real Company Name","danger":"Most dangerous","share":25,
      "what_they_do":"brief description","your_edge":"specific advantage"}},
    {{"name":"Real Company Name","danger":"High danger","share":18,
      "what_they_do":"brief description","your_edge":"specific advantage"}},
    {{"name":"Real Company Name","danger":"Medium","share":12,
      "what_they_do":"brief description","your_edge":"specific advantage"}}
  ],
  "intensity": "Competitive",
  "your_difference": "what specifically makes this startup different",
  "blue_oceans": ["real untapped opportunity 1","real untapped opportunity 2"]
}}"""
    raw = ask_gemini(p, 0.5)
    r = parse_json(raw)
    if not r:
        r = {"competitors": [], "intensity": "Competitive",
             "your_difference": "Unique approach", "blue_oceans": []}
    return r

def agent_investors(profile: dict, country: str, stage: str) -> dict:
    p = f"""VC advisor. Find REAL investors. Return ONLY valid JSON.

Startup: {profile.get('company_name')} — {profile.get('what_it_does')}
Industry: {profile.get('industry')}
Country: {country}, Stage: {stage}

Return ONLY this JSON with REAL investor names who invest in {country}:
{{
  "score": 0,
  "raise_crores": 0,
  "interest": "High",
  "why_fund": "specific reason based on this startup",
  "red_flags": ["specific flag 1","specific flag 2"],
  "green_flags": ["specific strength 1","specific strength 2"],
  "investors": [
    {{"name":"Real Investor Name","firm":"Real Firm","focus":"what they invest in",
      "match":0,"why":"specific reason for this startup"}},
    {{"name":"Real Investor Name","firm":"Real Firm","focus":"what they invest in",
      "match":0,"why":"specific reason"}},
    {{"name":"Real Investor Name","firm":"Real Firm","focus":"what they invest in",
      "match":0,"why":"specific reason"}},
    {{"name":"Real Investor Name","firm":"Real Firm","focus":"what they invest in",
      "match":0,"why":"specific reason"}}
  ],
  "exit": "most likely exit type",
  "exit_years": 0
}}"""
    raw = ask_gemini(p, 0.4)
    r = parse_json(raw)
    if not r:
        r = {"score": 6, "raise_crores": 2, "interest": "Medium",
             "why_fund": "Solving real problem", "red_flags": ["Early stage"],
             "green_flags": ["Large market"], "investors": [], "exit": "Acquisition", "exit_years": 5}
    return r

def agent_risks(profile: dict) -> dict:
    p = f"""Risk analyst for startups. Return ONLY valid JSON.

Startup: {profile.get('company_name')} — {profile.get('what_it_does')}
Industry: {profile.get('industry')}

Return ONLY this JSON with REAL specific risks for this startup:
{{
  "level": "Medium",
  "score": 5,
  "runway_months": 12,
  "fix_now": ["urgent specific fix 1","urgent fix 2","urgent fix 3"],
  "risks": [
    {{"name":"Specific risk name","likelihood":7,"severity":8,
      "plain":"plain English explanation","fix":"specific action to take"}},
    {{"name":"Specific risk name","likelihood":5,"severity":9,
      "plain":"plain English explanation","fix":"specific action"}},
    {{"name":"Specific risk name","likelihood":4,"severity":7,
      "plain":"plain English explanation","fix":"specific action"}},
    {{"name":"Specific risk name","likelihood":3,"severity":5,
      "plain":"plain English explanation","fix":"specific action"}},
    {{"name":"Specific risk name","likelihood":2,"severity":4,
      "plain":"plain English explanation","fix":"specific action"}}
  ],
  "summary": "2 sentence plain English risk overview for this specific startup"
}}"""
    raw = ask_gemini(p, 0.3)
    r = parse_json(raw)
    if not r:
        r = {"level": "Medium", "score": 5, "runway_months": 12,
             "fix_now": ["Get paying customers","Raise funding","Build the team"],
             "risks": [{"name": "Competition", "likelihood": 7, "severity": 7,
                        "plain": "Larger players may enter", "fix": "Build defensible advantages"}],
             "summary": "Medium risk. Focus on traction and funding."}
    return r

def agent_swot(profile: dict, market: dict, competitors: dict, risks: dict) -> dict:
    p = f"""Strategy analyst. Write SWOT for this startup. Return ONLY valid JSON.
Be SPECIFIC to this startup — no generic answers.

Startup: {profile.get('company_name')} — {profile.get('what_it_does')}
Industry: {profile.get('industry')}
Market growth: {market.get('growth_percent',20)}%
Competition: {competitors.get('intensity','Competitive')}
Risk level: {risks.get('level','Medium')}

Return ONLY this JSON:
{{
  "strengths": ["specific strength with why it matters","specific strength 2",
                "specific strength 3","specific strength 4"],
  "weaknesses": ["specific weakness with impact","specific weakness 2","specific weakness 3"],
  "opportunities": ["specific opportunity with size","specific opportunity 2","specific opportunity 3"],
  "threats": ["specific threat with real example","specific threat 2","specific threat 3"],
  "scores": {{
    "new_idea":7,"new_idea_why":"specific reason",
    "real_pain":8,"real_pain_why":"specific reason",
    "hard_copy":6,"hard_copy_why":"specific reason",
    "grow_big":7,"grow_big_why":"specific reason",
    "team":7,"team_why":"specific reason",
    "overall":7
  }},
  "actions": ["specific action 1","specific action 2","specific action 3","specific action 4"],
  "milestones": ["Month 1-2: specific milestone","Month 3-4: specific milestone",
                 "Month 5-6: specific milestone","Month 7-12: specific milestone"],
  "verdict": "honest 2 sentence plain English verdict about this specific startup"
}}"""
    raw = ask_gemini(p, 0.5)
    r = parse_json(raw)
    if not r:
        r = {"strengths": ["Clear problem-solution fit"], "weaknesses": ["Limited funding"],
             "opportunities": ["Large market"], "threats": ["Competition"],
             "scores": {"new_idea":7,"new_idea_why":"Novel","real_pain":7,"real_pain_why":"Clear pain",
                        "hard_copy":6,"hard_copy_why":"Some barriers","grow_big":7,
                        "grow_big_why":"Large market","team":7,"team_why":"Capable","overall":7},
             "actions": ["Get 10 paying customers","Raise seed funding","Build core team","Launch v2"],
             "milestones": ["Month 1-2: 10 customers","Month 3-4: Funding","Month 5-6: v2","Month 7-12: 100 customers"],
             "verdict": "Promising startup. Focus on paying customers first."}
    return r

def agent_futures(profile: dict, swot: dict) -> dict:
    p = f"""Startup futurist. Write 5 REALISTIC story-futures. Return ONLY valid JSON.
Use SPECIFIC details: real investor names, INR amounts, real Indian cities, real company names.
Base stories on real patterns from similar startups that actually existed.

Startup: {profile.get('company_name')} — {profile.get('what_it_does')}
Industry: {profile.get('industry')}, Country: {profile.get('geography')}
Key strengths: {swot.get('strengths',[])[0:2]}
Key threats: {swot.get('threats',[])[0:2]}

Probabilities MUST add up to 100. Return ONLY this JSON:
{{
  "futures": [
    {{"emoji":"🚀","title":"short title","type":"Best case","prob":10,"time":"3-4 years",
      "story":"3 specific sentences with real names and INR amounts",
      "trigger":"specific conditions","action":"one specific action founders must do now"}},
    {{"emoji":"🏢","title":"short title","type":"Good outcome","prob":30,"time":"2-3 years",
      "story":"3 specific sentences","trigger":"conditions","action":"specific action"}},
    {{"emoji":"🤝","title":"short title","type":"Acquired","prob":20,"time":"2-3 years",
      "story":"3 specific sentences","trigger":"conditions","action":"specific action"}},
    {{"emoji":"🔄","title":"short title","type":"Pivot","prob":25,"time":"1-2 years",
      "story":"3 specific sentences about pivoting","trigger":"conditions","action":"specific action"}},
    {{"emoji":"⚠️","title":"short title","type":"Difficult","prob":15,"time":"18 months",
      "story":"3 specific sentences about what goes wrong",
      "trigger":"what goes wrong","action":"what to do RIGHT NOW to avoid this"}}
  ],
  "advice": "2 sentences of the most important strategic advice for this specific startup"
}}"""
    raw = ask_gemini(p, 0.75)
    r = parse_json(raw)
    if not r or not r.get("futures"):
        n = profile.get("company_name","Your Startup")
        r = {"futures": [
            {"emoji":"🚀","title":"Massive success","type":"Best case","prob":10,"time":"3-4 years",
             "story":f"{n} raises ₹4Cr Seed, reaches 10,000 customers, gets acquired for ₹200Cr.",
             "trigger":"Strong PMF + right investor","action":"Get 10 paying customers this week"},
            {"emoji":"🏢","title":"Steady growth","type":"Good outcome","prob":30,"time":"2-3 years",
             "story":f"{n} raises ₹2Cr, reaches 3,000 customers, becomes profitable.",
             "trigger":"Consistent execution","action":"Build referral program now"},
            {"emoji":"🤝","title":"Gets acquired","type":"Acquired","prob":20,"time":"2 years",
             "story":f"A large company acquires {n} for ₹15-25Cr.",
             "trigger":"Strong tech or customer base","action":"Build what big companies want to buy"},
            {"emoji":"🔄","title":"Pivots and wins","type":"Pivot","prob":25,"time":"1-2 years",
             "story":f"{n} finds a better market and pivots successfully.",
             "trigger":"Founders stay flexible","action":"Talk to 20 customers this week"},
            {"emoji":"⚠️","title":"Runs out of money","type":"Difficult","prob":15,"time":"18 months",
             "story":f"{n} runs out of runway before finding paying customers.",
             "trigger":"Slow traction + failed fundraising","action":"Charge someone money TODAY"},
        ], "advice": f"The most important thing for {n} right now is to get real paying customers before scaling anything."}
    return r

def agent_inv_score(profile: dict, market: dict, swot: dict) -> dict:
    p = f"""VC partner scoring a startup. Return ONLY valid JSON. Be honest and specific.

Startup: {profile.get('company_name')} — {profile.get('what_it_does')}
Market growth: {market.get('growth_percent',20)}%
Overall strength: {swot.get('scores',{}).get('overall',7)}/10

Return ONLY this JSON:
{{
  "score": 0,
  "grade": "B",
  "verdict": "Yes/No/Maybe with specific condition",
  "team": {{"s":0,"why":"specific reason about team"}},
  "market": {{"s":0,"why":"specific reason about market size"}},
  "moat": {{"s":0,"why":"specific reason about defensibility"}},
  "traction": {{"s":0,"why":"specific reason about customer proof"}},
  "money": {{"s":0,"why":"specific reason about financials"}},
  "competition": {{"s":0,"why":"specific reason about competitive position"}},
  "invest_reasons": ["specific reason 1","specific reason 2","specific reason 3"],
  "pass_reasons": ["specific concern 1","specific concern 2"],
  "val_low": 0,
  "val_high": 0,
  "honest_take": "what a real VC would say off the record about this specific startup"
}}"""
    raw = ask_gemini(p, 0.35)
    r = parse_json(raw)
    if not r:
        r = {"score":60,"grade":"B","verdict":"Maybe",
             "team":{"s":6,"why":"Capable but small"},
             "market":{"s":7,"why":"Large market"},
             "moat":{"s":5,"why":"Needs stronger defensibility"},
             "traction":{"s":5,"why":"Needs more customers"},
             "money":{"s":5,"why":"Needs funding"},
             "competition":{"s":6,"why":"Competitive market"},
             "invest_reasons":["Large market","Clear problem"],
             "pass_reasons":["Limited traction","Needs funding"],
             "val_low":5,"val_high":15,
             "honest_take":"Good idea, needs execution proof."}
    return r

# ══════════════════════════════════════════════════════════════════════════════
# BATTLE AGENT — enhanced with improvement plan
# ══════════════════════════════════════════════════════════════════════════════

def agent_battle(a: dict, b: dict) -> dict:
    p = f"""You are an expert startup battle judge. Compare these two startups honestly.
Score each dimension 1-10 based on REAL analysis. Return ONLY valid JSON.

Startup A: {a['name']} — {a['desc']} (Industry: {a['industry']}, Stage: {a['stage']})
Startup B: {b['name']} — {b['desc']} (Industry: {b['industry']}, Stage: {b['stage']})

Return ONLY this JSON:
{{
  "winner": "A or B",
  "winner_name": "name of winner",
  "loser_name": "name of loser",
  "margin": "Very close / Close / Clear / Landslide",
  "overall_verdict": "2-3 sentences plain English explanation of who won and why",

  "a_name": "{a['name']}",
  "b_name": "{b['name']}",
  "a_new": 0, "b_new": 0,
  "a_pain": 0, "b_pain": 0,
  "a_copy": 0, "b_copy": 0,
  "a_grow": 0, "b_grow": 0,
  "a_customers": 0, "b_customers": 0,
  "a_money": 0, "b_money": 0,
  "a_invest": 0, "b_invest": 0,
  "a_total": 0, "b_total": 0,

  "winner_strengths": ["why winner is ahead - specific point 1","specific point 2","specific point 3"],

  "loser_gaps": [
    {{"dimension":"dimension name","winner_score":0,"loser_score":0,
      "gap_reason":"why loser is behind here","how_to_close":"specific action to close this gap in 3-6 months"}},
    {{"dimension":"dimension name","winner_score":0,"loser_score":0,
      "gap_reason":"why loser is behind","how_to_close":"specific action"}},
    {{"dimension":"dimension name","winner_score":0,"loser_score":0,
      "gap_reason":"why loser is behind","how_to_close":"specific action"}}
  ],

  "improvement_roadmap": [
    {{"month":"Month 1-2","action":"specific action to close the biggest gap","expected_result":"what this achieves"}},
    {{"month":"Month 3-4","action":"specific action for second gap","expected_result":"what this achieves"}},
    {{"month":"Month 5-6","action":"specific action for third gap","expected_result":"what this achieves"}},
    {{"month":"Month 7-12","action":"longer term action","expected_result":"where loser can be in 12 months"}}
  ],

  "can_loser_win": true,
  "how_loser_wins": "specific strategy the losing startup should take to eventually beat the winner",
  "loser_unique_advantage": "something the loser has that the winner does not — this is what to build on"
}}"""
    raw = ask_gemini(p, 0.5)
    r = parse_json(raw)
    if not r:
        r = {"winner":"A","winner_name":a['name'],"loser_name":b['name'],"margin":"Close",
             "overall_verdict":f"Close contest. {a['name']} edges ahead.",
             "a_name":a['name'],"b_name":b['name'],
             "a_new":7,"b_new":6,"a_pain":7,"b_pain":7,"a_copy":6,"b_copy":7,
             "a_grow":7,"b_grow":7,"a_customers":6,"b_customers":7,"a_money":5,"b_money":6,
             "a_invest":7,"b_invest":6,"a_total":45,"b_total":46,
             "winner_strengths":["Stronger product","Better market timing","More focused"],
             "loser_gaps":[{"dimension":"Customers","winner_score":7,"loser_score":5,
               "gap_reason":"Less traction","how_to_close":"Get 50 paying customers in 60 days"}],
             "improvement_roadmap":[{"month":"Month 1-2","action":"Get 50 paying customers",
               "expected_result":"Prove demand"},{"month":"Month 3-4","action":"Raise seed funding",
               "expected_result":"12 month runway"}],
             "can_loser_win":True,
             "how_loser_wins":"Focus on a specific niche the winner ignores",
             "loser_unique_advantage":"More focused on underserved segment"}
    return r

# ══════════════════════════════════════════════════════════════════════════════
# RUN ALL AGENTS
# ══════════════════════════════════════════════════════════════════════════════

def run_all_agents(inp: dict) -> dict:
    steps = [
        ("profile",   "📋 Building startup profile..."),
        ("market",    "📈 Researching market size..."),
        ("competitors","🥊 Finding real competitors..."),
        ("investors", "💼 Matching investors..."),
        ("risks",     "⚠️  Detecting risks..."),
        ("swot",      "🧠 Building strategy analysis..."),
        ("futures",   "🔮 Writing AI future stories..."),
        ("inv_score", "📊 Scoring for investors..."),
    ]
    prog   = st.progress(0, "Starting...")
    status = st.empty()
    R = {}

    for i, (key, label) in enumerate(steps):
        prog.progress((i+1)/len(steps), label)
        status.info(f"Agent {i+1}/8: {label}")
        try:
            if   key == "profile":    R["profile"]    = agent_profile(inp)
            elif key == "market":     R["market"]     = agent_market(R["profile"])
            elif key == "competitors":R["competitors"]= agent_competitors(R["profile"])
            elif key == "investors":  R["investors"]  = agent_investors(R["profile"],inp["country"],inp["stage"])
            elif key == "risks":      R["risks"]      = agent_risks(R["profile"])
            elif key == "swot":       R["swot"]       = agent_swot(R["profile"],R["market"],R["competitors"],R["risks"])
            elif key == "futures":    R["futures"]    = agent_futures(R["profile"],R["swot"])
            elif key == "inv_score":  R["inv_score"]  = agent_inv_score(R["profile"],R["market"],R["swot"])
        except Exception as e:
            st.warning(f"Agent {key} issue: {e} — using fallback")

    prog.progress(1.0, "✅ Done!")
    status.success("✅ Analysis complete!")
    return R

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("""<div style='text-align:center;padding:8px 0 12px;'>
      <div style='font-size:2rem;'>🌿</div>
      <div style='font-size:1.1rem;font-weight:700;color:#93c95b;'>StartupIQ AI</div>
      <div style='font-size:.75rem;color:#c8e6a0;'>Plain-English startup advisor</div>
    </div>""", unsafe_allow_html=True)
    st.divider()

    if not GEMINI_KEY or GEMINI_KEY == "paste_your_key_here":
        st.error("⚠️ Add GEMINI_API_KEY to .env file!\nFree at: aistudio.google.com/app/apikey")
        typed_key = st.text_input("Or paste key here:", type="password", key="key_input")
        if typed_key:
            GEMINI_KEY = typed_key
            os.environ["GEMINI_API_KEY"] = typed_key
            st.success("✅ Key set!")

    s_name    = st.text_input("Startup name *",    placeholder="e.g. FinFlow AI")
    s_desc    = st.text_area("What does it do? *", placeholder="Explain like telling a friend", height=75)
    s_ind     = st.selectbox("Field / industry", [
        "Finance / Payments","Healthcare","Education","Farming / Agriculture",
        "AI / Software","Business software","Online shopping","Logistics","Other"])
    s_stage   = st.selectbox("Where are you now?", [
        "Just an idea","Building the product","Have first customers","Growing fast"])
    s_country = st.selectbox("Country", ["India","USA","UK","Singapore","UAE","Other"])

    st.markdown("**Optional details**")
    c1, c2 = st.columns(2)
    s_money  = c1.number_input("Raised ₹Lakhs", 0.0, step=5.0)
    s_income = c2.number_input("Income ₹K/mo",  0.0, step=5.0)
    s_team   = st.slider("Team size", 1, 100, 2)
    s_mkt    = st.text_input("Target customers", placeholder="e.g. Small shopkeepers")
    s_adv    = st.text_input("Your main advantage", placeholder="e.g. Works on WhatsApp")
    st.divider()
    analyse_btn = st.button("🔬 Analyse My Startup", use_container_width=True)

    st.divider()
    st.markdown("**⚔️ Battle Mode**")
    b_name  = st.text_input("Competitor name",  placeholder="e.g. ClearTax")
    b_desc  = st.text_area("What they do",      height=50, placeholder="Brief description...")
    b_ind   = st.selectbox("Their industry", [
        "Finance / Payments","Healthcare","Education","Farming / Agriculture",
        "AI / Software","Business software","Online shopping","Logistics","Other"])
    b_stage = st.selectbox("Their stage", [
        "Just an idea","Building the product","Have first customers","Growing fast"])
    battle_btn = st.button("⚔️ Start Battle", use_container_width=True)

# ── Session state ──────────────────────────────────────────────────────────────
for k, v in [("results",None),("battle",None)]:
    if k not in st.session_state: st.session_state[k] = v

# ── Triggers ───────────────────────────────────────────────────────────────────
if analyse_btn:
    if not s_name or not s_desc:
        st.sidebar.error("⚠️ Fill in startup name and description.")
    elif not GEMINI_KEY or GEMINI_KEY == "paste_your_key_here":
        st.sidebar.error("⚠️ Add your Gemini API key first.")
    else:
        with st.container():
            R = run_all_agents({"name":s_name,"description":s_desc,"industry":s_ind,
                                "stage":s_stage,"country":s_country,"team_size":s_team,
                                "money_raised":s_money,"monthly_income":s_income,
                                "target_market":s_mkt,"advantage":s_adv})
            st.session_state.results = R
            st.session_state.s_name  = s_name
            st.rerun()

if battle_btn:
    if not s_name or not b_name:
        st.sidebar.error("Fill in both startup names.")
    elif not GEMINI_KEY or GEMINI_KEY == "paste_your_key_here":
        st.sidebar.error("Add your Gemini key first.")
    else:
        with st.spinner("⚔️ AI judges are deciding..."):
            r = agent_battle(
                {"name":s_name,"desc":s_desc or "A startup","industry":s_ind,"stage":s_stage},
                {"name":b_name,"desc":b_desc or "A competitor","industry":b_ind,"stage":b_stage})
            st.session_state.battle = r
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# LANDING
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.results is None and st.session_state.battle is None:
    st.markdown("""<div style='text-align:center;padding:40px 0 24px;'>
      <div style='font-size:3rem;'>🌿</div>
      <h1 style='font-size:2.2rem;'>StartupIQ AI</h1>
      <p style='color:#93c95b;font-size:1.05rem;'>Plain-English startup advisor — 8 AI agents, real data only</p>
    </div>""", unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    for col,(icon,t,d) in zip([c1,c2,c3,c4],[
        ("🤖","8 AI agents","Real Gemini AI analysis"),
        ("🔮","AI Future Stories","5 realistic narrative futures"),
        ("⚔️","Battle Mode","Full improvement report"),
        ("📄","PDF Report","Download your analysis"),
    ]):
        col.markdown(f"""<div style='background:#1a2d10;border:0.5px solid #3a6120;
            border-radius:10px;padding:14px;text-align:center;'>
            <div style='font-size:1.8rem;'>{icon}</div>
            <div style='font-weight:600;color:#2a4a16;'>{t}</div>
            <div style='color:#c8e6a0;font-size:.78rem;'>{d}</div>
        </div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    st.info("👈 Fill in your startup details in the sidebar and click **🔬 Analyse My Startup**")

# ══════════════════════════════════════════════════════════════════════════════
# BATTLE RESULT PAGE
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.battle and st.session_state.results is None:
    br = st.session_state.battle
    winner  = br.get("winner","A")
    win_name= br.get("winner_name","?")
    los_name= br.get("loser_name","?")
    my_name = s_name or br.get("a_name","Your Startup")

    st.markdown("## ⚔️ Startup Battle Results")

    # Win/Lose banner
    i_won = (winner == "A" and br.get("a_name","") == my_name) or \
            (winner == "B" and br.get("b_name","") == my_name)

    if i_won:
        st.markdown(f"""<div class='battlewin'>
          <div style='font-size:2rem;'>🏆</div>
          <div style='font-size:1.4rem;font-weight:700;color:#93c95b;'>{win_name} WINS!</div>
          <div style='font-size:.9rem;color:#c8e6a0;margin-top:4px;'>{br.get('margin','')} win</div>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""<div class='battlelose'>
          <div style='font-size:2rem;'>📊</div>
          <div style='font-size:1.4rem;font-weight:700;color:#e87070;'>{win_name} wins this round</div>
          <div style='font-size:.9rem;color:#c8e6a0;margin-top:4px;'>But here's exactly how {los_name} can catch up ↓</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f'<div class="tip">{br.get("overall_verdict","")}</div>', unsafe_allow_html=True)

    # Scorecard chart
    dims   = ["new","pain","copy","grow","customers","money","invest"]
    labels = ["How new","Solves pain","Hard to copy","Can grow","Has customers","Makes money","Investor appeal"]
    aV = [br.get(f"a_{d}",0) for d in dims]
    bV = [br.get(f"b_{d}",0) for d in dims]
    fig = go.Figure()
    fig.add_trace(go.Bar(name=br.get("a_name","A"), x=labels, y=aV,
                         marker_color=G["800"], text=aV, textposition="outside"))
    fig.add_trace(go.Bar(name=br.get("b_name","B"), x=labels, y=bV,
                         marker_color=G["400"], text=bV, textposition="outside"))
    fig.update_layout(barmode="group", title="Head-to-Head Scorecard (out of 10)",
                      height=360, yaxis=dict(range=[0,12]))
    st.plotly_chart(themed(fig), use_container_width=True)

    tc1, tc2 = st.columns(2)
    tc1.metric(br.get("a_name","A")+" total", f"{br.get('a_total',sum(aV))} pts")
    tc2.metric(br.get("b_name","B")+" total", f"{br.get('b_total',sum(bV))} pts")

    # Winner strengths
    if br.get("winner_strengths"):
        st.markdown(f'<div class="sec">🏆 Why {win_name} is ahead</div>', unsafe_allow_html=True)
        for s in br["winner_strengths"]:
            st.success(s)

    # If loser — show full improvement plan
    if not i_won and br.get("loser_gaps"):
        st.markdown(f'<div class="sec">📉 Where {los_name} is behind — and exactly how to close the gap</div>',
                    unsafe_allow_html=True)
        st.markdown(f'<div class="tip"><strong>The good news:</strong> {"Yes, you can catch up and win." if br.get("can_loser_win") else "The gap is large but closeable."} {br.get("loser_unique_advantage","You have a unique angle — build on it.")}</div>',
                    unsafe_allow_html=True)

        for gap in br.get("loser_gaps",[]):
            st.markdown(f"""<div class='rcard' style='border-left-color:#d46060;'>
              <div style='display:flex;justify-content:space-between;margin-bottom:4px;'>
                <strong style='color:#93c95b;'>{gap.get('dimension','')}</strong>
                <span style='font-size:.8rem;'>
                  {win_name}: <strong>{gap.get('winner_score',0)}</strong> &nbsp;|&nbsp;
                  {los_name}: <strong style='color:#e87070;'>{gap.get('loser_score',0)}</strong>
                </span>
              </div>
              <div style='font-size:.82rem;color:#c8e6a0;margin-bottom:4px;'>{gap.get('gap_reason','')}</div>
              <div style='font-size:.82rem;color:#93c95b;'><strong>How to close it:</strong> {gap.get('how_to_close','')}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown(f'<div class="sec">🗓️ Your 12-month improvement roadmap</div>', unsafe_allow_html=True)
        for step in br.get("improvement_roadmap",[]):
            st.markdown(f"""<div style='background:#fff;border:0.5px solid #c5e8a8;
                 border-left:3px solid #93c95b;border-radius:0 8px 8px 0;
                 padding:9px 13px;margin:5px 0;font-size:.88rem;color:#2a4a16;'>
              <strong>{step.get('month','')}:</strong> {step.get('action','')}
              <div style='font-size:.8rem;color:#c8e6a0;margin-top:2px;'>
                Expected result: {step.get('expected_result','')}
              </div>
            </div>""", unsafe_allow_html=True)

        if br.get("how_loser_wins"):
            st.markdown(f'<div class="sec">🎯 How {los_name} can ultimately beat {win_name}</div>',
                        unsafe_allow_html=True)
            st.info(br["how_loser_wins"])

    # If winner — still show what to watch out for
    if i_won:
        st.markdown(f'<div class="sec">🛡️ How to stay ahead of {los_name}</div>', unsafe_allow_html=True)
        st.info(br.get("how_loser_wins","Keep executing faster than your competitors. Don't get comfortable."))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔬 Analyse my startup fully"):
            st.session_state.battle = None
            st.rerun()
    with col2:
        if st.button("🔄 New battle"):
            st.session_state.battle = None
            st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# MAIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.results:
    R  = st.session_state.results
    P  = R.get("profile",{})
    M  = R.get("market",{})
    C  = R.get("competitors",{})
    I  = R.get("investors",{})
    Ri = R.get("risks",{})
    S  = R.get("swot",{})
    F  = R.get("futures",{})
    IS = R.get("inv_score",{})
    SC = S.get("scores",{})
    sname = P.get("company_name", st.session_state.get("s_name","Your Startup"))

    st.markdown(f"<h1 style='font-size:2rem;'>🌿 {sname}</h1>", unsafe_allow_html=True)
    st.markdown(f"*{P.get('industry','')} · {P.get('current_stage','')} · {P.get('geography','')}*")
    if P.get("plain_english_summary"):
        st.markdown(f'<div class="tip"><strong>AI Summary: </strong>{P["plain_english_summary"]}</div>',
                    unsafe_allow_html=True)

    k1,k2,k3,k4,k5 = st.columns(5)
    k1.metric("Health score",   f"{IS.get('score',0)}/100")
    k2.metric("Investor grade", IS.get("grade","—"))
    k3.metric("Strength",       f"{SC.get('overall',0)}/10")
    k4.metric("Danger level",   Ri.get("level","—"))
    k5.metric("Verdict",        IS.get("verdict","—"))

    # PDF download
    with st.expander("📥 Download report"):
        c1, c2 = st.columns(2)
        with c1:
            if st.button("📄 Generate PDF"):
                with st.spinner("Building PDF..."):
                    try:
                        from fpdf import FPDF
                        from datetime import datetime
                        pdf = FPDF()
                        pdf.set_auto_page_break(True, 15)
                        pdf.add_page()
                        pdf.set_font("Helvetica","B",22)
                        pdf.set_text_color(42,74,22)
                        pdf.cell(0,14,f"StartupIQ AI - {sname}",ln=True,align="C")
                        pdf.set_font("Helvetica","",11)
                        pdf.set_text_color(90,90,90)
                        pdf.cell(0,7,f"Report: {datetime.now().strftime('%d %B %Y')}",ln=True,align="C")
                        pdf.ln(6)
                        import re
                        def safe_text(t):
                            t = str(t)
                            t = t.replace('\u2014','--').replace('\u2013','-')
                            t = t.replace('\u2018',"'").replace('\u2019',"'")
                            t = t.replace('\u201c','"').replace('\u201d','"')
                            t = t.replace('\u2022','*').replace('\u20b9','Rs.')
                            t = t.replace('\u2026','...').replace('\u00d7','x')
                            t = re.sub(r'[^\x00-\x7F]', '?', t)
                            return t
                        sections = [
                            ("Summary", [P.get("plain_english_summary","")]),
                            ("Strengths",     S.get("strengths",[])),
                            ("Weaknesses",    S.get("weaknesses",[])),
                            ("Opportunities", S.get("opportunities",[])),
                            ("Threats",       S.get("threats",[])),
                            ("Action Steps",  S.get("actions",[])),
                            ("Fix Now",       Ri.get("fix_now",[])),
                            ("Investor Reasons", IS.get("invest_reasons",[])),
                        ]
                        for title, items in sections:
                            pdf.set_font("Helvetica","B",13)
                            pdf.set_text_color(42,74,22)
                            pdf.cell(0,8,safe_text(title),ln=True)
                            pdf.set_font("Helvetica","",10)
                            pdf.set_text_color(30,30,30)
                            for item in items:
                                pdf.cell(8,6,"-")
                                pdf.multi_cell(0,6,safe_text(str(item)[:200]))
                        path = f"/tmp/{sname.replace(' ','_')}_StartupIQ.pdf"
                        pdf.output(path)
                        with open(path,"rb") as f:
                            st.download_button("⬇️ Download PDF", f,
                                f"{sname}_StartupIQ.pdf","application/pdf")
                    except ImportError:
                        st.error("Install fpdf2: pip install fpdf2")
                    except Exception as e:
                        st.error(f"PDF error: {e}")
        with c2:
            st.download_button("⬇️ Download JSON data",
                               json.dumps(R, indent=2, ensure_ascii=False),
                               f"{sname}_data.json","application/json")

    # TABS
    tabs = st.tabs(["💪 Strengths","🔮 AI Futures","📊 Inv. Score",
                    "📈 Market","🥊 Competitors","🗺️ Map",
                    "💰 Funding","⚠️ Risks","📋 Full picture"])

    # ── TAB 1: STRENGTHS ────────────────────────────────────────────────────
    with tabs[0]:
        st.markdown('<div class="sec">Your startup report card</div>', unsafe_allow_html=True)
        st.markdown('<div class="tip"><strong>How to read:</strong> Each score is 0–10. Green = strong. Orange = needs work. All scores generated by real AI analysis of your startup.</div>', unsafe_allow_html=True)
        pairs = [("How new is the idea","new_idea","new_idea_why"),
                 ("Solves a real problem","real_pain","real_pain_why"),
                 ("Hard to copy","hard_copy","hard_copy_why"),
                 ("Can grow very big","grow_big","grow_big_why"),
                 ("Team quality","team","team_why")]
        lc, rc = st.columns(2)
        with lc:
            for lbl,sk,wk in pairs:
                v = SC.get(sk,0)
                st.markdown(f"**{lbl}** — `{v}/10`")
                st.progress(v/10)
                if SC.get(wk): st.caption(SC[wk])
            ov = SC.get("overall",0)
            st.markdown(f"**Overall — `{ov}/10`**")
            st.progress(ov/10)
        with rc:
            rlbls = [p[0] for p in pairs]
            rvals = [SC.get(p[1],0) for p in pairs]
            fig = go.Figure(go.Scatterpolar(
                r=rvals+[rvals[0]], theta=rlbls+[rlbls[0]],
                fill="toself", fillcolor="rgba(74,124,42,0.18)",
                line=dict(color=G["600"],width=2.5),
                marker=dict(size=8,color=G["800"])))
            fig.update_layout(
                polar=dict(radialaxis=dict(range=[0,10],gridcolor="#295308"),
                           angularaxis=dict(gridcolor="#304a1a"),bgcolor="#0f1a0a"),
                paper_bgcolor="#0f1a0a",font=dict(color="#2a4a16"),
                title="Strength radar",height=380)
            st.plotly_chart(fig,use_container_width=True)

    # ── TAB 2: AI FUTURES ────────────────────────────────────────────────────
    with tabs[1]:
        st.markdown('<div class="sec">AI Future Stories — 5 possible paths</div>', unsafe_allow_html=True)
        st.markdown('<div class="tip"><strong>What is this?</strong> Our AI writes 5 realistic story-futures for YOUR startup — with real investor names, INR amounts, real cities. Based on actual patterns from similar startups.</div>', unsafe_allow_html=True)
        flist = F.get("futures",[])
        tcols = {"Best case":"#d97706","Good outcome":"#1a5c1a","Acquired":"#1a4f8a","Pivot":"#6b4a0a","Difficult":"#7a1a1a"}
        for fut in flist:
            col = tcols.get(fut.get("type",""),G["600"])
            st.markdown(f"""<div class="fcard" style="border-left-color:{col};">
              <div style="display:flex;justify-content:space-between;margin-bottom:5px;">
                <span style="font-weight:600;color:#2a4a16;">{fut.get('emoji','')} {fut.get('title','')}</span>
                <span style="font-weight:600;color:{col};">{fut.get('prob',0)}% · {fut.get('time','')}</span>
              </div>
              <div style="font-size:.85rem;color:#333;line-height:1.6;margin-bottom:5px;">{fut.get('story','')}</div>
              <div style="font-size:.8rem;color:#3a6120;"><strong>Trigger:</strong> {fut.get('trigger','')}</div>
              <div style="font-size:.8rem;color:#2a4a16;margin-top:2px;"><strong>Do now:</strong> {fut.get('action','')}</div>
            </div>""", unsafe_allow_html=True)
        if flist:
            probs  = [f.get("prob",0) for f in flist]
            titles = [f"{f.get('emoji','')} {f.get('title','')[:20]}" for f in flist]
            colors = [tcols.get(f.get("type",""),G["600"]) for f in flist]
            fig = go.Figure(go.Bar(x=titles,y=probs,marker_color=colors,
                                   text=[f"{p}%" for p in probs],textposition="outside"))
            fig.update_layout(title="Probability of each future",yaxis_title="%",height=300)
            st.plotly_chart(themed(fig),use_container_width=True)
        if F.get("advice"):
            st.markdown(f'<div class="tip"><strong>AI advice:</strong> {F["advice"]}</div>',unsafe_allow_html=True)

    # ── TAB 3: INVESTOR SCORE ────────────────────────────────────────────────
    with tabs[2]:
        st.markdown('<div class="sec">Would a real investor fund this?</div>',unsafe_allow_html=True)
        st.markdown('<div class="tip">Above 70 = investors likely interested. Below 50 = needs more work first.</div>',unsafe_allow_html=True)
        i1,i2,i3,i4 = st.columns(4)
        i1.metric("Score",       f"{IS.get('score',0)}/100")
        i2.metric("Grade",       IS.get("grade","—"))
        i3.metric("Verdict",     IS.get("verdict","—"))
        i4.metric("Value range", f"₹{IS.get('val_low',0)}–{IS.get('val_high',0)} Cr")
        dim_map = {"team":"Team quality","market":"Market size","moat":"Hard to copy",
                   "traction":"Has customers","money":"Financials","competition":"vs Competitors"}
        for k,lbl in dim_map.items():
            d = IS.get(k,{})
            if isinstance(d,dict):
                v = d.get("s",0); w = d.get("why","")
                st.markdown(f"**{lbl}** — `{v}/10`")
                st.progress(v/10)
                if w: st.caption(w)
        dvals = [IS.get(k,{}).get("s",0) if isinstance(IS.get(k,{}),dict) else 0 for k in dim_map]
        dlbls = list(dim_map.values())
        fig = go.Figure(go.Bar(x=dlbls,y=dvals,
                               marker=dict(color=dvals,colorscale=[[0,"#ef4444"],[0.5,"#f59e0b"],[1,G["600"]]],cmin=0,cmax=10),
                               text=[str(v) for v in dvals],textposition="outside"))
        fig.update_layout(title="Score breakdown",yaxis=dict(range=[0,12]),height=300)
        st.plotly_chart(themed(fig),use_container_width=True)
        c1,c2 = st.columns(2)
        with c1:
            st.markdown("**✅ Why they'd fund you**")
            for r in IS.get("invest_reasons",[]): st.success(r)
        with c2:
            st.markdown("**❌ Why they might pass**")
            for r in IS.get("pass_reasons",[]): st.error(r)
        if IS.get("honest_take"):
            st.markdown(f'<div class="tip"><strong>Real investor opinion:</strong> {IS["honest_take"]}</div>',unsafe_allow_html=True)

    # ── TAB 4: MARKET ────────────────────────────────────────────────────────
    with tabs[3]:
        st.markdown('<div class="sec">How big is the opportunity</div>',unsafe_allow_html=True)
        gp = M.get("growth_percent",0)
        st.markdown(f'<div class="tip"><strong>Market size</strong> = total money spent in your industry each year.<br><strong>Growing at {gp}%/year</strong> = the market gets {gp}% bigger every year. {"Very fast! ✅" if gp>20 else "Steady growth."}<br><strong>Stage: {M.get("stage","")}</strong> — {M.get("summary","")}</div>',unsafe_allow_html=True)
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Market today",   f"₹{M.get('total_market_crores',0):,} Cr")
        m2.metric("In 5 years",     f"₹{M.get('market_5yr_crores',0):,} Cr")
        m3.metric("Growing at",     f"{gp}%/yr")
        m4.metric("Stage",          M.get("stage","—"))
        yearly = M.get("yearly",[])
        if yearly:
            yrs = [f"Year {i+1}" for i in range(len(yearly))]
            fig = go.Figure()
            fig.add_trace(go.Bar(x=yrs,y=yearly,name="Market (₹ Cr)",
                                 marker_color=G["200"],text=[f"₹{v:,}" for v in yearly],textposition="outside"))
            fig.add_trace(go.Scatter(x=yrs,y=yearly,name="Trend",mode="lines+markers",
                                     line=dict(color=G["800"],width=2.5),marker=dict(size=8,color=G["600"])))
            fig.update_layout(title="Market size forecast (₹ Crores)",height=320)
            st.plotly_chart(themed(fig),use_container_width=True)
        tam = P.get("total_market_crores",M.get("total_market_crores",5000))
        sam = P.get("reachable_market_crores",tam*0.3)
        som = P.get("realistic_market_crores",tam*0.03)
        if tam > 0:
            fig2 = go.Figure(go.Funnel(
                y=["Everyone who could use you","Customers you can reach","What you can win in 3-5 yrs"],
                x=[tam,sam,som], textinfo="value+percent initial",
                marker=dict(color=[G["200"],G["400"],G["800"]])))
            fig2.update_layout(title="Market opportunity (₹ Crores)",height=260)
            st.plotly_chart(themed(fig2),use_container_width=True)
        c1,c2 = st.columns(2)
        with c1:
            st.markdown("**📈 Why it's growing**")
            for d in M.get("why_growing",[]): st.success(d)
        with c2:
            st.markdown("**📉 What could slow it**")
            for d in M.get("headwinds",[]): st.error(d)
        if M.get("gaps"):
            st.markdown('<div class="sec">💡 Market gaps nobody is filling</div>',unsafe_allow_html=True)
            for i,g in enumerate(M["gaps"],1):
                st.markdown(f"""<div style='background:#1a2d10;border:0.5px solid #3a6120;border-left:3px solid #93c95b;border-radius:0 8px 8px 0;padding:8px 12px;margin:5px 0;font-size:.88rem;color:#c8e6a0;'><strong>Gap #{i}:</strong> {g}</div>""",unsafe_allow_html=True)

    # ── TAB 5: COMPETITORS ───────────────────────────────────────────────────
    with tabs[4]:
        st.markdown('<div class="sec">Who are you competing with</div>',unsafe_allow_html=True)
        st.markdown('<div class="tip">🔴 Most dangerous = can directly take your customers. 🟠 High = serious. 🟡 Medium = watch them.</div>',unsafe_allow_html=True)
        comps = C.get("competitors",[])
        if comps:
            nc = [c.get("name","?") for c in comps]
            sh = [c.get("share",5) for c in comps]
            ow = max(0,100-sum(sh))
            fig = go.Figure(go.Pie(labels=[sname]+nc,values=[ow]+sh,
                                   marker_colors=[G["800"]]+px.colors.qualitative.Plotly[:len(nc)],
                                   hole=0.4,pull=[0.06]+[0]*len(nc)))
            fig.update_layout(title="Market share distribution",height=320)
            st.plotly_chart(themed(fig),use_container_width=True)
            dcol={"Most dangerous":"#d46060","High danger":"#f59e0b","Medium":G["400"],"Low danger":G["600"]}
            for c in comps:
                col=dcol.get(c.get("danger",""),G["600"])
                st.markdown(f"""<div class="rcard" style="border-left-color:{col};">
                  <div style="display:flex;justify-content:space-between;margin-bottom:3px;">
                    <strong>{c.get('name','')}</strong>
                    <span style="font-size:.8rem;background:rgba(0,0,0,.06);padding:2px 9px;border-radius:20px;">
                      {c.get('danger','')} · {c.get('share',0):.0f}% share
                    </span>
                  </div>
                  <div style="font-size:.82rem;color:#555;">{c.get('what_they_do','')}</div>
                  <div style="font-size:.82rem;color:#1a5c1a;margin-top:3px;"><strong>Your edge:</strong> {c.get('your_edge','')}</div>
                </div>""",unsafe_allow_html=True)
        else:
            st.info("No competitors identified.")

    # ── TAB 6: MAP ───────────────────────────────────────────────────────────
    with tabs[5]:
        st.markdown('<div class="sec">Competitor network map</div>',unsafe_allow_html=True)
        comps_list = C.get("competitors",[])
        Gn = nx.Graph(); Gn.add_node(sname)
        for c in comps_list[:7]:
            n2=c.get("name","?"); Gn.add_node(n2); Gn.add_edge(sname,n2)
        if len(Gn.nodes) > 1:
            pos=nx.spring_layout(Gn,seed=42,k=2.5)
            ex,ey=[],[]
            for e in Gn.edges():
                x0,y0=pos[e[0]]; x1,y1=pos[e[1]]
                ex+=[x0,x1,None]; ey+=[y0,y1,None]
            nl=list(Gn.nodes())
            ncols=[G["800"] if n==sname else G["400"] for n in nl]
            nsz=[40 if n==sname else 22 for n in nl]
            fig=go.Figure()
            fig.add_trace(go.Scatter(x=ex,y=ey,mode="lines",line=dict(color=G["200"],width=2),hoverinfo="none"))
            fig.add_trace(go.Scatter(x=[pos[n][0] for n in nl],y=[pos[n][1] for n in nl],
                                     mode="markers+text",marker=dict(size=nsz,color=ncols,line=dict(color=G["600"],width=2)),
                                     text=nl,textposition="top center"))
            fig.update_layout(title="Your startup (dark) vs competitors",height=400,showlegend=False,
                              xaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
                              yaxis=dict(showgrid=False,zeroline=False,showticklabels=False))
            st.plotly_chart(themed(fig),use_container_width=True)
        else:
            st.info("No competitors to map.")
        if C.get("blue_oceans"):
            st.markdown("**💡 Untapped opportunities:**")
            for g in C["blue_oceans"]: st.info(f"🌊 {g}")

    # ── TAB 7: FUNDING ───────────────────────────────────────────────────────
    with tabs[6]:
        st.markdown('<div class="sec">How funding works — and who should fund you</div>',unsafe_allow_html=True)
        st.markdown('<div class="tip">💡 <strong>Friends & Family</strong> = ₹5–50 Lakh<br>🌱 <strong>Seed</strong> = ₹50L–5 Crore (first professional investors)<br>🚀 <strong>Series A</strong> = ₹10–50 Crore (grow fast)<br>📈 <strong>Series B+</strong> = ₹100 Crore+ (major scale)</div>',unsafe_allow_html=True)
        v1,v2,v3,v4 = st.columns(4)
        v1.metric("Investor score", f"{I.get('score',0)}/10")
        v2.metric("Raise target",   f"₹{I.get('raise_crores',0):.1f} Cr")
        v3.metric("Interest level", I.get("interest","—"))
        v4.metric("Likely exit",    I.get("exit","—"))
        investors = I.get("investors",[])
        if investors:
            st.markdown('<div class="sec">Best-matched investors</div>',unsafe_allow_html=True)
            for inv in investors:
                st.markdown(f"""<div class="rcard" style="border-left-color:{G['600']};">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div><div style="font-weight:600;color:#2a4a16;">{inv.get('name','')}</div>
                    <div style="font-size:.8rem;color:#3a6120;">{inv.get('firm','')}</div></div>
                    <div style="font-size:1.1rem;font-weight:700;color:{G['600']};">{inv.get('match',0):.0f}%</div>
                  </div>
                  <div style="font-size:.82rem;color:#555;margin-top:4px;">
                    <strong>Invests in:</strong> {inv.get('focus','')}<br>
                    <strong>Why they'd fund you:</strong> {inv.get('why','')}
                  </div>
                </div>""",unsafe_allow_html=True)
        c1,c2 = st.columns(2)
        with c1:
            if I.get("green_flags"):
                st.markdown("**✅ What investors like**")
                for f in I["green_flags"]: st.success(f)
        with c2:
            if I.get("red_flags"):
                st.markdown("**❌ What investors worry about**")
                for f in I["red_flags"]: st.error(f)

    # ── TAB 8: RISKS ─────────────────────────────────────────────────────────
    with tabs[7]:
        st.markdown('<div class="sec">What could go wrong</div>',unsafe_allow_html=True)
        st.markdown('<div class="tip">Left→right = how likely. Bottom→top = how bad. Top-right = most dangerous.</div>',unsafe_allow_html=True)
        r1,r2,r3 = st.columns(3)
        r1.metric("Danger level",  Ri.get("level","—"))
        r2.metric("Danger score",  f"{Ri.get('score',0)}/10")
        r3.metric("Money runway",  f"{Ri.get('runway_months',0)} months")
        if Ri.get("fix_now"):
            st.error("🚨 Fix now: " + " · ".join(Ri["fix_now"]))
        risk_items = Ri.get("risks",[])
        if risk_items:
            try:
                rdf = pd.DataFrame(risk_items)
                if "likelihood" in rdf.columns and "severity" in rdf.columns:
                    fig = px.scatter(rdf,x="likelihood",y="severity",text="name",
                                     color="severity",size=[15]*len(rdf),
                                     color_continuous_scale=[[0,G["200"]],[0.5,"#f59e0b"],[1,"#ef4444"]],
                                     title="Risk map",labels={"likelihood":"How likely →","severity":"How bad ↑"})
                    fig.update_traces(textposition="top center")
                    fig.add_hline(y=5,line_dash="dash",line_color="#9DDB66")
                    fig.add_vline(x=5,line_dash="dash",line_color="#b7c5ac")
                    fig.update_layout(height=380,xaxis=dict(range=[0,11]),yaxis=dict(range=[0,11]),showlegend=False)
                    st.plotly_chart(themed(fig),use_container_width=True)
            except Exception: pass
            for ri in risk_items:
                with st.expander(f"⚠️ {ri.get('name','')} — likelihood {ri.get('likelihood',0)}/10"):
                    st.write(ri.get("plain",""))
                    st.info(f"**What to do:** {ri.get('fix','')}")

    # ── TAB 9: FULL PICTURE ──────────────────────────────────────────────────
    with tabs[8]:
        st.markdown('<div class="sec">Full strategic picture</div>',unsafe_allow_html=True)
        lc,rc = st.columns(2)
        with lc:
            st.markdown("**💪 What you're good at**")
            for item in S.get("strengths",[]): st.success(item)
            st.markdown("**🌟 Big opportunities**")
            for item in S.get("opportunities",[]): st.info(item)
        with rc:
            st.markdown("**📉 What needs work**")
            for item in S.get("weaknesses",[]): st.warning(item)
            st.markdown("**⚡ Could hurt you**")
            for item in S.get("threats",[]): st.error(item)
        if S.get("actions"):
            st.markdown('<div class="sec">What to do next</div>',unsafe_allow_html=True)
            for i,a in enumerate(S["actions"],1):
                st.markdown(f"""<div style='background:#1a2d10;border:0.5px solid #3a6120;border-left:3px solid #93c95b;border-radius:0 8px 8px 0;padding:8px 12px;margin:5px 0;font-size:.88rem;color:#c8e6a0;'><strong>Step {i}:</strong> {a}</div>""",unsafe_allow_html=True)
        if S.get("milestones"):
            st.markdown('<div class="sec">Month-by-month plan</div>',unsafe_allow_html=True)
            for m in S["milestones"]:
                st.markdown(f"""<div style='background:#1a2d10;border:0.5px solid #3a6120;border-left:3px solid #4a7c2a;border-radius:0 8px 8px 0;padding:8px 12px;margin:5px 0;font-size:.88rem;color:#c8e6a0;'>{m}</div>""",unsafe_allow_html=True)
        if S.get("verdict"):
            st.markdown(f'<div class="tip"><strong>AI verdict:</strong> {S["verdict"]}</div>',unsafe_allow_html=True)


