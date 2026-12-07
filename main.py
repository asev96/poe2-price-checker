import requests

from api.market_api import MarketAPI



def main():
    print("=============================")
    print("Path of Exile 2 Price Checker")
    print("=============================")

    api = MarketAPI(league="Standard")

    try:
        print("\nRetreieving market data...")

        data = api.get_market_data("Currency")

        items = api.parse_market_data(data)

        print(f"Loaded {len(items)} items.")

    except requests.RequestException as error:
        print(f"Unable to get market dad: {error}")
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






if __name__=="__main__":
    main()
