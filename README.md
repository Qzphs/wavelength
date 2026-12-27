Discord bot for playing [Wavelength](https://www.wavelength.zone/).


## Run this code

On the GitHub page, click the green **Code** button, then click
**Download ZIP**. Unzip this on your computer.

Run `bot.py`.

You might need to sync bot commands if you notice that slash commands are not working. To do this, open a terminal in the folder containing `bot.py`, then run the following command.

Windows:

```
py bot.py --sync
```

macOS:

```
python3 bot.py --sync
```

Everyone using the bot (including you) also needs to restart/refresh Discord on their side.

## Bot commands

This bot uses slash commands. It also responds to regular messages with a `.` prefix, e.g. `.reroll`.

| Command  | Description                                                 |
| -------- | ----------------------------------------------------------- |
| reroll   | Get a random word and a (spoilered) number from 0 to 100.   |
| reroll2d | Get two random words and a (spoilered) number from 1 to 16. |
| rounds   | See detailed information about each round.                  |
| scores   | See the current score of each player.                       |
| quit     | Stop running this bot.                                      |
