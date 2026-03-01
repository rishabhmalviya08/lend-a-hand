import os
import asyncio
import logging
import threading
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

import discord
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("lendahand")

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
DISCORD_CHANNEL = os.getenv("DISCORD_CHANNEL")

logger.info("DISCORD_TOKEN set: %s", bool(DISCORD_TOKEN))
logger.info("DISCORD_CHANNEL: %s", DISCORD_CHANNEL)

# --- Enums & Models ---

class Category(str, Enum):
    plumbing = "plumbing"
    electrical = "electrical"
    moving = "moving"
    yard_work = "yard_work"
    grocery = "grocery"
    cleaning = "cleaning"
    companionship = "companionship"
    tech_help = "tech_help"
    general_help = "general_help"


class Urgency(str, Enum):
    low = "low"
    normal = "normal"
    urgent = "urgent"


class JobRequest(BaseModel):
    title: str
    description: str
    category: Category
    location: str
    urgency: Urgency = Urgency.normal
    estimated_pay: Optional[str] = None
    caller_name: Optional[str] = None
    contact_info: Optional[str] = None


CATEGORY_EMOJI = {
    "plumbing": "\U0001f527",
    "electrical": "\u26a1",
    "moving": "\U0001f4e6",
    "yard_work": "\U0001f33f",
    "grocery": "\U0001f6d2",
    "cleaning": "\U0001f9f9",
    "companionship": "\U0001f4ac",
    "tech_help": "\U0001f4bb",
    "general_help": "\U0001f91d",
}

URGENCY_COLOR = {
    "low": 0x2ECC71,      # green
    "normal": 0x3498DB,    # blue
    "urgent": 0xE74C3C,    # red
}

URGENCY_LABEL = {
    "low": "\U0001f7e2 Low",
    "normal": "\U0001f535 Normal",
    "urgent": "\U0001f534 Urgent",
}

class ElevenLabsPayload(BaseModel):
    name: str
    phone: str
    location: str
    task_description: str
    urgency: str
    estimated_pay: Optional[str] = None

# --- Discord Bot ---

intents = discord.Intents.default()
intents.reactions = True

bot = discord.Client(intents=intents)
bot_loop: Optional[asyncio.AbstractEventLoop] = None
job_channel: Optional[discord.TextChannel] = None
original_embeds: dict[int, discord.Embed] = {}  # message_id -> original embed
claimed_jobs: set[int] = set()  # message_ids that are already claimed


@bot.event
async def on_ready():
    global bot_loop, job_channel
    bot_loop = asyncio.get_running_loop()
    logger.info("Discord bot logged in as %s", bot.user)

    if DISCORD_CHANNEL:
        channel = bot.get_channel(int(DISCORD_CHANNEL))
        if channel is None:
            channel = await bot.fetch_channel(int(DISCORD_CHANNEL))
        job_channel = channel
        logger.info("Job channel: #%s (ID: %s)", job_channel.name, job_channel.id)
    else:
        logger.warning("DISCORD_CHANNEL not set — bot has no target channel")


@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
    if payload.user_id == bot.user.id:
        return
    if str(payload.emoji) != "\u2705":
        return
    if job_channel is None or payload.channel_id != job_channel.id:
        return

    if payload.message_id in claimed_jobs:
        logger.info("Job %s already claimed, ignoring reaction from user %s", payload.message_id, payload.user_id)
        return

    logger.info("User %s claiming job %s", payload.user_id, payload.message_id)
    message = await job_channel.fetch_message(payload.message_id)
    user = await bot.fetch_user(payload.user_id)

    # Edit the original embed to show it's been claimed
    if message.embeds:
        embed = message.embeds[0].copy()
        embed.color = 0x95A5A6  # grey out
        embed.description = f"~~{embed.description}~~" if embed.description else embed.description
        embed.add_field(name="\u200b", value="**\u2500\u2500 Claimed \u2500\u2500**", inline=False)
        embed.add_field(name="\u2705 Claimed By", value=f"**{user.display_name}**", inline=False)
        embed.set_footer(text="Claimed  \u2022  LendAHand")
        await message.edit(embed=embed)

    claimed_jobs.add(payload.message_id)
    logger.info("Job %s claimed by %s (%s)", payload.message_id, user.display_name, user.id)
    await job_channel.send(f"\u2705 **{user.display_name}** has claimed this job!")


@bot.event
async def on_raw_reaction_remove(payload: discord.RawReactionActionEvent):
    if str(payload.emoji) != "\u2705":
        return
    if job_channel is None or payload.channel_id != job_channel.id:
        return

    # Repost the job as a new embed (original stays greyed out)
    logger.info("Reaction removed on job %s by user %s", payload.message_id, payload.user_id)
    if payload.message_id in original_embeds:
        embed = original_embeds.pop(payload.message_id)
        claimed_jobs.discard(payload.message_id)
        new_msg = await job_channel.send(
            content="\U0001f504 **Job reposted** — this job is available again!",
            embed=embed,
        )
        await new_msg.add_reaction("\u2705")
        original_embeds[new_msg.id] = embed


def run_bot():
    if not DISCORD_TOKEN:
        logger.warning("DISCORD_TOKEN not set — bot will not start")
        return
    logger.info("Starting Discord bot...")
    bot.run(DISCORD_TOKEN)


