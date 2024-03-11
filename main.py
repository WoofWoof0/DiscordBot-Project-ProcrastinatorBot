import discord
from discord.ext import commands
import time
import datetime
import threading
import asyncio
import os
import requests
import json
import random
from replit import db
from server_runner import server_runner

negativeWords = ["Procrastinate", "procrastinate", "Procrastinating", "procrastinating"]

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
# set the prefix to '!'.
client = commands.Bot(command_prefix='!', intents=intents)


def get_joke():
    joke = requests.get("https://v2.jokeapi.dev/joke/Any?type=single")
    data = json.loads(joke.text)
    return ('joke category: ' + data['category'] + '\n' + data['joke'])


def manage_ban_words(action, word=None):
    banned_words = db.get("bannedWords", [])
    if action == "add":
        banned_words.append(word)
    elif action == "delete":
        banned_words = [bw for bw in banned_words if bw != word]
    elif action == "clear":
        banned_words = []
    db["bannedWords"] = banned_words
    return banned_words


def thread_remind(user, delay, message):
    time.sleep(delay)
    # schedule the asynchronous operation to run in the main event loop.
    client.loop.create_task(user.send("REMINDER : " + message))


@client.event
async def on_ready():
    print("{0.user} has awaken!".format(client))
    await client.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="YouTube"))


@client.event
async def on_member_join(self, member):
    await member.guild.system.channel.send("Welcome {0.mention} to {1.name}".format(member, member.guild))


@client.event
async def on_message(message):
    await client.process_commands(message)
    if message.author == client.user:
        return

    string = message.content

    ##########################################
    # encouraging reply function
    if any(w in string for w in negativeWords):
        await message.reply("Keep up! Don't be lazy!")

    # switch every words into upper/lower and check it from there
    if "bannedWords" in db.keys():
        if any(w in string for w in db["bannedWords"]):
            await message.delete(delay=1)

    #############################################
    # reminder function

    if string.startswith("/reminder"):
        strList = string.split()
        if strList[2] in ["seconds", "second", "sec", "secs", "s"]:
            timerSec = float(strList[1])
            await message.reply("A reminder have been set from " + str(
                message.author).upper() + ", a DM will be send to you shortly after " + strList[1] + " second(s).")
            await asyncio.sleep(timerSec)
            await message.author.send("REMINDER : " + ' '.join(strList[3:]))

        elif strList[2] in ["minutes", "minute", "min", "mins", "m"]:
            timerMin = float(strList[1]) * 60
            await message.reply("A reminder have been set from " + str(
                message.author).upper() + ", a DM will be send to you shortly after " + strList[1] + " minute(s).")
            await asyncio.sleep(timerMin)
            await message.author.send("REMINDER : " + ' '.join(strList[3:]))

        elif strList[2] in ["hour", "hours", "h"]:
            timerH = float(strList[1]) * 3600
            await message.reply("A reminder have been set from " + str(
                message.author).upper() + ", a DM will be send to you shortly after " + strList[1] + " hour(s).")
            await asyncio.sleep(timerH)
            await message.author.send("REMINDER : " + ' '.join(strList[3:]))

        else:
            await message.reply(
                "Error : Invalid input! Here's how you enter a valid command:\n\t/reminder {number} {hour(s)/minute(s)/second(s)} {sentence}.")

    #############################################
    # help command function

    if string.startswith("--help"):
        await message.reply(
            "This is an alpha version of the ProcrastonatorBot.\n--help :\n1. !joke\n\tgrabe a joke from the internet.\n2. !addBan (word that you wish to be banned in this server.)\n\te.g: /addBan your mama\n3. !delBan (word that you wish to be banned in this server.)\n\te.g: /delBan your mama\n4. !clearBan\n\tRemove all the banned words.\n5. !banWords\n\tCheck the words that currently being ban.\n6. !roll\n\troll a dice.\n7. !flipcoin\n\tflip a coin.\n8. /reminder\n\tsetting a reminder, bot will DM user a reminder based on how long of the timer.\n\te.g.\n\tuserInput : /reminder 1 hour I want to eat now.\n\toutput : REMINDER : I want to eat now.\n9. !reminder(Sec/Min/H)\n\tsetting a reminder to another user, bot will DM the user a reminder based on how long of the timer.\n\te.g.\n\tuserInput : !reminderH @userA you got to eat now.\n\toutput : Please reply me how many hour(s) you want\n\tuserInput : 1\n\toutput : A reminder have been set for userA, a DM will be send to them shortly after 1 hour(s).\n\toutput : REMINDER : you got to eat now.")


