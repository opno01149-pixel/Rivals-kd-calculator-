
import discord
from discord import app_commands
from discord.ext import commands
import json
import os

TOKEN = os.getenv("DISCORD_TOKEN")

bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())

DATA_FILE = "players.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

players = load_data()

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(players, f, indent=4)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot online: {bot.user}")

@bot.tree.command(name="stats", description="View a player's stats")
async def stats(interaction: discord.Interaction, player: str):
    p = players.get(player.lower())

    if not p:
        await interaction.response.send_message("Player not found!")
        return

    kills = p["kills"]
    deaths = p["deaths"]
    kd = kills / deaths if deaths else kills

    await interaction.response.send_message(
        f"**{player}**\n"
        f"Kills: {kills}\n"
        f"Deaths: {deaths}\n"
        f"KD: {kd:.2f}"
    )

@bot.tree.command(name="leaderboard", description="View the KD leaderboard")
async def leaderboard(interaction: discord.Interaction):
    if not players:
        await interaction.response.send_message("No players added yet!")
        return

    ranked = sorted(
        players.items(),
        key=lambda x: x[1]["kills"] / max(x[1]["deaths"], 1),
        reverse=True
    )

    result = "**🏆 RIVALS LEADERBOARD 🏆**\n"

    for i, (name, p) in enumerate(ranked, 1):
        kd = p["kills"] / p["deaths"] if p["deaths"] else p["kills"]
        result += f"\n{i}. {name} — {kd:.2f} KD"

    await interaction.response.send_message(result)

bot.run(TOKEN)
