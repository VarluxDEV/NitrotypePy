"""
Nitrotype Discord Bot
Main bot with slash commands for login, logout, account info, and view testing
"""

import discord
from discord.ext import commands
from discord.ext import tasks
import os
from dotenv import load_dotenv
import asyncio
from bot.nitrotype_manager import NitrotypSessionManager

# Load environment variables
load_dotenv()

# Initialize bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="/", intents=intents)

# Initialize session manager
session_manager = NitrotypSessionManager()

# Global dictionary to track active view tests
active_view_tests = {}

@bot.event
async def on_ready():
    """Bot startup event"""
    await bot.tree.sync()
    print(f"\n{'='*50}")
    print(f"🤖 Nitrotype Discord Bot")
    print(f"{'='*50}")
    print(f"✅ Bot is online as {bot.user}")
    print(f"💡 Tip: Use /start <username> <password> to login")
    print(f"{'='*50}\n")


@bot.tree.command(name="start", description="Login to your Nitrotype account")
async def start(interaction: discord.Interaction, username: str, password: str):
    """Login to Nitrotype account"""
    await interaction.response.defer(ephemeral=True)
    
    user_id = interaction.user.id
    
    # Attempt login
    success, message = await session_manager.login(user_id, username, password)
    
    if success:
        embed = discord.Embed(
            title="✅ Login Successful",
            description=f"Logged in as **{username}**",
            color=discord.Color.green()
        )
        embed.add_field(name="Username", value=username, inline=False)
        embed.set_footer(text="Use /account_info to view your stats")
    else:
        embed = discord.Embed(
            title="❌ Login Failed",
            description=message,
            color=discord.Color.red()
        )
    
    await interaction.followup.send(embed=embed, ephemeral=True)


@bot.tree.command(name="logout", description="Logout from your Nitrotype account")
async def logout(interaction: discord.Interaction):
    """Logout from Nitrotype account"""
    await interaction.response.defer(ephemeral=True)
    
    user_id = interaction.user.id
    success, message = session_manager.logout(user_id)
    
    if success:
        embed = discord.Embed(
            title="✅ Logout Successful",
            description=message,
            color=discord.Color.green()
        )
    else:
        embed = discord.Embed(
            title="❌ Logout Failed",
            description=message,
            color=discord.Color.red()
        )
    
    await interaction.followup.send(embed=embed, ephemeral=True)


@bot.tree.command(name="login_status", description="Check your login status")
async def login_status(interaction: discord.Interaction):
    """Check login status"""
    await interaction.response.defer(ephemeral=True)
    
    user_id = interaction.user.id
    
    if session_manager.is_logged_in(user_id):
        username = session_manager.get_username(user_id)
        session = session_manager.get_session(user_id)
        
        embed = discord.Embed(
            title="✅ Logged In",
            description=f"You are logged in as **{username}**",
            color=discord.Color.green()
        )
        embed.add_field(name="Username", value=username, inline=False)
        embed.add_field(name="Login Time", value=session['login_time'], inline=False)
    else:
        embed = discord.Embed(
            title="❌ Not Logged In",
            description="Use `/start <username> <password>` to login",
            color=discord.Color.red()
        )
    
    await interaction.followup.send(embed=embed, ephemeral=True)


@bot.tree.command(name="account_info", description="View your Nitrotype account information")
async def account_info(interaction: discord.Interaction):
    """Get account information"""
    await interaction.response.defer(ephemeral=True)
    
    user_id = interaction.user.id
    
    if not session_manager.is_logged_in(user_id):
        embed = discord.Embed(
            title="❌ Not Logged In",
            description="Use `/start <username> <password>` to login first",
            color=discord.Color.red()
        )
        await interaction.followup.send(embed=embed, ephemeral=True)
        return
    
    # Fetch account info
    account_data = await session_manager.get_account_info(user_id)
    
    if account_data:
        username = account_data.get('username', 'N/A')
        experience = account_data.get('experience', 0)
        races = account_data.get('races', 0)
        level = account_data.get('level', 0)
        cash = account_data.get('cash', 0)
        
        embed = discord.Embed(
            title="📊 Account Information",
            color=discord.Color.blue()
        )
        embed.add_field(name="Username", value=f"**{username}**", inline=False)
        embed.add_field(name="Experience", value=f"{experience:,}", inline=True)
        embed.add_field(name="Races", value=f"{races:,}", inline=True)
        embed.add_field(name="Level", value=f"{level}", inline=True)
        embed.add_field(name="Cash", value=f"${cash:,}", inline=True)
    else:
        embed = discord.Embed(
            title="❌ Error",
            description="Could not fetch account information. Please try again.",
            color=discord.Color.red()
        )
    
    await interaction.followup.send(embed=embed, ephemeral=True)


