import discord
import aiohttp
import logging
import os

TOKEN = os.getenv("DISCORD_TOKEN")
MAIN_CHANNEL_ID = int(os.getenv("MAIN_CHANNEL_ID"))
SUB_CHANNEL_ID = int(os.getenv("SUB_CHANNEL_ID"))
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

logging.basicConfig(level=logging.INFO)

intents = discord.Intents.all()
intents.message_content = True
client = discord.Client(intents=intents)

async def send_webhook(payload, files=None):
    async with aiohttp.ClientSession() as session:
        if files:
            form = aiohttp.FormData()
            form.add_field("payload_json", discord.utils._to_json(payload))
            for i, file in enumerate(files):
                form.add_field(
                    f"files[{i}]",
                    file["bytes"],
                    filename=file["filename"],
                    content_type="application/octet-stream"
                )
            async with session.post(WEBHOOK_URL, data=form) as resp:
                if resp.status not in (200, 204):
                    logging.error(await resp.text())
        else:
            async with session.post(WEBHOOK_URL, json=payload) as resp:
                if resp.status not in (200, 204):
                    logging.error(await resp.text())

@client.event
async def on_ready():
    logging.info(f"ログイン成功: {client.user}")

@client.event
async def on_message(message):

    if (
        message.channel.id == MAIN_CHANNEL_ID
        and message.author.id == client.user.id
        and message.embeds
        and message.embeds[0].footer
        and message.embeds[0].footer.text == "SUB_TRANSFER"
    ):
        return
    if message.channel.id == MAIN_CHANNEL_ID:

        files = []
        for attachment in message.attachments:
            file_bytes = await attachment.read()
            files.append({
                "bytes": file_bytes,
                "filename": attachment.filename
            })
        payload = {
            "content": message.content or "",
            "username": message.author.display_name,
            "avatar_url": message.author.display_avatar.url,
            "allowed_mentions": {"parse": ["users", "roles", "everyone"]}
        }
        if message.embeds:
            payload["embeds"] = [e.to_dict() for e in message.embeds]

        await send_webhook(payload, files)
        return

    if message.channel.id == SUB_CHANNEL_ID:

        if message.webhook_id is not None:
            return

        main_channel = client.get_channel(MAIN_CHANNEL_ID)
        if not main_channel:
            return

        files = [await attachment.to_file() for attachment in message.attachments]
        embed = discord.Embed(
            description=message.content or " ",
            color=0x5865F2
        )
        embed.set_author(
            name=f"{message.author.display_name} | {message.guild.name}",
            icon_url=message.author.display_avatar.url
        )
        embed.set_footer(text="SUB_TRANSFER")
        embed.timestamp = message.created_at

        embeds_to_send = [embed]
        for e in message.embeds:
            embeds_to_send.append(discord.Embed.from_dict(e.to_dict()))

        await main_channel.send(embeds=embeds_to_send, files=files)
        try:
            await message.add_reaction("✅")
        except:
            pass

        return

client.run(TOKEN)
