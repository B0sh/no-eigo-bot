import discord
from dotenv import load_dotenv
import os
import re
from datetime import timedelta

load_dotenv()

discord_token = os.getenv("DISCORD_TOKEN") or ""
if discord_token == "":
    print("Error: DISCORD_TOKEN environment variable not set!")
    print("Please create a .env file with your Discord bot token.")
    exit(1)

def is_english_text(text):
    """
    テキストが70%以上英文字かどうかを判定する（「w」は除外）
    system_contentを使用し、<>で囲まれた部分を除外
    """
    if not text:
        return False

    # <>で囲まれたDiscord記法を除去
    cleaned_text = re.sub(r'<[^>]*>', '', text)

    # 空白のみ除去
    cleaned_text = cleaned_text.strip()

    if not cleaned_text:
        return False

    # print(cleaned_text)

    # 英文字のみを抽出（「w」と「W」を除外）
    english_chars = re.findall(r'[a-vx-zA-VX-Z]', cleaned_text)
    # 全文字数（空白以外）
    total_chars = re.findall(r'\S', cleaned_text)

    if len(total_chars) == 0:
        return False

    english_ratio = len(english_chars) / len(total_chars)
    return english_ratio >= 0.7

class MyClient(discord.Client):
    async def on_ready(self):
        print('Logged on as', self.user)

    async def get_reaction_emoji(self, guild):
        """
        :kurae:絵文字があれば使用、なければ❌を使用
        """
        if guild:
            kurae_emoji = discord.utils.get(guild.emojis, name='kurae')
            if kurae_emoji:
                return kurae_emoji

        return '❌'

    async def on_message(self, message):
        if message.author == self.user:
            return

        if message.type != discord.MessageType.default and message.type != discord.MessageType.reply:
            return

        if message.content == 'ピン':
            await message.channel.send('ポン')
            return

        if is_english_text(message.system_content):
            try:
                emoji = await self.get_reaction_emoji(message.guild)
                await message.add_reaction(emoji)

                member = message.author
                if isinstance(member, discord.Member):
                    await message.channel.send(f"# {member.mention}さん、英語禁止規律法第六十九条違反。判決を言い渡します。")

                # # 30分のミュート
                # member = message.author
                # if isinstance(member, discord.Member):
                #     # タイムアウト（ミュート）を30分間適用
                    # timeout_duration = timedelta(minutes=30)
                    # await member.timeout(timeout_duration, reason="英語使用のため30分ミュート")

                #     # ミュート通知（オプション）
                #     await message.channel.send(f"{member.mention} 英語の使用により30分間ミュートされました。", delete_after=10)

            except discord.Forbidden:
                print(f"権限不足: {message.author}をミュートできませんでした")
                await message.channel.send("## Permission error", delete_after=5)
            except discord.HTTPException as e:
                print(f"ミュートエラー: {e}")
            except Exception as e:
                print(f"予期しないエラー: {e}")

intents = discord.Intents.default()
intents.message_content = True
# intents.guilds = True
# intents.members = True
client = MyClient(intents=intents)
client.run(discord_token)
