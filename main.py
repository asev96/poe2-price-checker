import requests
from core.price_analyzer import PriceAnalyzer
from core.config import ITEM_CATEGORIES
from api.market_api import MarketAPI

def select_category():
    print("\nAvailable Item Categories:")
    for key, category in ITEM_CATEGORIES.items():
        print(f"{key}. {category[0]}")

    while True:
        choice = input("\nSelect a category: ").strip()

        if choice in ITEM_CATEGORIES:
            return ITEM_CATEGORIES[choice][1]
        print("Invalid category. Try again.")



def main():
    print("=============================")
    print("Path of Exile 2 Price Checker")
    print("=============================")

    api = MarketAPI(league="Standard")
    category = select_category()

    try:
        print("\nRetreieving market data...")

        data = api.get_market_data(category)

        items = api.parse_market_data(data)

        print(f"Data source: {api.data_source}")

        print(f"Loaded {len(items)} items.")

    except (requests.RequestException, ValueError) as error:
        print(f"Unable to get market data: {error}")
        return

    while True:

        query = input("\nSearch for an item (or exit): ")

        if query.strip().lower() == "exit":
            break

        results = api.search_items(items, query)

        if not results:
            print("No matching items found.")
            continue

        for item in results:

            print("\n--------------------------")
            print(f"Item: {item['name']}")
            print(f"Chaos: {item['primary_value']:.4f}")
            print(f"Exalted: {item['exalted_value']:.4f}")
            print(f"Divine: {item['divine_value']:.4f}")



            change = item["price_change"]

            if change is not None:
                print(f"Price Change: {change:+.2f}%")

            analyzer = PriceAnalyzer(item)
            analysis = analyzer.analyze()

            print("\nMarket Analysis:")

            print(f"Trend: {analysis['trend']}")
            print(f"Stability: {analysis['stability']}")

            if analysis["volatility"] is not None:

                print(
                    f"volatility: "
                    f"{analysis['volatility']:.2f}%"
                )
            metrics = {
                "Average Price": "average_price",
                "Median Price": "median_price",
                "Highest Price": "highest_price",
                "Lowest Price": "lowest_price",
            }

            for label, key in metrics.items():
                value = analysis[key]

                if value is not None:

                    print(
                        f"{label}: {value:.4f} "
                        f"{item['primary_currency']}"
                    )







if __name__=="__main__":
    main()
