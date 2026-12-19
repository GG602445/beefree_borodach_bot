# Befree team assistant (Telegram)

A small cloud-hosted Telegram bot for a team group. It answers only when mentioned or when someone replies to its message. The two Befree knowledge documents are loaded locally at startup.

## Deploy on Render

1. Put this folder in a private GitHub repository.
2. Copy the two `.docx` files from the project's skill `references` folder into `knowledge/` here.
3. In Render, create a Blueprint from that repository and set `TELEGRAM_BOT_TOKEN`, `OPENAI_API_KEY`, and `WEBHOOK_URL` in the service environment. `WEBHOOK_URL` is the public service URL Render assigns, including `https://`.
4. Create the Telegram bot with BotFather, disable privacy mode if it must read ordinary group messages (otherwise it only sees commands/mentions), add it to the team group, and use mentions/replies to get answers.
5. Keep the GitHub repository private and store keys only in Render environment variables. Never commit tokens to the repo.

The bot does not publish to social accounts or execute ad campaigns. A teammate should review generated content before use.
