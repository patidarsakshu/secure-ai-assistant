import os, re, json, requests
from dotenv import load_dotenv
from database import get_schema
from tools import call_tool

load_dotenv()
HF_TOKEN = os.getenv("HF_API_TOKEN","")
MODEL_ID  = os.getenv("MODEL_ID","google/flan-t5-large")
HF_URL    = f"https://api-inference.huggingface.co/models/{MODEL_ID}"
HEADERS   = {"Authorization":f"Bearer {HF_TOKEN}","Content-Type":"application/json"}

def plan_tools(question: str):
    q = question.lower()
    plans = []
    if any(w in q for w in ["best","top","perform","2025","2024"]):
        year = 2025 if "2025" in q else (2024 if "2024" in q else None)
        p = {"limit":5}
        if year: p["year"] = year
        plans.append({"tool":"top_movies","params":p})
    if any(w in q for w in ["genre","comedy","sci-fi","drama","action","weak"]):
        plans.append({"tool":"genre_performance","params":{}})
        kw = next((w for w in ["comedy","drama","sci-fi","action"] if w in q),"genre")
        plans.append({"tool":"search_documents","params":{"keyword":kw}})
    if any(w in q for w in ["city","region","engagement","mumbai","delhi","strongest"]):
        plans.append({"tool":"city_engagement","params":{}})
    if "compare" in q or " vs " in q:
        plans.append({"tool":"compare_movies","params":{"title_a":"Dark Orbit","title_b":"Last Kingdom"}})
    if any(w in q for w in ["trending","viral","stellar","why"]):
        plans.append({"tool":"search_documents","params":{"keyword":"stellar run"}})
        plans.append({"tool":"top_movies","params":{"limit":5}})
    if any(w in q for w in ["leadership","recommend","strategy","quarter"]):
        plans.append({"tool":"search_documents","params":{"keyword":"recommend"}})
        plans.append({"tool":"genre_performance","params":{}})
    if not plans:
        plans.append({"tool":"top_movies","params":{"limit":5}})
        plans.append({"tool":"search_documents","params":{"keyword":question.split()[0]}})
    # deduplicate
    seen, unique = set(), []
    for p in plans:
        k = p["tool"]
        if k not in seen:
            seen.add(k)
            unique.append(p)
    return unique

def call_hf(prompt: str, max_tokens=400):
    try:
        short_prompt = prompt[-1000:]
        resp = requests.post(HF_URL, headers=HEADERS,
            json={"inputs": short_prompt,
                  "parameters": {"max_new_tokens": 200, "temperature": 0.3}},
            timeout=90)
        resp.raise_for_status()
        raw = resp.json()
        if isinstance(raw, list) and raw:
            return raw[0].get("generated_text","").strip()
    except Exception as e:
        print(f"⚠️  HF error: {e}")
    return ""

def synthesize_answer(question: str, tool_results: list):
    lines = []
    q = question.lower()

    # Collect all data
    all_rows = []
    doc_matches = []
    sources_used = []
    for r in tool_results:
        src = r.get("source", "")
        if src:
            sources_used.append(src)
        rows = r.get("rows") or []
        all_rows.extend(rows)
        for m in (r.get("matches") or []):
            doc_matches.append(m)

    # Smart answer generation based on question type
    if any(w in q for w in ["best", "top", "perform"]):
        lines.append(f"Based on our SQL database analysis, here are the top performing titles:\n")
        for i, row in enumerate(all_rows[:5], 1):
            title = row.get("title", row.get("genre", ""))
            views = row.get("total_views", row.get("avg_engagement", ""))
            rating = row.get("rating", row.get("avg_rating", ""))
            if title:
                detail = f"{int(views):,} views" if views and str(views).replace(".","").isdigit() else ""
                rat = f", rating {rating}" if rating else ""
                lines.append(f"  {i}. **{title}** — {detail}{rat}")

    elif any(w in q for w in ["genre", "comedy", "sci-fi", "drama"]):
        lines.append("Genre performance breakdown from our database:\n")
        for row in all_rows[:6]:
            genre = row.get("genre","")
            views = row.get("total_views","")
            rating = row.get("avg_rating","")
            if genre:
                lines.append(f"  • **{genre}**: {int(views):,} total views, avg rating {rating}" if views else f"  • {genre}")

    elif any(w in q for w in ["city", "region", "engagement"]):
        lines.append("City engagement scores from regional performance data:\n")
        for row in all_rows[:8]:
            city = row.get("city","")
            eng = row.get("avg_engagement","")
            views = row.get("total_views","")
            if city:
                lines.append(f"  • **{city}**: engagement score {eng}" + (f", {int(views):,} views" if views else ""))

    elif "compare" in q or " vs " in q:
        lines.append("Comparison based on database records:\n")
        for row in all_rows[:4]:
            title = row.get("title","")
            views = row.get("total_views","")
            rating = row.get("rating","")
            spend = row.get("total_marketing_spend","")
            if title:
                lines.append(f"  • **{title}**: {int(views):,} views, rating {rating}, marketing spend ${int(spend):,}" if spend else f"  • {title}: {views} views")

    else:
        lines.append(f"Analysis for: {question}\n")
        for row in all_rows[:5]:
            lines.append("  • " + ", ".join(f"{k}: {v}" for k,v in list(row.items())[:4]))

    # Add document insights
    if doc_matches:
        lines.append("\n📄 From internal PDF reports:")
        for m in doc_matches[:2]:
            lines.append(f"  [{m.get('document','')}]")
            for s in m.get("snippets",[])[:2]:
                lines.append(f"  → {s}")

    lines.append(f"\nSources used: {', '.join(set(sources_used))}")
    return "\n".join(lines)

def answer_question(question: str):
    tool_calls   = plan_tools(question)
    tool_results = []
    trace        = []
    for call in tool_calls:
        result = call_tool(call["tool"], call.get("params",{}))
        tool_results.append(result)
        trace.append({"tool":call["tool"],"params":call.get("params",{}),"success":result.get("success",True)})
    answer = synthesize_answer(question, tool_results)
    return {
        "answer":      answer,
        "trace":       trace,
        "sources":     list({r.get("source","") for r in tool_results}),
        "raw_results": tool_results,
    }
