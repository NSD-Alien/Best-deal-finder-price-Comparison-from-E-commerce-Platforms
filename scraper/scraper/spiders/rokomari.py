import re
import scrapy
from shops.models import Shop
from scraper.scraper.items import ProductItem, SearchResultItem


class RokomariProductSpider(scrapy.Spider):
    name = "rokomari_product"
    allowed_domains = ["rokomari.com"]

    def start_requests(self):
        url = getattr(self, "url", None)
        if not url:
            self.log(
                "No URL provided. Use -a url='https://www.rokomari.com/product-name' to search."
            )
            return
        yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        self.logger.info(f"Scraped data: URL={response.url}")
        print(response.url)
        
        # Extract data
        name = response.css("h1.title::text").get().strip()
        store = Shop.objects.get(name="Rokomari")
        price = self.clean_price(
            response.css("#js--price-div .sell-price::text").get()
        )
        stock = (
            True
            if response.css("#js--details-btn-area a span::text").get().lower() == "Add to Cart"
            else False
        )
        
        
        # Create item
        item = ProductItem(
            name=name,
            store_id=store.id,
            price=price,
            stock=stock,
            url=response.url,
            rating=self.extract_rating(response),
            image_src=response.css("#js--product-image img::attr(src)").get(),
            description=response.css("div.summary p::text").get(),
            overview=response.css("#js--price-div+div ul::text").get()
        )
        
        self.logger.info(f"Created item with data: {item}")
        yield item

    def clean_price(self, price_str):
        """Clean the price string and return an integer value."""
        if price_str:
            cleaned_price = re.sub(r"\D", "", price_str.strip())
            return int(cleaned_price) if cleaned_price else None
        return None


class RokomariSpider(scrapy.Spider):
    name = "rokomari"
    allowed_domains = ["rokomari.com"]

    def start_requests(self):
        search_term = getattr(self, "search_term", None)
        if not search_term:
            self.log(
                "No search term provided. Use -a search_term='product_name' to search."
            )
            return

        self.search_words = search_term.lower().split()
        search_url = f"https://www.rokomari.com/search?term={search_term}&search_type=ALL"
        yield scrapy.Request(url=search_url, callback=self.parse)

    def parse(self, response):
        products = response.css("div.books-wrapper__item")
        store = Shop.objects.get(name="Rokomari")
        product_count = 0

        for product in products:
            if product_count >= 2:
                break

            title_element = product.css("div.books-wrapper__item .book-title::text").get()
            if not title_element or not self.title_contains_search_words(title_element.strip()):
                continue

            raw_price = product.css("div.books-wrapper__item .book-price::text").get()
            cleaned_price = self.clean_price(raw_price)

            item = SearchResultItem(
                search_id=self.search_obj.id,
                title=title_element.strip(),
                price=cleaned_price,
                url=response.urljoin(product.css("div.home-details-btn-wrapper a::attr(href)").get()),
                store_id=store.id,
                stock=bool(cleaned_price and cleaned_price > 0),
                rating=self.extract_rating(product),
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
