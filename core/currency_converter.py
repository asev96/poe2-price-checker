


class CurrencyConverter:

    def __init__(self, rates, primary_currency):

        self.rates = rates.copy()
        self.primary_currency = primary_currency

        self.rates[primary_currency] = 1.0

    def convert(self, amount, from_currency, to_currency):

        from_currency = from_currency.lower()
        to_currency = to_currency.lower()

        if from_currency not in self.rates:
            raise ValueError(
                f"Unsupported currency: {from_currency}"
            )
        if to_currency not in self.rates:
            raise ValueError(
                f"Unsupported currency: {to_currency}"
            )

        if amount < 0:
            raise ValueError("Amount cannot be negative")

        primary_value = amount / self.rates[from_currency]

        return primary_value * self.rates[to_currency]

    def get_supported_currencies(self):
        return list(self.rates.keys())

    def convert_all(self, amount, from_currency):

        results = {}

        for currency in self.rates:
           results[currency] = self.convert(
               amount,
               from_currency,
               currency
           )

        return results