# ---------------------------------------------------------------------------------------------
##############################################
# grab a joke from the joke API

@client.command()
async def joke(ctx):
    print("on joke...")
    await ctx.send(get_joke())


##############################################
# roll a dice

@client.command()
async def roll(ctx):
    await ctx.send("you got :\t" + str(random.randrange(7)))


##############################################
# flip a coin

@client.command()
async def flipcoin(ctx):
    coin = ['head', 'tail']
    await ctx.send("you got :\t" + coin[random.randint(0, 1)])


##############################################
# adding words into the list

@client.command()
async def addBan(ctx, *, word):
    manage_ban_words("add", word)
    await ctx.send(
        "New ban word have been added into the database!\nCurrent banned words: \n" + ",".join(db["bannedWords"]))


##############################################
# remove a specific word inside the list

@client.command()
async def delBan(ctx, *, word):
    manage_ban_words("delete", word)
    await ctx.send("{0.} has been deleted from the database!".format(delBan))


##############################################
# remove every words that have been added into the list

@client.command()
async def clearBan(ctx):
    manage_ban_words("clear")
    await ctx.send("All banned words have been removed.\nCurrent banned words: \n" + ",".join(db["bannedWords"]))


##############################################
# remove the message that contain the banned words in discord

@client.command()
async def banWords(ctx):
    await ctx.send(f"Current banned words: {', '.join(db.get('bannedWords', []))}")


##############################################
# sending DM to user function

@client.command()
async def reminderSec(ctx, user: discord.Member, *, message=None):
    await ctx.reply("Please reply me how many second(s) you want")
    sec = await client.wait_for('message', check=lambda m: m.author.id == ctx.author.id)

    if sec.content.isdigit() and int(sec.content) > 0:
        await ctx.reply("A reminder have been set for " + str(
            user.name).upper() + ", a DM will be send to them shortly after " + str(sec.content) + " second(s).")
        threading.Thread(target=thread_remind, args=(user, int(sec.content), message)).start()
    else:
        print("Invalid input!")


@client.command()
async def reminderMin(ctx, user: discord.Member, *, message=None):
    await ctx.reply("Please reply me how many miniute(s) you want")
    min = await client.wait_for('message', check=lambda m: m.author.id == ctx.author.id)

    if min.content.isdigit() and int(min.content) > 0:
        m = int(min.content) * 60
        await ctx.reply("A reminder have been set for " + str(
            user.name).upper() + ", a DM will be send to them shortly after " + str(min.content) + " minute(s).")
        threading.Thread(target=thread_remind, args=(user, m, message)).start()
    else:
        print("Invalid input!")


@client.command()
async def reminderH(ctx, user: discord.Member, *, message=None):
    await ctx.reply("Please reply me how many hour(s) you want")
    hour = await client.wait_for('message', check=lambda m: m.author.id == ctx.author.id)

    if hour.content.isdigit() and int(hour.content) > 0:
        h = int(hour.content) * 3600
        await ctx.reply("A reminder have been set for " + str(
            user.name).upper() + ", a DM will be send to them shortly after " + str(hour.content) + " hour(s).")
        threading.Thread(target=thread_remind, args=(user, h, message)).start()
    else:
        print("Invalid input!")


server_runner()
client.run(os.getenv("TOKEN"))