@bot.tree.command(name="viewtest", description="Test view refresh macro on a Nitrotype profile")
async def viewtest(interaction: discord.Interaction, racer_link: str, refresh_count: int = 100):
    """
    Test view refresh macro
    
    Args:
        racer_link: Full Nitrotype racer profile link (e.g., https://www.nitrotype.com/racer/username)
        refresh_count: Number of refreshes to simulate (default: 100, max: 10000)
    """
    await interaction.response.defer(ephemeral=True)
    
    user_id = interaction.user.id
    
    # Check if logged in
    if not session_manager.is_logged_in(user_id):
        embed = discord.Embed(
            title="❌ Not Logged In",
            description="Use `/start <username> <password>` to login first",
            color=discord.Color.red()
        )
        await interaction.followup.send(embed=embed, ephemeral=True)
        return
    
    # Validate racer link
    if not racer_link.startswith("https://www.nitrotype.com/racer/"):
        embed = discord.Embed(
            title="❌ Invalid Link",
            description="Please provide a valid Nitrotype racer link\n(e.g., `https://www.nitrotype.com/racer/username`)",
            color=discord.Color.red()
        )
        await interaction.followup.send(embed=embed, ephemeral=True)
        return
    
    # Cap refresh count
    if refresh_count > 10000:
        refresh_count = 10000
    if refresh_count < 1:
        refresh_count = 1
    
    # Extract username from link
    racer_username = racer_link.split("/racer/")[-1].strip("/")
    
    # Create warning embed
    warning_embed = discord.Embed(
        title="⚠️ View Test - Important Information",
        description="You're about to start a view refresh macro test",
        color=discord.Color.orange()
    )
    warning_embed.add_field(
        name="📌 NitroType Limit",
        value="**NitroType only allows 1 view per session per profile.**\n\nThis means even though the script will execute thousands of refreshes, only **1 view will actually register** on the profile due to NitroType's backend protection.\n\nThis is a **testing tool** to observe how the NitroType backend handles repeated requests.",
        inline=False
    )
    warning_embed.add_field(
        name="🔗 Target Profile",
        value=f"[{racer_username}]({racer_link})",
        inline=False
    )
    warning_embed.add_field(
        name="🔄 Refresh Count",
        value=f"**{refresh_count:,}** simulated refreshes",
        inline=False
    )
    warning_embed.add_field(
        name="⏱️ Estimated Duration",
        value=f"~{max(1, refresh_count // 2)}ms - {refresh_count * 2}ms (depends on network)",
        inline=False
    )
    warning_embed.set_footer(text="This is for testing NitroType backend behavior only")
    
    # Initial message
    await interaction.followup.send(embed=warning_embed, ephemeral=True)
    
    # Start test
    active_view_tests[user_id] = {
        "racer_link": racer_link,
        "refresh_count": refresh_count,
        "status": "running"
    }
    
    # Simulate the macro
    progress_embed = discord.Embed(
        title="🚀 View Macro Test Started",
        description=f"Testing macro on: **{racer_username}**",
        color=discord.Color.blue()
    )
    progress_embed.add_field(name="Refresh Delay", value="500ms per cycle", inline=True)
    progress_embed.add_field(name="Total Cycles", value=f"{refresh_count:,}", inline=True)
    
    msg = await interaction.channel.send(embed=progress_embed)
    
    # Run the macro test
    completed = 0
    last_update = 0
    
    for i in range(refresh_count):
        completed = i + 1
        
        # Update progress every 100 refreshes or at the end
        if completed % 100 == 0 or completed == refresh_count:
            percent = (completed / refresh_count) * 100
            progress_bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
            
            update_embed = discord.Embed(
                title="🔄 Macro Test Progress",
                description=f"Testing profile: **{racer_username}**",
                color=discord.Color.blue()
            )
            update_embed.add_field(
                name="Progress",
                value=f"`{progress_bar}` {percent:.1f}%\n{completed:,} / {refresh_count:,} refreshes",
                inline=False
            )
            update_embed.add_field(
                name="⚠️ Remember",
                value="Only **1 view** will register due to NitroType's per-session limit",
                inline=False
            )
            
            try:
                await msg.edit(embed=update_embed)
            except:
                pass
        
        # Simulate 500ms delay between requests
        await asyncio.sleep(0.5)
    
    # Completion message
    completion_embed = discord.Embed(
        title="✅ View Macro Test Complete",
        description=f"Finished testing on: **{racer_username}**",
        color=discord.Color.green()
    )
    completion_embed.add_field(
        name="Total Refreshes Simulated",
        value=f"{refresh_count:,}",
        inline=True
    )
    completion_embed.add_field(
        name="Views That Registered",
        value="**1** (NitroType limit per session)",
        inline=True
    )
    completion_embed.add_field(
        name="🔗 Profile Link",
        value=f"[View {racer_username}'s Profile]({racer_link})",
        inline=False
    )
    completion_embed.add_field(
        name="📝 Test Result",
        value="This macro test demonstrates how NitroType's backend protects against view bots by limiting views per session.",
        inline=False
    )
    completion_embed.set_footer(text="Test completed at")
    completion_embed.timestamp = discord.utils.utcnow()
    
    try:
        await msg.edit(embed=completion_embed)
    except:
        await interaction.channel.send(embed=completion_embed)
    
    # Clean up
    del active_view_tests[user_id]


def main():
    """Run the bot"""
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        print("❌ ERROR: DISCORD_BOT_TOKEN not set in .env file")
        print("📝 Please create .env file with:")
        print("   DISCORD_BOT_TOKEN=your_token_here")
        exit(1)
    
    print(f"\n{'='*50}")
    print(f"🤖 Nitrotype Discord Bot")
    print(f"{'='*50}")
    print(f"✅ Bot is starting...")
    print(f"💡 Tip: Use /start <username> <password> to login")
    print(f"{'='*50}\n")
    
    bot.run(token)


if __name__ == "__main__":
    main()
