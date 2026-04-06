# 💼 Samvintha AI Labs – Financial Insights System

This project is a personalized **AI-powered financial insights engine** that analyzes user transaction behavior, spending patterns, and behavioral tendencies to generate actionable recommendations using LLMs (via LangGraph + Ollama).

---

## 🧠 Features

- 🔍 **Spending Pattern Analysis**
- 🧭 **Behavioral Psychology Profiling**
- 💡 **AI-generated Insights** tailored to user history
- 📊 **Profile-aware financial suggestions**
- 🤖 **LangGraph Agentic Workflow** with Ollama LLM
- 💾 **Memory Manager** for context-aware financial reasoning
- ✅ Integrated **SQLite-backed transaction DB**

---

## 📁 Folder Structure

```
.
├── agents/
│   ├── ai_agent.py                  # Utilities for prompt creation, user context
│   ├── insights_agent.py           # LangGraph workflow for financial insights
│   ├── recommendation_agent.py     # Personalized recommendations (coming soon)
│   └── profile_builder.py          # Builds user profile from transaction history
│
├── core/
│   ├── memory_manager.py           # Manages long-term & short-term memory
│   ├── location_api.py             # Location enrichment (optional)
│   ├── utils.py                    # Helper functions
│
├── data/
│   └── finai.db                    # SQLite DB for transaction storage
│
├── app.py                          # Streamlit frontend
├── auth.py                         # User authentication & sessions
├── database.py                     # ORM/DB connection helpers
├── view_db.py                      # View and inspect DB contents
├── .env                            # Environment variables (see example below)
├── requirements.txt                # Python dependencies
└── README.md
