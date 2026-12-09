# PriceWatch

PriceWatch is a Python-based price monitoring application that scrapes product information, stores price history in an SQLite database, detects price drops, and sends notifications through Telegram.

## Features

- Scrapes product information using Requests and BeautifulSoup.
- Extracts product names, prices, availability, and links.
- Stores products and price history using SQLite.
- Compares recent prices to detect price drops.
- Sends price-drop alerts through Telegram.
- Uses logging to record application activity.

## Technologies Used

- Python
- Requests
- BeautifulSoup
- SQLite3
- Python-dotenv
- Telegram Bot API
- Logging

## Project Structure

```text
PriceWatch/
├── database/
│   └── database.py
├── notifications/
│   └── notification.py
├── scraper/
│   └── scraper.py
├── logs/
├── pricewatch.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/snowalfred66-byte/PriceWatch.git
```

2. Enter the project directory:

```bash
cd PriceWatch
```

3. Create and activate a virtual environment:

```bash
python -m venv .venv
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

## Telegram Configuration

Create an `env.cfg` file in the project root:

```text
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

Never share your Telegram bot token or commit your configuration file to GitHub.

## Running the Application

Run:

```bash
python pricewatch.py
```

PriceWatch will scrape products, save their prices, compare recent records, and send a Telegram notification when a price drop is detected.

## Testing

The price-drop notification feature was tested using a simulated lower price to verify that Telegram alerts work.

## Data Source

Practice scraping is performed using [Books to Scrape](https://books.toscrape.com/).

## Author

Built as a Python learning project.
