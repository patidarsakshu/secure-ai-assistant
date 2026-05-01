import csv, os, random
from datetime import datetime, timedelta

random.seed(42)

MOVIES = [
    ("Stellar Run","Sci-Fi",2024),("Dark Orbit","Sci-Fi",2024),
    ("Last Kingdom","Drama",2024),("Neon Laugh","Comedy",2024),
    ("Iron Verdict","Action",2025),("Blue Horizon","Drama",2025),
    ("Ghost Circuit","Thriller",2025),("Laugh Factory","Comedy",2025),
    ("Solar Divide","Sci-Fi",2025),("The Last Petal","Romance",2025),
]
CITIES=["Mumbai","Delhi","Bangalore","Hyderabad","Chennai","Kolkata","Pune","Ahmedabad"]
DEVICES=["Mobile","Desktop","Tablet","Smart TV"]
PLATFORMS=["Instagram","YouTube","Google","Direct","Twitter"]
GENDERS=["Male","Female","Non-binary"]
DATA_DIR="data"
PDF_DIR="pdfs"
os.makedirs(DATA_DIR,exist_ok=True)
os.makedirs(PDF_DIR,exist_ok=True)

def rand_date(days=365):
    base=datetime.now()-timedelta(days=days)
    return (base+timedelta(days=random.randint(0,days))).strftime("%Y-%m-%d")

# movies.csv
with open(f"{DATA_DIR}/movies.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["movie_id","title","genre","release_year","budget_usd","rating","total_views"])
    for i,(title,genre,year) in enumerate(MOVIES,1):
        w.writerow([i,title,genre,year,random.randint(1000000,50000000),round(random.uniform(5.5,9.5),1),random.randint(50000,5000000)])

# viewers.csv
with open(f"{DATA_DIR}/viewers.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["viewer_id","age","gender","city","subscription_type","joined_date"])
    for i in range(1,501):
        w.writerow([i,random.randint(18,65),random.choice(GENDERS),random.choice(CITIES),random.choice(["Free","Basic","Premium"]),rand_date(730)])

# watch_activity.csv
with open(f"{DATA_DIR}/watch_activity.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["activity_id","viewer_id","movie_id","watch_date","watch_duration_mins","completed","device"])
    for i in range(1,2001):
        w.writerow([i,random.randint(1,500),random.randint(1,10),rand_date(365),random.randint(10,150),random.choice([True,False]),random.choice(DEVICES)])

# reviews.csv
TEXTS=["Absolutely loved it!","Average experience.","Could be better.","Masterpiece!","Not my genre but decent.","Great visuals.","Terrible plot.","Recommended to all friends.","Slow start but good ending.","Outstanding cast."]
with open(f"{DATA_DIR}/reviews.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["review_id","viewer_id","movie_id","stars","review_text","review_date"])
    for i in range(1,801):
        w.writerow([i,random.randint(1,500),random.randint(1,10),random.randint(1,5),random.choice(TEXTS),rand_date(365)])

# marketing_spend.csv
with open(f"{DATA_DIR}/marketing_spend.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["spend_id","movie_id","platform","spend_usd","impressions","clicks","conversions","month"])
    sid=1
    for mid in range(1,11):
        for month in range(1,13):
            for platform in random.sample(PLATFORMS,3):
                spend=random.randint(1000,50000)
                imp=spend*random.randint(10,50)
                clicks=int(imp*random.uniform(0.01,0.1))
                w.writerow([sid,mid,platform,spend,imp,clicks,int(clicks*random.uniform(0.05,0.3)),f"2025-{month:02d}"])
                sid+=1

# regional_performance.csv
with open(f"{DATA_DIR}/regional_performance.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["record_id","city","movie_id","total_views","avg_rating","engagement_score","month"])
    rid=1
    for city in CITIES:
        for mid in range(1,11):
            for month in range(1,13):
                w.writerow([rid,city,mid,random.randint(500,50000),round(random.uniform(3.0,5.0),2),round(random.uniform(0.3,1.0),2),f"2025-{month:02d}"])
                rid+=1

# PDF text reports
reports = {
    "quarterly_executive_report.txt": """QUARTERLY EXECUTIVE REPORT — Q1 2025
StreamVision Entertainment

HIGHLIGHTS
- Total platform views reached 12.4 million in Q1 2025, up 18% YoY.
- Stellar Run became our fastest-growing title driven by social media virality.
- Sci-Fi genre grew 34% quarter-over-quarter. Comedy declined 12%.
- Premium subscriptions rose to 38% of total user base.

TOP PERFORMERS
1. Stellar Run — 4.2M views, avg rating 9.1
2. Iron Verdict — 3.1M views, avg rating 8.4
3. Blue Horizon — 2.8M views, avg rating 8.7

CHALLENGES
- Comedy titles underperforming vs budget. Suggest creative refresh.
- Dark Orbit had strong launch but drop-off after week 2.

RECOMMENDATIONS
- Double down on Sci-Fi and Drama for Q3.
- Invest in comedy writers and A/B test new campaign angles.
- Expand to Tier-2 cities: Pune and Ahmedabad show growing demand.""",

    "campaign_performance_summary.txt": """CAMPAIGN PERFORMANCE SUMMARY — 2025
StreamVision Entertainment Marketing Team

PLATFORM BREAKDOWN
Instagram: Highest CTR at 8.2%. Best for Drama and Romance titles.
YouTube: Best conversion rate 22%. Ideal for Sci-Fi trailers.
Google Ads: Highest impressions but lowest CTR 1.1%. Broad reach.
Twitter: Good for launch buzz. Lower sustained engagement.

TITLE-SPECIFIC INSIGHTS
Stellar Run: YouTube campaign drove 60% of opening-week views. Instagram reel went viral with 3.2M organic shares.
Dark Orbit: High spend 420K but conversions below benchmark. Recommend cutting Google spend shift to YouTube retargeting.
Laugh Factory Comedy: Lowest ROI across all platforms. Creative assets tested poorly in focus groups.

BUDGET RECOMMENDATION
- Increase YouTube allocation by 20% for Q2.
- Reduce Google broad-match spend by 15%.
- Pilot influencer campaigns for Romance genre.""",

    "audience_behavior_report.txt": """AUDIENCE BEHAVIOR REPORT — 2025
StreamVision Analytics Division

DEMOGRAPHICS
18-24 age group: 31% of views highest on Mobile.
25-34 age group: 28% of views highest completion rates.
35-44 age group: 22% of views prefer Desktop.
45+ age group: 19% of views highest Smart TV usage.

ENGAGEMENT PATTERNS
Peak watch hours: 8 PM to 11 PM IST.
Weekend views 2.3x higher than weekdays.
Average session duration: 72 minutes.
Completion rate: 61% overall. Sci-Fi 74%. Comedy 48%.

CITY-WISE ENGAGEMENT
Mumbai: Highest engagement score 0.91. Strong Drama preference.
Delhi: High volume moderate engagement 0.78. Sci-Fi dominant.
Bangalore: Tech-savvy audience. Highest Premium subscription rate.
Hyderabad: Fast-growing market. 40% YoY increase in new signups.

CHURN INSIGHTS
23% of Free users churn within 30 days.
Comedy non-completions correlated with churn spike.
Recommendation engine improvements reduced churn by 8% in February."""
}

for fname, content in reports.items():
    with open(f"{PDF_DIR}/{fname}", "w") as f:
        f.write(content)

print("✅ All data generated!")