# --- FastAPI ---

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application lifespan...")
    thread = threading.Thread(target=run_bot, daemon=True)
    thread.start()
    # Wait briefly for bot to connect
    for i in range(30):
        if bot.is_ready():
            logger.info("Discord bot ready after %.1fs", i * 0.5)
            break
        await asyncio.sleep(0.5)
    else:
        logger.warning("Discord bot did not become ready within 15s")
    yield
    logger.info("Application shutting down")


app = FastAPI(title="LendAHand", lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info("%s %s (client: %s)", request.method, request.url.path, request.client.host if request.client else "unknown")
    response = await call_next(request)
    logger.info("%s %s -> %s", request.method, request.url.path, response.status_code)
    return response

# --- Mapping Helper ---
def map_to_discord_category(description: str) -> Category:
    """Guesses the category based on keywords in the description"""
    desc = description.lower()
    if any(word in desc for word in ["pipe", "leak", "sink", "faucet", "toilet"]): return Category.plumbing
    if any(word in desc for word in ["light", "wire", "outlet", "spark", "electricity"]): return Category.electrical
    if any(word in desc for word in ["mow", "lawn", "leaves", "yard", "garden"]): return Category.yard_work
    if any(word in desc for word in ["lift", "box", "furniture", "move", "heavy"]): return Category.moving
    if any(word in desc for word in ["food", "store", "buy", "grocery", "shopping"]): return Category.grocery
    return Category.general_help

def build_embed(job: JobRequest) -> discord.Embed:
    emoji = CATEGORY_EMOJI.get(job.category.value, "\U0001f91d")
    color = URGENCY_COLOR.get(job.urgency.value, 0x3498DB)
    urgency_label = URGENCY_LABEL.get(job.urgency.value, "\U0001f535 Normal")

    # Description with urgent banner
    description = job.description
    if job.urgency == Urgency.urgent:
        description = f"> \U0001f6a8 **URGENT REQUEST**\n\n{description}"

    embed = discord.Embed(
        title=f"{emoji} {job.title}",
        description=description,
        color=color,
        timestamp=datetime.now(timezone.utc),
    )

    # Author branding
    avatar_url = bot.user.display_avatar.url if bot.user else None
    embed.set_author(name="LendAHand  \u2022  Community Help", icon_url=avatar_url)

    # ── Details section ──
    embed.add_field(name="\u200b", value="**\u2500\u2500 Details \u2500\u2500**", inline=False)
    embed.add_field(name="\U0001f4cd Location", value=job.location, inline=True)
    embed.add_field(name="\U0001f4c2 Category", value=f"{emoji} {job.category.value.replace('_', ' ').title()}", inline=True)
    embed.add_field(name="\U0001f6a8 Urgency", value=urgency_label, inline=True)

    if job.estimated_pay:
        embed.add_field(name="\U0001f4b0 Est. Pay", value=job.estimated_pay, inline=True)

    # ── Requester section ──
    if job.caller_name or job.contact_info:
        embed.add_field(name="\u200b", value="**\u2500\u2500 Requester \u2500\u2500**", inline=False)
        if job.caller_name:
            embed.add_field(name="\U0001f464 Requested By", value=job.caller_name, inline=True)
        if job.contact_info:
            embed.add_field(name="\U0001f4de Contact", value=job.contact_info, inline=True)

    embed.set_footer(text="React \u2705 to claim this job  \u2022  LendAHand")
    return embed


@app.get("/")
async def root():
    return {"service": "LendAHand", "status": "running", "docs": "/docs"}


@app.post("/jobs")
async def post_job(payload: ElevenLabsPayload):
    logger.info("POST /jobs — name=%s, location=%s, urgency=%s", payload.name, payload.location, payload.urgency)

    if not bot.is_ready() or job_channel is None:
        logger.error("Bot not ready (is_ready=%s, channel=%s)", bot.is_ready(), job_channel)
        raise HTTPException(status_code=503, detail="Discord bot is not ready")

    # Mapping ElevenLabs data into the JobRequest format the Bot needs
    job = JobRequest(
        title=f"Request from {payload.name}", # Auto-generated title
        description=payload.task_description,
        category=map_to_discord_category(payload.task_description),
        location=payload.location,
        # Maps "urgent" string to the Urgency Enum, otherwise defaults to normal
        urgency=Urgency.urgent if "urgent" in payload.urgency.lower() else Urgency.normal,
        estimated_pay=payload.estimated_pay,
        caller_name=payload.name,
        contact_info=payload.phone
    )

    # Use the existing logic to send it to Discord
    embed = build_embed(job)

    future = asyncio.run_coroutine_threadsafe(
        job_channel.send(embed=embed), bot_loop
    )
    message = future.result(timeout=10)

    asyncio.run_coroutine_threadsafe(
        message.add_reaction("✅"), bot_loop
    ).result(timeout=5)

    original_embeds[message.id] = embed

    logger.info("Job posted — message_id=%s, name=%s, category=%s", message.id, payload.name, job.category.value)
    return {"status": "posted", "message_id": message.id}


@app.get("/health")
async def health():
    logger.info("Health check — bot_connected=%s, channel=%s", bot.is_ready(), DISCORD_CHANNEL)
    return {
        "status": "ok",
        "bot_connected": bot.is_ready(),
        "channel_id": DISCORD_CHANNEL,
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    logger.info("Starting server on 0.0.0.0:%s", port)
    uvicorn.run(app, host="0.0.0.0", port=port)
