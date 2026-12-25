# ProcrastinatorBot

ProcrastinatorBot is a Discord bot with reminder, a banned-word filter and jokes.

## About

I built it to help manage my Discord server, learned async Python and how to keep a bot online 24/7.

## Features

1. Reminder: DMs you, or another user, after a timer.
2. Jokes: post out the jokes from JokeAPI.
3. Filter words: deletes messages that contain a banned word.
4. Roll dice: post the result of the dice rolling.
5. Flip coin: post the result of the coin flipping.
6. Encouragement: post "Keep up! Don't be lazy!" when someone writes "procrastinate".

## Commands

| Command | What it does | Example |
|---|---|---|
| `!joke` | Fetches a joke from JokeAPI | `!joke` |
| `!roll` | Roll a dice | `!roll` |
| `!flipcoin` | Flip a coin | `!flipcoin` |
| `!addBan <word>` | Add a word into the ban list | `!addBan bad` |
| `!delBan <word>` | Remove a word from the ban list | `!delBan bad` |
| `!clearBan` | Remove all words from the ban list | `!clearBan` |
| `!banWords` | Print out the list | `!banWords` |
| `/reminder <number> <seconds/minutes/hours> <message>` | DMs you after the time is up | `/reminder 10 minutes drink water.` |
| `!<reminderSec/reminderMin/reminderH> @user <message>` | Set a reminder for someone else (the bot asks how long after the command is sent.) | `!reminderMin @John meeting in 10.` |
| `--help` | Lists the commands | `--help` | 

## Tech stack

Python, discord.py, Flask, Replit Database, JokeAPI, UptimeRobot

## Getting started

1. Create a bot in the Discord Developer Portal and turn on the Message Content intent.
2. Save the bot token as an environment variable called `TOKEN`. Never put it in the code or the README.
3. Install the requirements `pip install -r requiements.txt`.
4. Run python `main.py`.

## Known limitations

- Uses `from replit import db`, so it only runs on Replit.
- Two small bugs to fix later: `!roll` uses `randrange(7)`, which can return 0. In `!delBan`, the reply line "{0.} has been deleted..." is a broken format string, so the bot errors after deleting the word.

## LICENSE

MIT