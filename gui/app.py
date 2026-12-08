
import customtkinter as ctk
import threading
import queue
import requests
from typing_extensions import ItemsView
from api.market_api import MarketAPI
from core.config import ITEM_CATEGORIES
from core.price_analyzer import PriceAnalyzer
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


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

        self.loading = False
        self.result_queue = queue.Queue()
        self.selected_item = None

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
        self.after(100, self.process_queue)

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

        self.category_menu = ctk.CTkOptionMenu(
            controls,
            values=list(self.categories.keys()),
            variable=self.category_var,
            command=self.change_category,
            fg_color="#353535",
            button_color="#927442"
        )

        self.category_menu.grid(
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

        self.refresh_button = ctk.CTkButton(
            controls,
            text="Refresh",
            width=100,
            fg_color="#927442",
            hover_color="#AD905B",
            command=lambda: self.load_market_data(
                force_refresh=True
            )
        )

        self.refresh_button.grid(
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

        self.details_frame = ctk.CTkScrollableFrame(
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


        self.chart_frame = ctk.CTkFrame(
            self.details_frame,
            fg_color="#1B1B1B"
        )

        self.chart_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.figure = Figure(
            figsize=(6, 3),
            dpi=100,
            facecolor="#1B1B1B"
        )

        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self.chart_frame
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.draw_chart([])




    def draw_chart(self, prices, currency=""):

        self.ax.clear()

        self.ax.set_facecolor("#1B1B1B")

        self.ax.tick_params(
            colors="#AAAAAA",
            labelsize=9
        )

        for spine in self.ax.spines.values():

            spine.set_color("#444444")

        if not prices:

            self.ax.text(
                0.5,
                0.5,
                "No historical price data",
                transform=self.ax.transAxes,
                ha="center",
                va="center",
                color="#AAAAAA"
            )

            self.ax.set_xticks([])
            self.ax.set_yticks([])

            self.canvas.draw_idle()

            return

        samples = list(
            range(1, len(prices) + 1)
        )

        average = sum(prices) / len(prices)

        self.ax.plot(
            samples,
            prices,
            color="#C5A66A",
            linewidth=2,
            marker="o",
            markersize=4,
            label="Estimated Price"
        )

        self.ax.fill_between(
            samples,
            prices,
            min(prices),
            color="#C5A66A",
            alpha=0.12
        )

        self.ax.axhline(
            average,
            color="#888888",
            linestyle="--",
            linewidth=1,
            label="Average Price"
        )

        self.ax.set_title(
            "Historical Market Price",
            color="#C5A66A",
            fontsize=12
        )

        self.ax.set_xlabel(
            "Historical Sample",
            color="#AAAAAA"
        )

        self.ax.set_ylabel(
            f"Price ({currency})",
            color="#AAAAAA"
        )

        self.ax.grid(
            alpha=0.15,
            linestyle="--"
        )

        self.ax.legend(
            facecolor="#252525",
            edgecolor="#444444",
            labelcolor="#DDDDDD",
            fontsize=8
        )

        self.figure.tight_layout()

        self.canvas.draw_idle()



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

        if self.loading:
            return

        self.loading = True

        category = self.categories[
            self.category_var.get()
        ]

        self.status_label.configure(
            text="Retrieving market data..."
        )

        self.refresh_button.configure(
            state="disabled",
            text="Loading..."
        )

        self.category_menu.configure(
            state="disabled"
        )

        worker = threading.Thread(
            target=self.fetch_market_data,
            args=(category, force_refresh),
            daemon=True
        )

        worker.start()



    def change_category(self, choice):

        self.items = []

        self.search_var.set("")

        self.filter_items()

        self.clear_item_details()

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

        self.selected_item = item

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

        self.draw_chart(
            analysis["historical_prices"],
            currency
        )

    def clear_item_details(self):

        self.selected_item = None

        self.details_title.configure(
            text="Select an item"
        )

        self.details_text.configure(
            text=""
        )

        self.draw_chart([])



    def fetch_market_data(self, category, force_refresh):

        try:

            data = self.api.get_market_data(
                category,
                force_refresh=force_refresh
            )

            items = self.api.parse_market_data(data)

            self.result_queue.put({
                "success": True,
                "items": items,
                "source": self.api.data_source
            })

        except Exception as error:

            self.result_queue.put({
                "success": False,
                "error": str(error)
            })



    def process_queue(self):

        try:
            result = self.result_queue.get_nowait()

            self.loading = False

            self.refresh_button.configure(
                state="normal",
                text="Refresh"
            )

            self.category_menu.configure(
                state="normal"
            )

            if not result["success"]:

                self.items = []
                self.filter_items()
                self.clear_item_details()

                self.status_label.configure(
                    text=f"Error: {result['error']}"
                )

                return

            selected_name = (
                self.selected_item["name"]
                if self.selected_item
                else None
            )

            self.items = result["items"]

            self.filter_items()

            self.status_label.configure(
                text=(
                    f"Loaded {len(self.items)} items | "
                    f"Data source: {result['source']}"
                )
            )

            if selected_name:

                updated_item = next(
                    (
                        item for item in self.items
                        if item["name"] == selected_name
                    ),
                    None
                )

                if updated_item:
                    self.show_item_details(updated_item)
                else:
                    self.clear_item_details()

        except queue.Empty:
            pass

        finally:
            self.after(100, self.process_queue)
