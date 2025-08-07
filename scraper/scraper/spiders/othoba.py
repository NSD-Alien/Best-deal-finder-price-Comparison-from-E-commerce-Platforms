import re
import scrapy
from shops.models import Shop
from scraper.scraper.items import ProductItem, SearchResultItem


class OthobaProductSpider(scrapy.Spider):
    name = "othoba_product"
    allowed_domains = ["othoba.com"]

    def start_requests(self):
        url = getattr(self, "url", None)
        if not url:
            self.log(
                "No URL provided. Use -a url='https://www.othoba.com/product-name' to search."
            )
            return
        yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        self.logger.info(f"Scraped data: URL={response.url}")
        print(response.url)

        # Extract data
        name = response.css(".product-title::text").get().strip()
        store = Shop.objects.get(name="Othoba")
        price = self.clean_price(
            response.css(".product-divider+.prices span::text").get()
        )
        stock = (
            True
            if response.css(".add-to-cart-panel span::text").get().lower()
            == "Add To Cart"
            else False
        )

        # Create item
        item = ProductItem(
            name=name,
            store_id=store.id,
            price=price,
            stock=stock,
            url=response.url,
            rating=0,
            image_src=response.css(".product-image img::attr(src)").get(),
            description=response.css("section.description::text").get(),
            # overview=response.css("div.short-description ul::text").get()
            overview=self.clean_text_list(
                response.css(".short-description ul li::text").getall()
            ),
        )

        self.logger.info(f"Created item with data: {item}")
        yield item

    def clean_text_list(self, text_list):
        """Clean and join a list of text fragments."""
        if text_list:
            return " ".join(text.strip() for text in text_list if text.strip())
        return None

    def clean_price(self, price_str):
        """Clean the price string and return an integer value."""
        if price_str:
            cleaned_price = re.sub(r"\D", "", price_str.strip())
            return int(cleaned_price) if cleaned_price else None
        return None


class OthobaSpider(scrapy.Spider):
    name = "othoba"
    allowed_domains = ["othoba.com"]

    def start_requests(self):
        search_term = getattr(self, "search_term", None)
        if not search_term:
            self.log(
                "No search term provided. Use -a search_term='product_name' to search."
            )
            return

        self.search_words = search_term.lower().split()
        search_url = (
            f"https://www.othoba.com/ts/search/{search_term}?t=t&q={search_term}"
        )
        yield scrapy.Request(url=search_url, callback=self.parse)

    def parse(self, response):
        products = response.css("div.product-wrap.dl-all-product-from-pages")
        store = Shop.objects.get(name="Othoba")
        product_count = 0

        for product in products:
            if product_count >= 2:
                break

            title_element = product.css(".product-name a::text").get()
            if not title_element or not self.title_contains_search_words(
                title_element.strip()
            ):
                continue

            raw_price = product.css(
                "div .product-details .new-price.dl-new-price-product::text"
            ).get()
            cleaned_price = self.clean_price(raw_price)

            item = SearchResultItem(
                search_id=self.search_obj.id,
                title=title_element.strip(),
                price=cleaned_price,
                url=response.urljoin(product.css(".product-name a::attr(href)").get()),
                store_id=store.id,
                stock=True,
                rating=0,
            )
            product_count += 1
            yield item

    def title_contains_search_words(self, title):
        """Check if all search words are present in the title."""
        title_lower = title.lower()
        return all(word in title_lower for word in self.search_words)

    def clean_price(self, price_str):
        """Clean the price string and return an integer value."""
        if price_str:
            cleaned_price = re.sub(r"\D", "", price_str.strip())
            return int(cleaned_price) if cleaned_price else None
        return None
