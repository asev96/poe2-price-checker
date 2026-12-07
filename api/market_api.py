from sre_compile import CATEGORY
from core.currency_converter import CurrencyConverter
from core.cache_manager import CacheManager
from core.config import CACHE_TTL, DEFAULT_LEAGUE
import requests




class MarketAPI:

    BASE_URL = "https://poe.ninja/poe2/api/economy"

    def __init__(self, league=DEFAULT_LEAGUE):
        self.league = league

        self.headers ={
            "User-Agent": "PoE2PriceChecker/0.1 (GitHub: asev96)"
        }
        self.cache = CacheManager(ttl=CACHE_TTL)
        self.data_source = None

    def get_market_data(
        self,
        category="Currency",
        force_refresh=False,
    ):
        cache_key = f"{self.league}:{category}"

        if not force_refresh:
            cached_data = self.cache.load(cache_key)

            if cached_data is not None:
                self.data_source = "Cache"
                return cached_data

        url = f"{self.BASE_URL}/exchange/current/overview"

        params = {
            "league": self.league,
            "type": category

        }
        try:
            response = requests.get(
                url,
                params=params,
                headers=self.headers,
                timeout=15

            )
            response.raise_for_status()
            data = response.json()

            if not isinstance(data, dict):
                raise ValueError("Invalid API response")

            required_keys = {"core", "lines", "items"}

            if not required_keys.issubset(data):
                raise ValueError("Incomplete API response")

            self.data_source = "Live API"
            try:
                self.cache.save(cache_key, data)

            except OSError:
                print("Warning: Unable to save cache.")
            return data

        except (requests.RequestException, ValueError):
            cached_data = self.cache.load(
                cache_key,
                allow_expired=True
            )

            if cached_data is not None:
                self.data_source = "Expired Cache"
                return cached_data
            raise



    def parse_market_data(self, data):

        item_lookup = {}

        for item in data["core"]["items"] + data["items"]:
            item_lookup[item["id"]] = item
        rates = data["core"]["rates"]
        primary = data["core"]["primary"]
        converter = CurrencyConverter(rates, primary)

        market_items = []

        for line in data["lines"]:

            item_id = line["id"]

            metadata = item_lookup.get(item_id, {})

            price = line["primaryValue"]

            sparkline = line.get("sparkline") or {}

            market_item = {
                "id": item_id,
                "name": metadata.get("name", item_id),
                "image": metadata.get("image"),
                "primary_currency": primary,
                "primary_value": price,
                "exalted_value": converter.convert(
                    price, primary, "exalted"
                ),
                "divine_value": converter.convert(
                    price, primary, "divine"
                ),
                "volume": line.get("volumePrimaryValue"),
                "price_change": sparkline.get("totalChange"),
                "history": sparkline.get("data", [])


            }

            market_items.append(market_item)
        return market_items

    def search_items(self, items, query):

        query = query.strip().lower()

        if not query:
            return []

        results = []

        for item in items:
            if query in item["name"].lower():
                results.append(item)
        return results
