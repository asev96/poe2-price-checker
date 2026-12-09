
# Path of Exile 2 Price Checker

A Python desktop application that retrieves, analyzes, and visualizes Path of Exile 2 market data using the poe.ninja API. The application provides item valuations, currency conversion, market statistics, and historical price charts through a graphical user interface.

![Demo of Price Checker](price_checker.gif)



## Quick Start

Ensure Python 3.14, uv, and Tkinter are installed.

```bash
git clone https://github.com/asev96/poe2-price-checker.git
cd poe2-price-checker
uv sync
uv run run_gui.py
```
Select a market category, search for an item, and view its current valuation, market statistics, and historical price chart.


## Features

- Market data retrieval through the poe.ninja API
- Dynamic item searching and category filtering
- Currency conversion engine
- Historical price charts using Matplotlib
- Price trend, volatility, and stability analysis
- Average, median, highest, and lowest price calculations
- Local JSON caching with automatic expiration
- Expired cache fallback during API failures
- Multithreaded API requests for a responsive interface
- Desktop GUI and command-line interface
- Automated unit testing with Pytest

## Technologies

- Python
- CustomTkinter
- Matplotlib
- Requests
- REST APIs and JSON
- Threading and Queue
- Pytest
- uv
- Git and GitHub

## Project Structure

```text
poe2-price-checker/
├── api/
│   └── market_api.py
├── core/
│   ├── cache_manager.py
│   ├── config.py
│   ├── currency_converter.py
│   └── price_analyzer.py
├── gui/
│   └── app.py
├── tests/
├── main.py
├── run_gui.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## Installation

Requires Python 3.14, uv, and Tkinter support.

```bash
git clone https://github.com/asev96/poe2-price-checker.git
cd poe2-price-checker
uv sync
```

## Usage

Launch the desktop application:

```bash
uv run run_gui.py
```

Launch the command-line interface:

```bash
uv run main.py
```

Run automated tests:

```bash
uv run pytest -v
```

## Architecture

The application uses a modular architecture that separates API communication, business logic, caching, and graphical presentation.

Background threads handle network requests, while a thread-safe queue transfers results to the main application thread. Local caching reduces unnecessary API requests and provides fallback data when the API is unavailable.


## Data Source

Market data is provided by [poe.ninja](https://poe.ninja/poe2). Historical prices are reconstructed estimates and may differ from actual in-game transactions.


## Motivation

As a computer programming graduate and Path of Exile 2 player, I wanted to combine my interest in gaming with practical software development. This project provides a way to simplify item valuation and market analysis while strengthening my skills in Python, API integration, multithreading, data visualization, and application architecture.





## Contributing

Contributions, bug reports, and feature suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Run the automated tests using `uv run pytest`.
5. Commit and push your changes.
6. Submit a pull request describing your changes.

Please follow the existing project structure, maintain readable code, and include unit tests when introducing new functionality.



## Author

Anthony Severino

Syracuse University | Computer Programming

[GitHub](https://github.com/asev96)

## Disclaimer

This is an independent software development project and is not affiliated with Grinding Gear Games or poe.ninja.

