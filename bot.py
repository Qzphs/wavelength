import argparse
import json
import os
import random

import discord
from discord.ext import commands
from discord.ext import tasks

from game import Game, InvalidActionError, words

HELP_BOT_TOKEN = "https://support-dev.discord.com/hc/en-us/articles/6470840524311-Why-can-t-I-copy-my-bot-s-token"


class Bot(commands.Bot):

    channel: discord.TextChannel

    def __init__(self):
        super().__init__(intents=discord.Intents.all(), command_prefix=[])

        if os.path.exists("bot.json"):
            with open("bot.json") as file:
                data = json.load(file)
            self._token = data["token"]
        else:
            print(f"a bot token is needed. {HELP_BOT_TOKEN}")
            self._token = input("enter bot token: ").strip()

        self.game = Game()

    async def setup_hook(self):
        self.setup.start()

    @tasks.loop(count=1)
    async def setup(self):
        await self.wait_until_ready()

        # Sync command tree if -s or --sync provided
        parser = argparse.ArgumentParser()
        parser.add_argument("-s", "--sync", action="store_true")
        args = vars(parser.parse_args())
        if args["sync"]:
            await self.tree.sync()

        # Generate bot.json if token entered by user
        if not os.path.exists("bot.json"):
            with open("bot.json", "w") as file:
                json.dump({"token": self._token}, file)

    def run(self):
        super().run(self._token)


bot = Bot()


def _parse_number(text: str):
    """
    Parse number from (possibly spoilered) message text.

    If successful, return parsed number. If unsuccessful, return None.

    The bot treats messages with valid numbers as guesses, which it
    reacts to and records.
    """
    text = text.strip().removeprefix("||").removesuffix("||").strip()
    if not text.isdigit():
        return None
    number = int(text)
    if not 0 <= number <= 100:
        return None
    return number


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    if message.content.removeprefix("||").removesuffix("||").strip().isdigit():
        number = message.content.removeprefix("||").removesuffix("||")

    if message.content == ".reroll":
        player = message.author.name
        bot.game.new_round(player)
        await message.reply(
            f"word: {bot.game.rounds[-1].word}, "
            f"number: ||`{bot.game.rounds[-1].number:>3}`||",
            mention_author=False,
        )
        return

    if message.content == ".reroll2d":
        await message.reply(
            f"words: {words.random()}, {words.random()}, "
            f"number: ||`{random.randint(1, 16):>2}`||",
            mention_author=False,
        )
        return

    if message.content == ".rounds":
        if not bot.game.rounds:
            await message.reply(
                "No rounds have been played yet.",
                mention_author=False,
            )
            return
        await message.reply(
            "\n".join(
                f"- {round.word}, {round.number} {round.scores()}"
                for round in bot.game.rounds
            ),
            mention_author=False,
        )
        return

    if message.content == ".scores":
        if not bot.game.scores():
            await message.reply(
                "No rounds have been played yet.",
                mention_author=False,
            )
            return
        await message.reply(
            "\n".join(
                f"- {player}: {score}" for player, score in bot.game.scores().items()
            ),
            mention_author=False,
        )

    if message.content == ".quit":
        words.save("words.txt")
        await message.reply(":koala:", mention_author=False)
        await bot.close()

    number = _parse_number(message.content)
    if number is not None:
        player = message.author.name
        try:
            bot.game.guess(player, number)
        except InvalidActionError:
            pass  # If game disallows guess, don't worry about it
        else:
            await message.add_reaction("❤")


@bot.tree.command(
    name="reroll",
    description="Get a random word and a (spoilered) number from 0 to 100.",
)
async def reroll(interaction: discord.Interaction):
    player = interaction.user.name
    bot.game.new_round(player)
    await interaction.response.send_message(
        f"word: {bot.game.rounds[-1].word}, "
        f"number: ||`{bot.game.rounds[-1].number:>3}`||"
    )


@bot.tree.command(
    name="reroll2d",
    description="Get two random words and a (spoilered) number from 1 to 16.",
)
async def reroll2d(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"words: {words.random()}, {words.random()}, "
        f"number: ||`{random.randint(1, 16):>2}`||"
    )


@bot.tree.command(
    name="rounds",
    description="See detailed information about each round.",
)
async def rounds(interaction: discord.Interaction):
    if not bot.game.rounds:
        await interaction.response.send_message("No rounds have been played yet.")
        return
    await interaction.response.send_message(
        "\n".join(
            f"- {round.word}, {round.number} {round.scores()}"
            for round in bot.game.rounds
        )
    )


@bot.tree.command(
    name="scores",
    description="See the current score of each player.",
)
async def scores(interaction: discord.Interaction):
    if not bot.game.scores():
        await interaction.response.send_message("No rounds have been played yet.")
        return
    await interaction.response.send_message(
        "\n".join(f"- {player}: {score}" for player, score in bot.game.scores().items())
    )


@bot.tree.command(
    name="quit",
    description="Stop running this bot.",
)
async def quit(interaction: discord.Interaction):
    words.save("words.txt")
    await interaction.response.send_message(":koala:")
    await bot.close()


bot.run()
