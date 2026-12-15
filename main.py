
import discord
from discord.ext import commands
import os
import random

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"MS1 is online: {bot.user}")

@bot.event
async def on_member_join(member):
    channel = member.guild.system_channel
    if channel:
        embed = discord.Embed(
            title="مرحباً بك في MS1",
            description=f"نورت السيرفر {member.mention}",
            color=0xA00030
        )
        await channel.send(embed=embed)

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

token = os.getenv("DISCORD_TOKEN")
if not token:
    raise RuntimeError("DISCORD_TOKEN is missing")

bot.run(token)
