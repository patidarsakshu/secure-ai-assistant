import os
from database import run_query, get_schema

PDF_DIR = "documents"

def tool_query_sql(sql: str):
    try:
        rows = run_query(sql)
        return {"source":"SQL Database","success":True,"rows":rows[:50],"row_count":len(rows)}
    except Exception as e:
        return {"source":"SQL Database","success":False,"error":str(e)}

PDF_DIR = "documents"

def tool_search_documents(keyword: str):
    import PyPDF2

    kw = keyword.lower()
    results = []

    if not os.path.exists(PDF_DIR):
        return {"source": "PDF Documents", "success": False, "error": "PDF dir not found"}

    for fname in os.listdir(PDF_DIR):

        if not fname.endswith(".pdf"):
            continue

        try:
            path = os.path.join(PDF_DIR, fname)

            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)

                text = ""
                for page in reader.pages:
                    text += page.extract_text() or ""

            matches = [
                line.strip()
                for line in text.split("\n")
                if kw in line.lower()
            ]

            if matches:
                results.append({
                    "document": fname,
                    "snippets": matches[:3]
                })

        except Exception:
            continue

    return {
        "source": "PDF Documents",
        "success": True,
        "keyword": keyword,
        "rows": results
    }

def tool_get_schema():
    return {"source":"Schema","success":True,"schema":get_schema()}

def tool_top_movies(year=None, limit=5):
    where = f"WHERE release_year={int(year)}" if year else ""
    sql = f"SELECT title,genre,release_year,rating,total_views FROM movies {where} ORDER BY total_views DESC LIMIT {int(limit)}"
    return tool_query_sql(sql)

def tool_genre_performance():
    return tool_query_sql("SELECT genre,COUNT(*) as title_count,SUM(total_views) as total_views,ROUND(AVG(rating),2) as avg_rating FROM movies GROUP BY genre ORDER BY total_views DESC")

def tool_city_engagement(month=None):
    where = f"WHERE month='{month}'" if month else ""
    return tool_query_sql(f"SELECT city,ROUND(AVG(engagement_score),3) as avg_engagement,SUM(total_views) as total_views FROM regional_performance {where} GROUP BY city ORDER BY avg_engagement DESC")

def tool_compare_movies(title_a: str, title_b: str):
    return tool_query_sql(f"""SELECT m.title,m.genre,m.rating,m.total_views,COALESCE(SUM(ms.spend_usd),0) as total_marketing_spend FROM movies m LEFT JOIN marketing_spend ms ON m.movie_id=ms.movie_id WHERE LOWER(m.title) IN (LOWER('{title_a}'),LOWER('{title_b}')) GROUP BY m.movie_id""")

TOOLS = {
    "query_sql": tool_query_sql,
    "search_documents": tool_search_documents,
    "get_schema": tool_get_schema,
    "top_movies": tool_top_movies,
    "genre_performance": tool_genre_performance,
    "city_engagement": tool_city_engagement,
    "compare_movies": tool_compare_movies,
}

def call_tool(name: str, params: dict):
    if name not in TOOLS:
        return {"success":False,"error":f"Unknown tool: {name}"}
    try:
        return TOOLS[name](**params)
    except Exception as e:
        return {"success":False,"error":str(e)}

