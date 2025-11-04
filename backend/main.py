from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from groq import Groq
import os
from dotenv import load_dotenv
import re
import json

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Content Calendar & Performance Analyzer")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq client
api_key = os.getenv("GROQ_API_KEY")
print(f"✅ GROQ_API_KEY loaded: {bool(api_key)}")

client = Groq(api_key=api_key)


class ContentCalendarRequest(BaseModel):
    content_goal: str
    target_audience: str
    platform: str  # Instagram, LinkedIn, TikTok, Blog, Twitter, YouTube
    niche: str
    posting_frequency: str  # Daily, 3x per week, Weekly
    tone: str = "Professional"  # Professional, Casual, Funny, Inspirational


class ContentCalendarResponse(BaseModel):
    calendar: str
    posting_schedule: list[str]
    content_themes: list[str]
    hashtag_suggestions: str
    engagement_tips: list[str]


class PerformanceAnalyzerRequest(BaseModel):
    platform: str
    content_type: str
    target_audience: str
    posting_time: str
    content_description: str


class PerformanceAnalyzerResponse(BaseModel):
    performance_prediction: str
    engagement_score: int
    reach_potential: str
    best_posting_times: list[str]
    optimization_tips: list[str]
    hashtag_strategy: str
    audience_insights: str

# ==================== LOGIN ROUTES (NEW) ====================

