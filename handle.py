import re
import os
import discord
from discord.ext import commands
from datetime import datetime, UTC
from dotenv import load_dotenv

# === LOAD .env VARIABLES ===
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
EXTERNAL_LINK = os.getenv("EXTERNAL_LINK")

GUILD_ID = 1440971701688209481
ADMIN_LOG_CHANNEL_ID = 1440973791495847957
SUPPORT_CATEGORY_ID = 1440971703340761151
CREATE_TICKETS_CHANNEL_ID = 1440971703340761153

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

class CategorySelect(discord.ui.Select):
    def __init__(self):
        options = [discord.SelectOption(label=l) for l in ["Buy Token","Unlock","Bridge","Claim Token","Migrate","Asset Recovery","Swapping","Fix Node","Rectification","Unstaking","Claim Reward","Deposit & Withdrawal","Staking","Transaction Error","Missing Balance","Emmergency Withdrawal","Rpc Issue","Other Issues"]]
        super().__init__(placeholder="SELECT CATEGORY", min_values=1, max_values=1, options=options, custom_id="ticket_dropdown")

    async def callback(self, interaction: discord.Interaction):
        view = discord.ui.View()
        button = discord.ui.Button(label="Connect", url=EXTERNAL_LINK, style=discord.ButtonStyle.link)
        view.add_item(button)
        await interaction.response.send_message(f"You selected **{self.values[0]}** — click Connect below:", view=view, ephemeral=True)
        admin_channel = interaction.guild.get_channel(ADMIN_LOG_CHANNEL_ID)
        if admin_channel:
            timestamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
            await admin_channel.send(f"[{timestamp}] {interaction.user} (ID: {interaction.user.id}) selected **{self.values[0]}** in {interaction.channel.mention}")

class CategoryView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(CategorySelect())

KEYWORD_PATTERNS = [r"SELECT CATEGORY", r"issue", r"Proceed", r"website", r"rectification"]
KEYWORD_RE = re.compile("|".join(KEYWORD_PATTERNS), re.IGNORECASE)

def is_in_support_category(channel: discord.abc.Messageable) -> bool:
    category_id = getattr(channel, "category_id", None)
    if category_id == SUPPORT_CATEGORY_ID:
        return True
    parent = getattr(channel, "parent", None)
    if parent and getattr(parent, "category_id", None) == SUPPORT_CATEGORY_ID:
        return True
    return False

def is_admin_member(member: discord.Member) -> bool:
    perms = getattr(member, "guild_permissions", None)
    if not perms:
        return False
    return perms.administrator or perms.manage_guild

@bot.tree.command(name="connect", description="Open support categories!", guild=discord.Object(id=GUILD_ID))
async def connect(interaction: discord.Interaction):
    if interaction.channel.id == CREATE_TICKETS_CHANNEL_ID:
        await interaction.response.send_message("❌ This command cannot be used in the ticket creation channel.", ephemeral=True)
        return
    if not is_in_support_category(interaction.channel):
        await interaction.response.send_message("❌ This command is only available inside support ticket channels.", ephemeral=True)
        return
    await interaction.response.send_message("*SELECT CATEGORY* from the dropdown below:", view=CategoryView(), ephemeral=False)

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        await bot.process_commands(message)
        return
    await bot.process_commands(message)
    if message.channel.id == CREATE_TICKETS_CHANNEL_ID:
        return
    if not is_in_support_category(message.channel):
        return
    content_lower = message.content.lower().strip()
    if content_lower in ("connect", "issue"):
        await message.channel.send("*SELECT CATEGORY* from the dropdown below:", view=CategoryView())
        return
    if is_admin_member(message.author):
        if KEYWORD_RE.search(message.content):
            await message.channel.send("*SELECT CATEGORY* from the dropdown below:", view=CategoryView())
            admin_channel = message.guild.get_channel(ADMIN_LOG_CHANNEL_ID)
            if admin_channel:
                timestamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
                try:
                    await admin_channel.send(f"[{timestamp}] Admin {message.author} (ID: {message.author.id}) triggered keyword in {message.channel.mention}: {message.content}")
                except Exception:
                    pass

@bot.event
async def on_ready():
    bot.add_view(CategoryView())
    try:
        await bot.tree.sync(guild=discord.Object(id=GUILD_ID))
    except Exception:
        try:
            await bot.tree.sync()
        except Exception:
            pass
    print(f"{bot.user} is online and ready! (Support category id: {SUPPORT_CATEGORY_ID})")

if __name__ == "__main__":
    bot.run(BOT_TOKEN)
