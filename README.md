# 🌿 StartupIQ AI

**StartupIQ AI** startup advisor powered by 8 specialized Gemini AI agents. Enter your startup details and get a full analysis — market sizing, competitor mapping, investor matching, risk detection, SWOT strategy, AI-generated future scenarios, and an investor scorecard — all in seconds.


##  Features

| Feature | Description |

| 🤖 **8 AI Agents** | Each agent specializes in one domain — profile, market, competitors, investors, risks, SWOT, futures, and investor scoring |
| 📈 **Market Analysis** | Real market size (TAM/SAM/SOM), growth projections, trends, and gaps |
| 🥊 **Competitor Intelligence** | Real competitor names, market share estimates, and your competitive edge |
| 💼 **Investor Matching** | Matched VCs and angel investors with fit scores and reasoning |
| ⚠️ **Risk Radar** | Likelihood vs. severity risk map with specific action items |
| 🧠 **SWOT + Strategy** | Strengths, weaknesses, opportunities, threats, plus a 12-month milestone plan |
| 🔮 **AI Future Stories** | 5 realistic narrative scenarios (Best case → Difficult) with probabilities |
| 📊 **Investor Scorecard** | VC-style grading across 6 dimensions with valuation range |
| ⚔️ **Battle Mode** | Compare your startup vs. a competitor with a gap-closing improvement roadmap |
| 📄 **PDF + JSON Export** | Download your full report as a PDF or raw JSON |



The app opens at `http://localhost:8000`.



## 📦 Requirements

```
streamlit>=1.35.0
plotly>=5.0.0
pandas>=2.0.0
networkx>=3.0
google-genai>=1.0.0
fpdf2>=2.7.0
python-dotenv>=1.0.0
```

Install all at once:

```bash
pip install streamlit plotly pandas networkx google-genai fpdf2 python-dotenv
```

---

## 🗂️ Project Structure

```
startupiq-ai/
├── app.py                  # Main Streamlit application (all 8 agents)
├── .streamlit/
│   └── config.toml         # Dark theme + server configuration
├── .env                    # Your Gemini API key (do NOT commit this)
├── requirements.txt        # Python dependencies
└── README.md
```

---

## 🤖 How It Works

When you click **Analyse My Startup**, 8 agents run in sequence:

```
1. Profile Agent    → Understands your startup and market context
2. Market Agent     → Sizes the total, reachable, and realistic market
3. Competitor Agent → Identifies real competitors and your edge
4. Investor Agent   → Matches real investors and predicts raise amount
5. Risk Agent       → Scores likelihood and severity of key risks
6. SWOT Agent       → Builds strategy and a 12-month action plan
7. Futures Agent    → Writes 5 narrative story-futures with probabilities
8. Score Agent      → Grades your startup like a VC partner would
```

All responses are generated live by **Gemini 1.5 Flash** — no hardcoded data.

---

## ⚔️ Battle Mode

Enter your startup + a competitor in the sidebar and click **Start Battle**. The AI judge:

- Scores both startups across 7 dimensions (0–10)
- Declares a winner with margin (Very close → Landslide)
- Shows exactly where the loser is behind and how to close each gap
- Generates a 12-month improvement roadmap for the losing startup

---

## 🔑 Environment Variables

| Variable | Required | Description |
| `GEMINI_API_KEY` | ✅ Yes | Google Gemini API key (free tier works) |

---



### Agentic AI

| Concept | How It's Used |
|---|---|
| **Multi-Agent Architecture** | 8 independent specialist agents, each owning one domain (market, risk, SWOT, etc.) — mirrors real analyst teams |
| **Agent Orchestration** | `run_all_agents()` coordinates all 8 agents in a sequential pipeline with a live progress tracker |
| **Context Chaining** | Each agent receives the outputs of previous agents as input — e.g. the SWOT agent gets profile + market + competitors + risks before reasoning |
| **Role Prompting** | Every agent is assigned an expert persona: *"You are a VC advisor"*, *"You are a risk analyst"*, *"You are a startup futurist"* |
| **Graceful Fallback** | If the LLM fails or returns bad output, each agent falls back to sensible default data so the app never crashes |

### Generative AI

| Concept | How It's Used |
|---|---|
| **LLM Generation** | Google Gemini 1.5 Flash generates all analysis, stories, scores, and advice — nothing is hardcoded |
| **Prompt Engineering** | Structured prompts include role assignment, startup context injection, and strict output format instructions |
| **Structured Output (JSON Mode)** | Each prompt explicitly instructs the model to return only valid JSON; a `parse_json()` parser extracts and validates it |
| **Temperature Control** | Analytical agents use low temperature (0.3–0.4) for factual accuracy; the futures storytelling agent uses high temperature (0.75) for creative narrative generation |
| **Zero-Shot Prompting** | No examples are given — the model reasons from the startup description alone |


## 🛠️ Tech Stack

### Language & Framework
| Technology | Version | Purpose |
|---|---|---|
| **Python** | 3.11+ | Core language |
| **Streamlit** | ≥ 1.35 | Web UI, sidebar, tabs, interactive components |

### AI / ML
| Technology | Purpose |
|---|---|
| **Google Gemini 1.5 Flash** | LLM powering all 8 agents — free tier, fast, accurate |
| **google-genai SDK** | Official Python client for Gemini API |
| **Custom Multi-Agent Pipeline** | Hand-rolled agent orchestration in pure Python (no LangChain/LangGraph needed) |

### Data & Visualisation
| Technology | Purpose |
|---|---|
| **Plotly** | Radar charts, bar charts, scatter risk maps, market growth curves |
| **Pandas** | Data structuring for risk and competitor tables |
| **NetworkX** | Competitor relationship network graph |



## 🙏 Acknowledgements

- [Streamlit](https://streamlit.io) — App framework
- [Google Gemini](https://deepmind.google/technologies/gemini/) — AI backbone (Gemini 1.5 Flash)
- [Plotly](https://plotly.com) — Interactive charts
- [NetworkX](https://networkx.org) — Competitor network graph
- [fpdf2](https://pyfpdf.github.io/fpdf2/) — PDF generation
