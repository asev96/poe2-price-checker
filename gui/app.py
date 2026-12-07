
import customtkinter as ctk
import requests

from api.market_api import MarketAPI
from core.config import ITEM_CATEGORIES
from core.price_analyzer import PriceAnalyzer


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class PriceCheckerApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Path of Exile 2 Price Checker")
        self.geometry("1100x700")
        self.minsize(850, 550)

        self.configure(fg_color="#121212")

        self.api = MarketAPI()
        self.items = []

        self.categories = {
            category[0]: category[1]
            for category in ITEM_CATEGORIES.values()
        }

        self.category_var = ctk.StringVar(
            value="Currency"
        )

        self.search_var = ctk.StringVar()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.create_header()
        self.create_controls()
        self.create_content()
        self.create_status_bar()

        self.after(100, self.load_market_data)


    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=15
        )

        title = ctk.CTkLabel(
            header,
            text="Path of Exile II Price Checker",
            font=("Arial", 28, "bold"),
            text_color="#C5A66A"
        )

        title.pack(side="left")

        version = ctk.CTkLabel(
            header,
            text="v0.1.0",
            text_color="#888888"
        )

        version.pack(side="right")


    def create_controls(self):

        controls = ctk.CTkFrame(
            self,
            fg_color="#1B1B1B"
        )

        controls.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 10)
        )

        controls.grid_columnconfigure(1, weight=1)

        category_menu = ctk.CTkOptionMenu(
            controls,
            values=list(self.categories.keys()),
            variable=self.category_var,
            command=self.change_category,
            fg_color="#353535",
            button_color="#927442"
        )

        category_menu.grid(
            row=0,
            column=0,
            padx=10,
            pady=10
        )

        search_entry = ctk.CTkEntry(
            controls,
            textvariable=self.search_var,
            placeholder_text="Search for an item...",
            height=35
        )

        search_entry.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=10,
            pady=10
        )

        self.search_var.trace_add(
            "write",
            self.filter_items
        )

        refresh_button = ctk.CTkButton(
            controls,
            text="Refresh",
            width=100,
            fg_color="#927442",
            hover_color="#AD905B",
            command=lambda: self.load_market_data(
                force_refresh=True
            )
        )

        refresh_button.grid(
            row=0,
            column=2,
            padx=10,
            pady=10
        )


    def create_content(self):

        content = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        content.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=20,
            pady=10
        )

        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        self.item_list = ctk.CTkScrollableFrame(
            content,
            label_text="Market Items",
            fg_color="#1B1B1B"
        )

        self.item_list.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10)
        )

        self.details_frame = ctk.CTkFrame(
            content,
            fg_color="#1B1B1B"
        )

        self.details_frame.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.details_title = ctk.CTkLabel(
            self.details_frame,
            text="Select an item",
            font=("Arial", 24, "bold"),
            text_color="#C5A66A"
        )

        self.details_title.pack(
            anchor="w",
            padx=20,
            pady=20
        )

        self.details_text = ctk.CTkLabel(
            self.details_frame,
            text="Item information will appear here.",
            font=("Arial", 16),
            justify="left",
            anchor="w"
        )

        self.details_text.pack(
            anchor="w",
            padx=20,
            pady=10
        )


    def create_status_bar(self):

        self.status_label = ctk.CTkLabel(
            self,
            text="Ready",
            text_color="#999999",
            anchor="w"
        )

        self.status_label.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=10
        )


    def load_market_data(self, force_refresh=False):

        category = self.categories[
            self.category_var.get()
        ]

        self.status_label.configure(
            text="Retrieving market data..."
        )

        self.update_idletasks()

        try:

            data = self.api.get_market_data(
                category,
                force_refresh=force_refresh
            )

            self.items = self.api.parse_market_data(
                data
            )

            self.filter_items()

            self.status_label.configure(
                text=(
                    f"Loaded {len(self.items)} items | "
                    f"Data source: {self.api.data_source}"
                )
            )

        except (requests.RequestException, ValueError) as error:

            self.items = []
            self.filter_items()

            self.status_label.configure(
                text=f"Unable to load market data: {error}"
            )

    def change_category(self, choice):

        self.search_var.set("")

        self.details_title.configure(
            text="Select an item"
        )

        self.details_text.configure(text="")

        self.load_market_data()


    def filter_items(self, *args):

        query = self.search_var.get().strip().lower()

        filtered_items = [
            item for item in self.items
            if query in item["name"].lower()
        ]

        self.display_items(filtered_items)

    def display_items(self, items):

        for widget in self.item_list.winfo_children():

            widget.destroy()

        if not items:

            label = ctk.CTkLabel(
                self.item_list,
                text="No items found."
            )

            label.pack(pady=10)

            return

        for item in items:

            button = ctk.CTkButton(
                self.item_list,
                text=item["name"],
                anchor="w",
                fg_color="#292929",
                hover_color="#493D29",
                command=lambda selected=item:
                    self.show_item_details(selected)
            )

            button.pack(
                fill="x",
                padx=5,
                pady=3
            )


    def show_item_details(self, item):

        analyzer = PriceAnalyzer(item)

        analysis = analyzer.analyze()

        currency = item.get(
            "primary_currency",
            ""
        )

        self.details_title.configure(
            text=item["name"]
        )

        def format_price(value):

            if value is None:
                return "Unavailable"

            return f"{value:.4f} {currency}"

        volatility = analysis["volatility"]

        volatility_text = (
            f"{volatility:.2f}%"
            if volatility is not None
            else "Unavailable"
        )

        change = item.get("price_change")

        change_text = (
            f"{change:+.2f}%"
            if change is not None
            else "Unavailable"
        )

        details = (
            f"Current Price: "
            f"{format_price(analysis['current_price'])}\n\n"

            f"Price Change: {change_text}\n\n"

            f"Trend: {analysis['trend']}\n\n"

            f"Stability: {analysis['stability']}\n\n"

            f"Volatility: {volatility_text}\n\n"

            f"Average Price: "
            f"{format_price(analysis['average_price'])}\n\n"

            f"Median Price: "
            f"{format_price(analysis['median_price'])}\n\n"

            f"Highest Price: "
            f"{format_price(analysis['highest_price'])}\n\n"

            f"Lowest Price: "
            f"{format_price(analysis['lowest_price'])}"
        )

        self.details_text.configure(text=details)
