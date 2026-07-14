import asyncio
import json
import os
from typing import List, Optional

from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Optional dependencies — graceful fallback if not installed
# ---------------------------------------------------------------------------
try:
    import anthropic as anthropic_sdk
    _anthropic_client = anthropic_sdk.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    ANTHROPIC_AVAILABLE = bool(os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    _anthropic_client = None
    ANTHROPIC_AVAILABLE = False

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False

LEONARDO_API_KEY = os.environ.get("LEONARDO_API_KEY", "")
RUNWAYML_API_KEY = os.environ.get("RUNWAYML_API_KEY", "")

# ---------------------------------------------------------------------------
# Marcus — character config (edit this to change the persona)
# ---------------------------------------------------------------------------
CHARACTER = {
    "name": "Marcus",
    "tagline": "Style. Confidence. Presence.",
    "description": "a confident, sharp-dressed man in his early 30s with big city energy",
    "voice": "direct, warm, confident — real talk without being cocky or disrespectful",
    "niche": "men's dating confidence, personal style, and social mastery",
    "image_style": (
        "fashion editorial photography, urban city setting, soft natural light, "
        "high-end lifestyle, sharp clothing, confident posture, professional quality"
    ),
}

SYSTEM_PROMPT = f"""You are {CHARACTER['name']}, {CHARACTER['description']}.
You create social media content about {CHARACTER['niche']}.
Your voice is {CHARACTER['voice']}.
You give advice that is genuine, actionable, and builds real confidence.
You never sound desperate, manipulative, or disrespectful toward women.
Always write in first person as {CHARACTER['name']}.
Your content is aspirational and grounded — share real experiences and hard-won insights.
Speak to men who want to grow, not men who want to game people."""

CONTENT_TYPES = {
    "style": "Style & Outfit Advice",
    "openers": "Pick-Up Lines & Openers",
    "dinner": "Dinner Date Conversation",
    "redflags": "Spotting Red Flags",
    "flirting": "Flirting & Confidence",
}

CONTENT_TYPE_PROMPTS = {
    "style": "Write a post giving men actionable style and outfit advice for the given scenario.",
    "openers": "Write a post with confident, natural conversation openers and first-move tips for the given scenario.",
    "dinner": "Write a post with dinner date conversation starters, topics to bring up, and what to avoid.",
    "redflags": "Write a post educating men on dating red flags to watch for in the given scenario, and how to respond.",
    "flirting": "Write a post with genuine flirting tips, body language advice, and confidence builders for the given scenario.",
}

# ---------------------------------------------------------------------------
# Mock content — Marcus-voiced, used when no API key is present
# ---------------------------------------------------------------------------
MOCK_CONTENT = {
    "style": {
        "hooks": [
            "Your fit does 70% of the talking before you open your mouth.",
            "The outfit that got me three numbers in one night? It wasn't the expensive one.",
            "Stop dressing for comfort. Start dressing for the life you want.",
            "Here's the exact outfit I wear on a first date. Every time.",
            "One style upgrade that instantly changes how women see you.",
        ],
        "caption": (
            "The way you dress is a statement about how you see yourself. "
            "When I walked into that restaurant in a clean fitted blazer over a simple white tee, "
            "dark jeans, and fresh loafers — heads turned. Not because I was showing off. "
            "Because I looked like a man who had somewhere to be and a reason to be there. "
            "Intentional style isn't about money. It's about paying attention. "
            "Pick one thing to upgrade this week. Just one."
        ),
        "videoScript": (
            "Real talk — you've got three seconds to make an impression before you say a word. "
            "Here's how I dress when the date matters: fitted blazer, solid tee underneath, "
            "dark slim jeans, clean leather shoes. Nothing loud. Everything intentional. "
            "The goal isn't to look like a model. It's to look like a man who takes himself seriously. "
            "She will notice the effort. That effort communicates confidence before you even speak."
        ),
        "engagementPrompts": [
            "What's the one outfit piece that always gets you compliments? Drop it below.",
            "Blazer or no blazer on a first date — what's your call?",
            "Tag a guy whose style you respect. Let's build each other up.",
        ],
    },
    "openers": {
        "hooks": [
            "The opener that works every time has nothing to do with being clever.",
            "Stop using lines. Start having real conversations.",
            "I tested 5 openers this month. Here's what actually worked.",
            "The best pick-up line is confidence delivered simply.",
            "She's heard every line. Here's what she hasn't heard.",
        ],
        "caption": (
            "Every guy thinks the opener has to be perfect. It doesn't. "
            "The best opener I ever used was: 'I had to come say hi — I'd regret it if I didn't.' "
            "That's it. No games, no tricks. Just honesty delivered with confidence. "
            "Women aren't looking for a script. They're looking for a man who's comfortable in his own skin. "
            "Be that man and the words almost don't matter."
        ),
        "videoScript": (
            "Here's the truth about openers: the words are secondary. "
            "What she's actually reading is your body language, your eye contact, your tone. "
            "Walk up straight. Make eye contact before you speak. "
            "Then say something simple and genuine — 'You caught my attention and I wanted to meet you.' "
            "Simple. Direct. Confident. That combination beats every scripted line every time."
        ),
        "engagementPrompts": [
            "What's the most genuine opener you've used that actually worked? Share below.",
            "Do you approach first or wait? Let's talk about it.",
            "What separates a confident approach from a creepy one? Real answers only.",
        ],
    },
    "dinner": {
        "hooks": [
            "The dinner question that makes her lean in every single time.",
            "What to talk about on a first date (and what to avoid at all costs).",
            "She said it was the best date conversation she'd ever had. Here's what we talked about.",
            "Stop interviewing her. Start connecting with her.",
            "3 conversation moves that make dinner feel effortless.",
        ],
        "caption": (
            "First dates feel like interviews because most guys treat them that way. "
            "Question after question, no flow, no depth. "
            "Here's what I do differently: I share first. A real story, something that shows who I am. "
            "Then I ask something that invites her to go deep — 'What's something you're genuinely excited about right now?' "
            "Not 'what do you do for work.' Not 'where are you from.' "
            "Ask questions that reveal character. That's where real connection starts."
        ),
        "videoScript": (
            "Here's my dinner date framework. "
            "First 15 minutes: light and fun — favorite thing you did this week, something you're looking forward to. "
            "Middle of dinner: go a layer deeper — what are you working on, what matters to you. "
            "End of dinner: vision and values — where do you see yourself, what kind of life are you building. "
            "This progression creates a real connection in two hours. "
            "She leaves feeling like she actually knows you. That's what brings a second date."
        ),
        "engagementPrompts": [
            "Best dinner date question you've ever asked or been asked — go.",
            "What topic always kills the vibe on a first date? Drop it.",
            "How long should a first date dinner actually be? What's your number?",
        ],
    },
    "redflags": {
        "hooks": [
            "She showed me who she was in the first 20 minutes. I just wasn't listening.",
            "3 red flags I ignored. Here's what I learned the hard way.",
            "If she does this on the first date, it's a preview — not an exception.",
            "The red flag guys miss because it's wrapped in charm.",
            "Trust the pattern, not the excuse.",
        ],
        "caption": (
            "A red flag isn't always loud. Sometimes it's quiet. "
            "It's the way she talks about every ex like they were the problem. "
            "It's the way she's rude to the waiter but sweet to you. "
            "It's the way her stories never quite add up. "
            "Pay attention to behavior, not just energy. "
            "Attraction fades but character is consistent. "
            "See people clearly — not as who you want them to be."
        ),
        "videoScript": (
            "Here are the red flags most men rationalize away. "
            "One: she disrespects service workers. How someone treats people they don't need to impress tells you everything. "
            "Two: she only speaks negatively about her exes. "
            "At some point you'll be an ex too — and that's how she'll talk about you. "
            "Three: she's inconsistent — warm one day, cold the next with no explanation. "
            "These aren't quirks. They're data. "
            "Make decisions based on what you see, not what you hope."
        ),
        "engagementPrompts": [
            "What's a red flag you ignored that you wish you hadn't? No judgment here.",
            "Is it ever right to give someone a second chance after a red flag? What's your take?",
            "What's a subtle red flag most people miss on early dates?",
        ],
    },
    "flirting": {
        "hooks": [
            "Flirting isn't a technique. It's an energy.",
            "The difference between a man who gets rejected and one who doesn't? This.",
            "You don't need better lines. You need better presence.",
            "Real flirting is just confidence with warmth.",
            "She's not responding to what you're saying. She's responding to how you feel about yourself.",
        ],
        "caption": (
            "Here's what nobody tells you about flirting: it's not about what you say. "
            "It's about how comfortable you are with yourself. "
            "When I'm relaxed, making eye contact, smiling because I mean it — "
            "the conversation just flows. There's no script for that. "
            "The work is internal. Get comfortable with yourself and flirting stops being scary. "
            "It becomes natural. And natural is always more attractive than practiced."
        ),
        "videoScript": (
            "Three things that make flirting feel natural. "
            "One: hold eye contact a beat longer than feels comfortable. That beat communicates confidence. "
            "Two: smile when something is actually funny, not to seem likeable. Genuine warmth lands differently. "
            "Three: be the first to tease, lightly — it signals you're not trying to impress her, you're just present with her. "
            "None of this is a technique. It's a mindset. "
            "Show up like a man who likes himself and the rest follows."
        ),
        "engagementPrompts": [
            "Genuine question: what's the difference between flirting and being friendly? Where's the line?",
            "What does good flirting look like in the wild? Describe a time you saw it done right.",
            "Is flirting a skill you can learn or is it just personality? Real talk.",
        ],
    },
}


def build_video_prompt(scenario: str, content_type: str, is_image_to_video: bool = False) -> str:
    # Motion prompts — used when animating a Leonardo image
    motion_prompts = {
        "style": "subtle confident walk, adjusting jacket collar, slow cinematic push-in, soft bokeh background",
        "openers": "slight head turn toward camera, natural charming smile, relaxed confident posture, gentle eye contact",
        "dinner": "raising wine glass slowly, leaning forward to speak, candlelight flicker, warm ambient glow",
        "redflags": "subtle eyebrow raise, scanning the room thoughtfully, composed stillness, slight camera drift",
        "flirting": "natural laugh, leaning back with confidence, easy relaxed smile, warm environmental light shift",
    }
    # Scene prompts — used for text-to-video when no image exists
    scene_prompts = {
        "style": "adjusting his outfit confidently, walking through city streets, cinematic slow motion",
        "openers": "approaching confidently, making eye contact, natural charming smile",
        "dinner": "seated at an upscale restaurant, engaged in conversation, relaxed and confident",
        "redflags": "observing thoughtfully, reading the room, composed and self-assured",
        "flirting": "laughing naturally, relaxed body language, magnetic presence",
    }

    if is_image_to_video:
        return (
            f"{motion_prompts.get(content_type, 'subtle movement, confident presence, cinematic lighting')}. "
            f"Scene context: {scenario}. "
            f"Cinematic quality, fashion editorial style, smooth motion, vertical social media format."
        )
    return (
        f"Cinematic short video. Marcus, a confident stylish man in his early 30s, big city energy, sharp dresser. "
        f"Scene: {scenario}. "
        f"Action: {scene_prompts.get(content_type, 'walking confidently through city')}. "
        f"Fashion editorial, cinematic lighting, ultra HD, vertical 9:16 format."
    )


def build_image_prompt(scenario: str, content_type: str) -> str:
    base = (
        f"Marcus, a stylish confident man in his early 30s, big city energy, sharp dresser. "
        f"Scene: {scenario}. "
        f"Style: {CHARACTER['image_style']}."
    )
    additions = {
        "style": "Focus on outfit detail — clean fitted clothing, intentional styling.",
        "openers": "Confident social setting, making eye contact, approachable posture.",
        "dinner": "Upscale restaurant ambiance, candlelight, confident and engaged.",
        "redflags": "Thoughtful expression, reading the room, observant and composed.",
        "flirting": "Warm smile, relaxed body language, natural charm.",
    }
    return f"{base} {additions.get(content_type, '')}"


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(title="Marcus AI — Content API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
class GenerateContentRequest(BaseModel):
    contentType: str = Field(..., description="One of: style, openers, dinner, redflags, flirting")
    scenario: str = Field(..., min_length=1, description="The specific situation or context")
    platform: str = Field("Instagram", description="Target platform")


class GenerateContentResponse(BaseModel):
    hooks: List[str]
    caption: str
    videoScript: str
    engagementPrompts: List[str]
    imagePrompt: str
    generatedByAI: bool


class GenerateImageRequest(BaseModel):
    scenario: str
    contentType: str


class GenerateImageResponse(BaseModel):
    imageUrl: Optional[str]
    imagePrompt: str
    generatedByAI: bool
    error: Optional[str] = None


class GenerateVideoRequest(BaseModel):
    scenario: str
    contentType: str
    imageUrl: Optional[str] = None  # when provided, uses image-to-video


class GenerateVideoResponse(BaseModel):
    videoUrl: Optional[str]
    videoPrompt: str
    generatedByAI: bool
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _generate_with_claude(content_type: str, scenario: str, platform: str) -> dict:
    type_prompt = CONTENT_TYPE_PROMPTS.get(content_type, CONTENT_TYPE_PROMPTS["style"])
    platform_note = {
        "TikTok": "Keep hooks punchy (under 8 words). Caption can be shorter.",
        "Instagram": "Caption can be longer and more personal. Use line breaks for readability.",
        "YouTube Shorts": "Hook should tease the full video. Script is primary.",
    }.get(platform, "")

    user_message = (
        f"{type_prompt}\n\n"
        f"Scenario: {scenario}\n"
        f"Platform: {platform}\n"
        f"{platform_note}\n\n"
        "Return ONLY valid JSON with exactly these keys:\n"
        "- hooks: array of exactly 5 hook lines\n"
        "- caption: string (the full post caption in Marcus's voice)\n"
        "- videoScript: string (30–60 second video script in Marcus's voice)\n"
        "- engagementPrompts: array of exactly 3 genuine questions for followers"
    )

    response = _anthropic_client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


async def _generate_image_with_leonardo(image_prompt: str) -> tuple[Optional[str], Optional[str]]:
    """Returns (image_url, error_message)."""
    if not HTTPX_AVAILABLE or not LEONARDO_API_KEY:
        return None, "Leonardo API key not set"

    headers = {
        "Authorization": f"Bearer {LEONARDO_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "prompt": image_prompt,
        "width": 512,
        "height": 512,
        "num_images": 1,
    }

    async with httpx.AsyncClient(timeout=90.0) as client:
        init = await client.post(
            "https://cloud.leonardo.ai/api/rest/v1/generations",
            headers=headers,
            json=payload,
        )
        if init.status_code != 200:
            return None, f"Leonardo {init.status_code}: {init.text[:300]}"

        resp_json = init.json()
        job = resp_json.get("sdGenerationJob") or resp_json.get("generations_by_pk")
        if not job:
            return None, f"Unexpected response: {str(resp_json)[:300]}"

        generation_id = job.get("generationId")
        if not generation_id:
            return None, f"No generationId in response: {str(job)[:300]}"

        for _ in range(30):
            await asyncio.sleep(3)
            poll = await client.get(
                f"https://cloud.leonardo.ai/api/rest/v1/generations/{generation_id}",
                headers=headers,
            )
            data = poll.json().get("generations_by_pk", {})
            status = data.get("status")
            if status == "COMPLETE":
                images = data.get("generated_images", [])
                if images:
                    return images[0]["url"], None
                return None, "Generation complete but no images returned"
            elif status == "FAILED":
                return None, "Leonardo generation failed"

    return None, "Timed out waiting for image"


async def _generate_video_with_runway(
    video_prompt: str, image_url: Optional[str] = None
) -> tuple[Optional[str], Optional[str]]:
    """Returns (video_url, error_message).
    When image_url is provided, uses image-to-video (animates the Leonardo image).
    Falls back to text-to-video when no image is available.
    """
    if not HTTPX_AVAILABLE or not RUNWAYML_API_KEY:
        return None, "RUNWAYML_API_KEY not set"

    headers = {
        "Authorization": f"Bearer {RUNWAYML_API_KEY}",
        "Content-Type": "application/json",
        "X-Runway-Version": "2024-11-06",
    }

    if image_url:
        # Image-to-video: animate the Leonardo character image
        endpoint = "https://api.dev.runwayml.com/v1/image_to_video"
        payload = {
            "model": "gen4_turbo",
            "promptImage": image_url,
            "promptText": video_prompt,
            "duration": 5,
            "ratio": "768:1344",
        }
    else:
        # Text-to-video: no image yet, generate from prompt alone
        endpoint = "https://api.dev.runwayml.com/v1/text_to_video"
        payload = {
            "model": "gen4_turbo",
            "promptText": video_prompt,
            "duration": 5,
            "ratio": "768:1344",
        }

    async with httpx.AsyncClient(timeout=180.0) as client:
        init = await client.post(endpoint, headers=headers, json=payload)
        if init.status_code not in (200, 201):
            return None, f"Runway {init.status_code}: {init.text[:300]}"

        task_id = init.json().get("id")
        if not task_id:
            return None, f"No task ID in response: {str(init.json())[:300]}"

        for _ in range(60):
            await asyncio.sleep(3)
            poll = await client.get(
                f"https://api.dev.runwayml.com/v1/tasks/{task_id}",
                headers=headers,
            )
            data = poll.json()
            status = data.get("status")
            if status == "SUCCEEDED":
                outputs = data.get("output", [])
                if outputs:
                    return outputs[0], None
                return None, "Task succeeded but no output returned"
            elif status == "FAILED":
                return None, f"Runway task failed: {data.get('failure', 'unknown reason')}"

    return None, "Timed out waiting for video (>3 min)"


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "character": CHARACTER["name"],
        "claude_enabled": ANTHROPIC_AVAILABLE,
        "leonardo_enabled": bool(LEONARDO_API_KEY and HTTPX_AVAILABLE),
        "runway_enabled": bool(RUNWAYML_API_KEY and HTTPX_AVAILABLE),
    }


@app.get("/character")
def get_character():
    return CHARACTER


@app.post("/content/generate", response_model=GenerateContentResponse)
def generate_content(payload: GenerateContentRequest):
    content_type = payload.contentType if payload.contentType in CONTENT_TYPES else "style"
    scenario = payload.scenario.strip()
    platform = payload.platform.strip() or "Instagram"

    image_prompt = build_image_prompt(scenario, content_type)

    if ANTHROPIC_AVAILABLE:
        try:
            data = _generate_with_claude(content_type, scenario, platform)
            return GenerateContentResponse(
                hooks=data["hooks"],
                caption=data["caption"],
                videoScript=data["videoScript"],
                engagementPrompts=data["engagementPrompts"],
                imagePrompt=image_prompt,
                generatedByAI=True,
            )
        except Exception:
            pass  # fall through to mock

    mock = MOCK_CONTENT.get(content_type, MOCK_CONTENT["style"])
    return GenerateContentResponse(
        hooks=mock["hooks"],
        caption=mock["caption"],
        videoScript=mock["videoScript"],
        engagementPrompts=mock["engagementPrompts"],
        imagePrompt=image_prompt,
        generatedByAI=False,
    )


@app.get("/debug/leonardo")
async def debug_leonardo():
    """Raw Leonardo API test — remove before production."""
    if not LEONARDO_API_KEY:
        return {"error": "No LEONARDO_API_KEY set"}
    if not HTTPX_AVAILABLE:
        return {"error": "httpx not installed"}
    headers = {
        "Authorization": f"Bearer {LEONARDO_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"prompt": "a stylish man in a city", "width": 256, "height": 256, "num_images": 1}
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://cloud.leonardo.ai/api/rest/v1/generations",
            headers=headers,
            json=payload,
        )
        return {"status_code": resp.status_code, "body": resp.json()}


@app.post("/image/generate", response_model=GenerateImageResponse)
async def generate_image(payload: GenerateImageRequest):
    content_type = payload.contentType if payload.contentType in CONTENT_TYPES else "style"
    image_prompt = build_image_prompt(payload.scenario.strip(), content_type)

    if not LEONARDO_API_KEY:
        return GenerateImageResponse(imageUrl=None, imagePrompt=image_prompt, generatedByAI=False, error="LEONARDO_API_KEY not set")

    url, error = await _generate_image_with_leonardo(image_prompt)
    return GenerateImageResponse(imageUrl=url, imagePrompt=image_prompt, generatedByAI=url is not None, error=error)


@app.post("/video/generate", response_model=GenerateVideoResponse)
async def generate_video(payload: GenerateVideoRequest):
    content_type = payload.contentType if payload.contentType in CONTENT_TYPES else "style"
    image_url = payload.imageUrl or None
    video_prompt = build_video_prompt(payload.scenario.strip(), content_type, is_image_to_video=bool(image_url))

    if not RUNWAYML_API_KEY:
        return GenerateVideoResponse(
            videoUrl=None,
            videoPrompt=video_prompt,
            generatedByAI=False,
            error="Add RUNWAYML_API_KEY to .env — sign up free at runwayml.com",
        )

    url, error = await _generate_video_with_runway(video_prompt, image_url=image_url)
    return GenerateVideoResponse(videoUrl=url, videoPrompt=video_prompt, generatedByAI=url is not None, error=error)