@app.get("/", response_class=HTMLResponse)
async def serve_login():
    """Serve login page"""
    try:
        with open("../frontend/login.html", "r", encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>❌ login.html not found</h1>")


@app.get("/app", response_class=HTMLResponse)
async def serve_tool():
    """Serve the tool page after login"""
    try:
        with open("../frontend/index.html", "r", encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>❌ index.html not found</h1>")

# ============================================================

@app.post("/api/generate-calendar", response_model=ContentCalendarResponse)
async def generate_content_calendar(request: ContentCalendarRequest):
    """Generate 30-day content calendar for social media"""
    
    if not request.content_goal.strip():
        raise HTTPException(status_code=400, detail="Content goal cannot be empty")
    
    prompt = f"""You are an expert content strategist and social media marketer. Generate a comprehensive 30-day content calendar.

CONTENT GOAL: {request.content_goal}
TARGET AUDIENCE: {request.target_audience}
PLATFORM: {request.platform}
NICHE: {request.niche}
POSTING FREQUENCY: {request.posting_frequency}
TONE: {request.tone}

Generate the following:

## 📅 30-Day Content Calendar
[Provide day-by-day breakdown with:
- Date
- Content theme/topic
- Post copy (2-3 sentences)
- Hashtags (3-5 relevant ones)
- Best posting time
- Content type (image, video, carousel, text, link)
- Call-to-action]

Format as a table or list, one entry per day for all 30 days.

## 🎨 Content Themes
[List 5-7 major content themes that repeat throughout the month]

## #️⃣ Hashtag Strategy
[Provide 30-40 relevant hashtags organized by:
- Trending (6-8)
- Niche-specific (8-10)
- Community (8-10)
- Branded (2-3)]

## 💡 Engagement & Growth Tips
[Provide 5-7 specific, actionable tips to boost engagement for this platform]

## ⏰ Optimal Posting Schedule
[Recommend best days and times to post for maximum reach]

Provide detailed, actionable content that's ready to use."""

    try:
        print(f"\n{'='*60}")
        print(f"📅 CONTENT CALENDAR GENERATION")
        print(f"{'='*60}")
        print(f"Platform: {request.platform}")
        print(f"Niche: {request.niche}")
        print(f"Calling Groq API...")
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert content strategist with 10+ years in social media marketing. Create engaging, high-performing content calendars with specific, actionable posts."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=3500,
            top_p=0.9
        )
        
        response_text = chat_completion.choices[0].message.content
        print(f"✅ Content calendar generated!")
        print(f"{'='*60}\n")
        
        # Parse sections
        calendar = response_text
        themes = []
        hashtags = ""
        tips = []
        schedule = []
        
        # Extract content themes
        themes_match = re.search(r'## 🎨 Content Themes\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if themes_match:
            themes_text = themes_match.group(1)
            theme_items = re.findall(r'[-•*]?\s*(.*?)(?:\n|$)', themes_text)
            themes = [t.strip() for t in theme_items if t.strip() and len(t.strip()) > 5][:7]
        
        # Extract hashtag strategy
        hashtag_match = re.search(r'## #️⃣ Hashtag Strategy\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if hashtag_match:
            hashtags = hashtag_match.group(1).strip()
        
        # Extract engagement tips
        tips_match = re.search(r'## 💡 Engagement.*?Tips\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if tips_match:
            tips_text = tips_match.group(1)
            tip_items = re.findall(r'[-•*]?\s*(.*?)(?:\n|$)', tips_text)
            tips = [t.strip() for t in tip_items if t.strip()][:7]
        
        # Extract posting schedule
        schedule_match = re.search(r'## ⏰ Optimal Posting Schedule\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if schedule_match:
            schedule_text = schedule_match.group(1)
            schedule_items = re.findall(r'[-•*]?\s*(.*?)(?:\n|$)', schedule_text)
            schedule = [s.strip() for s in schedule_items if s.strip()][:5]
        
        return ContentCalendarResponse(
            calendar=calendar,
            posting_schedule=schedule if schedule else ["Monday-Friday 9 AM", "Wednesday-Saturday 6 PM"],
            content_themes=themes if themes else ["Educational", "Promotional", "Community", "Behind-the-scenes"],
            hashtag_suggestions=hashtags if hashtags else "Hashtags will be provided",
            engagement_tips=tips if tips else ["Post consistently", "Engage with comments", "Use trending sounds", "Create series content"]
        )
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        print(f"{'='*60}\n")
        raise HTTPException(status_code=500, detail=f"Error generating calendar: {str(e)}")


@app.post("/api/analyze-performance", response_model=PerformanceAnalyzerResponse)
async def analyze_performance(request: PerformanceAnalyzerRequest):
    """Analyze content performance and provide optimization tips"""
    
    if not request.content_description.strip():
        raise HTTPException(status_code=400, detail="Content description cannot be empty")
    
    prompt = f"""You are an expert social media analytics specialist. Analyze this content and predict its performance.

PLATFORM: {request.platform}
CONTENT TYPE: {request.content_type}
TARGET AUDIENCE: {request.target_audience}
POSTING TIME: {request.posting_time}
CONTENT DESCRIPTION: {request.content_description}

Analyze and provide:

## 📊 Performance Prediction
[Predict how well this content will perform on {request.platform}. Be specific with engagement rates, reach predictions, etc.]

## ⭐ Engagement Score
[Rate 0-100 how engaging this content is]
Format: ENGAGEMENT_SCORE: [number]

## 🎯 Reach Potential
[Estimate reach potential: Low/Medium/High/Very High with explanation]

## ⏰ Best Posting Times
[Provide 3-5 optimal times to post this content]

## 🔧 Optimization Tips
[Provide 5-7 specific improvements to boost performance]

## #️⃣ Hashtag Strategy
[Recommend specific hashtags to maximize reach for this content]

## 👥 Audience Insights
[Provide insights about who will engage with this content and why]

Be data-driven, specific, and actionable."""

    try:
        print(f"\n{'='*60}")
        print(f"📊 PERFORMANCE ANALYSIS")
        print(f"{'='*60}")
        print(f"Platform: {request.platform}")
        print(f"Content Type: {request.content_type}")
        print(f"Calling Groq API...")
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert social media analyst with proven track record in predicting viral content. Provide data-driven insights and actionable recommendations."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=2500,
            top_p=0.9
        )
        
        response_text = chat_completion.choices[0].message.content
        print(f"✅ Performance analysis completed!")
        print(f"{'='*60}\n")
        
        # Parse response
        prediction = ""
        engagement_score = 75
        reach_potential = "High"
        posting_times = []
        tips = []
        hashtag_strategy = ""
        insights = ""
        
        # Extract prediction
        pred_match = re.search(r'## 📊 Performance Prediction\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if pred_match:
            prediction = pred_match.group(1).strip()
        
        # Extract engagement score
        score_match = re.search(r'ENGAGEMENT_SCORE:\s*(\d+)', response_text)
        if score_match:
            engagement_score = int(score_match.group(1))
        
        # Extract reach potential
        reach_match = re.search(r'## 🎯 Reach Potential\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if reach_match:
            reach_text = reach_match.group(1).strip()
            if "Very High" in reach_text:
                reach_potential = "Very High"
            elif "High" in reach_text:
                reach_potential = "High"
            elif "Medium" in reach_text:
                reach_potential = "Medium"
            else:
                reach_potential = "Low"
        
        # Extract posting times
        times_match = re.search(r'## ⏰ Best Posting Times\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if times_match:
            times_text = times_match.group(1)
            time_items = re.findall(r'[-•*]?\s*(.*?)(?:\n|$)', times_text)
            posting_times = [t.strip() for t in time_items if t.strip()][:5]
        
        # Extract tips
        tips_match = re.search(r'## 🔧 Optimization Tips\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if tips_match:
            tips_text = tips_match.group(1)
            tip_items = re.findall(r'[-•*]?\s*(.*?)(?:\n|$)', tips_text)
            tips = [t.strip() for t in tip_items if t.strip()][:7]
        
        # Extract hashtag strategy
        hashtag_match = re.search(r'## #️⃣ Hashtag Strategy\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if hashtag_match:
            hashtag_strategy = hashtag_match.group(1).strip()
        
        # Extract insights
        insights_match = re.search(r'## 👥 Audience Insights\n(.*?)(?=##|\Z)', response_text, re.DOTALL)
        if insights_match:
            insights = insights_match.group(1).strip()
        
        return PerformanceAnalyzerResponse(
            performance_prediction=prediction if prediction else "Your content has strong potential for engagement",
            engagement_score=min(100, max(0, engagement_score)),
            reach_potential=reach_potential,
            best_posting_times=posting_times if posting_times else ["9 AM", "12 PM", "6 PM"],
            optimization_tips=tips if tips else ["Add stronger call-to-action", "Use trending format", "Include relevant hashtags"],
            hashtag_strategy=hashtag_strategy if hashtag_strategy else "#recommendations",
            audience_insights=insights if insights else "Your content appeals to your target demographic"
        )
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        print(f"{'='*60}\n")
        raise HTTPException(status_code=500, detail=f"Error analyzing performance: {str(e)}")


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the frontend HTML"""
    try:
        with open("../frontend/index.html", "r", encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Frontend not found. Please check frontend/index.html</h1>")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "api_key_set": bool(os.getenv("GROQ_API_KEY"))}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8003)
