# BUAS55

A standalone, English-language Telegram utility bot for @BUAS55tool_bot.

## Features
- Word & Character Counter: words, characters including spaces, non-whitespace characters, and lines.
- Calculator: two-number addition, subtraction, multiplication and division (e.g. 12 * 5).
- Unit Converter: length, mass and temperature (e.g. 5 km to m, 32 f to c).
- Three persistent menu buttons; /start, /help and /cancel work in private chats.
- Bot name, short description (About), description and commands are set on startup.
- No external redirects, advertising, user database or tracking.

## Run locally
Use Python 3.12 or newer. Install dependencies with `pip install -r requirements.txt`.
Set the environment variable BOT_TOKEN to the token from @BotFather (never commit it).
Run `python main.py`. Run offline utility tests with `python -m unittest discover -s tests -v`.

## Deploy on Render
Connect this repository (main branch) to a Python Web Service. Use:
- Build command: `pip install -r requirements.txt`
- Start command: `python main.py`
- Health check path: `/health`
- Environment variable: BOT_TOKEN (secret)
- Instance: always-on paid instance recommended; free web services can sleep, which interrupts the bot.
- One instance only. Stop any other process polling this token before deploying.

Alternatively import render.yaml as a Blueprint. It specifies an always-on starter plan (paid); check current pricing before creating it. No service is provisioned by this repository alone. The health endpoint is a process/readiness check, not an end-to-end Telegram API test.

## Before advertising
Set an original profile picture via @BotFather, deploy the bot, check its About and description, then test /start and all three tools on mobile and desktop. Keep the same genuine utility experience for all users at all times. Use ads that accurately describe these tools and target matching English-language audiences. Telegram alone decides approval. See https://ads.telegram.org/guidelines.
