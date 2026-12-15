
import discord
from discord.ext import commands
import os
import json
import random

# إعدادات البوت
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(
    command_prefix=commands.when_mentioned_or("-", "!"),
    intents=intents
)

# ملف حفظ الإعدادات
DATA_DIR = os.getenv("DATA_DIR", "/data")
os.makedirs(DATA_DIR, exist_ok=True)
CONFIG_FILE = os.path.join(DATA_DIR, "ms1_config.json")


def load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


config = load_config()


def save_config():
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=4)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"MS1 is online: {bot.user}")


# قائمة اختيار روم الترحيب
class WelcomeChannelSelect(discord.ui.Select):
    def __init__(self, guild):
        channels = [
            channel for channel in guild.text_channels
            if channel.permissions_for(guild.me).send_messages
        ]

        options = [
            discord.SelectOption(
                label="#" + channel.name[:97],
                value=str(channel.id)
            )
            for channel in channels[:25]
        ]

        super().__init__(
            placeholder="اختر روم الترحيب",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "هذا الخيار للمسؤولين فقط.",
                ephemeral=True
            )
            return

        channel_id = int(self.values[0])
        config[str(interaction.guild.id)] = channel_id
        save_config()

        channel = interaction.guild.get_channel(channel_id)

        await interaction.response.send_message(
            f"تم تحديد روم الترحيب بنجاح: {channel.mention}",
            ephemeral=True
        )


class WelcomeView(discord.ui.View):
    def __init__(self, guild):
        super().__init__(timeout=180)
        self.add_item(WelcomeChannelSelect(guild))


# أمر لوحة التحكم
@bot.command(name="أوامر")
async def control_panel(ctx):
    if not ctx.author.guild_permissions.administrator:
        await ctx.reply("هذه اللوحة للمسؤولين فقط.")
        return

    embed = discord.Embed(
        title="⛧ MS1 CONTROL PANEL ⛧",
        description="اختر إعداد الترحيب من القائمة بالأسفل.",
        color=0xA00030
    )

    embed.add_field(
        name="الترحيب",
        value="تحديد الروم الذي يستقبل الأعضاء الجدد.",
        inline=False
    )

    await ctx.send(embed=embed, view=WelcomeView(ctx.guild))


# الترحيب التلقائي
@bot.event
async def on_member_join(member):
    channel_id = config.get(str(member.guild.id))

    if not channel_id:
        print("Welcome channel has not been configured.")
        return

    channel = member.guild.get_channel(channel_id)

    if not channel:
        print("Welcome channel was not found.")
        return

    count = member.guild.member_count or len(member.guild.members)

    welcome_message = (
        "⛧ ━━━━ | 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 | 6 3 N━━━━ ⛧\n\n"
        f"𓆩 🩸 𓆪 أهلًا بك {member.mention}…\n\n"
        "⛧ ━━━━ أهلًا بك في الجحيم ━━━━ ⛧\n\n"
        f"𓆩 🩸 𓆪 أنت العضو رقم **{count}**"
    )

    await channel.send(welcome_message)


# الردود التلقائية
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    msg = message.content.lower()

    replies = {
        "السلام عليكم": "وعليكم السلام ورحمة الله وبركاته",
        "هلا": "يا هلا والله!",
        "ms1": "MS1 حاضر!",
        "كيف الحال": "بخير دامك بخير!"
    }

    for word, reply in replies.items():
        if word in msg:
            await message.reply(reply)
            break

    await bot.process_commands(message)


# الأسئلة الحالية
questions = [
    ("ما عاصمة السعودية؟", "الرياض"),
    ("كم عدد أيام الأسبوع؟", "7"),
    ("ما أكبر كوكب في المجموعة الشمسية؟", "المشتري"),
    ("كم عدد ألوان قوس قزح؟", "7")
]


@bot.tree.command(name="quiz", description="ابدأ لعبة الأسئلة")
async def quiz(interaction: discord.Interaction):
    question, answer = random.choice(questions)

    await interaction.response.send_message(
        f"🎮 **تحدي MS1**\n{question}\nلديك 30 ثانية للإجابة!"
    )

    def check(message):
        return (
            message.author.id == interaction.user.id
            and message.channel.id == interaction.channel_id
        )

    try:
        response = await bot.wait_for(
            "message", check=check, timeout=30
        )

        if response.content.strip().lower() == answer.lower():
            await interaction.channel.send("🏆 إجابة صحيحة!")
        else:
            await interaction.channel.send(
                f"❌ الإجابة الصحيحة: {answer}"
            )

    except TimeoutError:
        await interaction.channel.send("انتهى الوقت!")


# تشغيل البوت
token = os.getenv("DISCORD_TOKEN")

if not token:
    raise RuntimeError("DISCORD_TOKEN is missing")

bot.run(token)
