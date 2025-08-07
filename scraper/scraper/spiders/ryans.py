import re
import scrapy
from shops.models import Shop
from scraper.scraper.items import ProductItem, SearchResultItem


class RyansProductSpider(scrapy.Spider):
    name = "ryans_product"
    allowed_domains = ["ryans.com"]

    def start_requests(self):
        url = getattr(self, "url", None)
        if not url:
            self.log(
                "No URL provided. Use -a url='https://www.ryans.com/product-name' to search."
            )
            return
        yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        self.logger.info(f"Scraped data: URL={response.url}")
        print(response.url)
        
        # Extract data
        name = response.css("div.product_content h1::text").get().strip()
        print(name)
        store = Shop.objects.get(name="Ryans")
        print(store)
        price = self.clean_price(
            response.css("div.price-block .new-sp-text::text").get()
        )
        print(price)
        stock = (
            True
            # if response.css("tn details-cart-btn::text")
            # .get()
            # .lower()
            # == "Add to Cart"
            # else True
        )
        print(stock)
        
        # Create item
        item = ProductItem(
            name=name,
            store_id=store.id,
            price=price,
            stock=stock,
            url=response.url,
            rating=0,
            image_src=response.css("img.slideshow-items.active::attr(src)").get(),
            description=self.clean_text_list(response.css(".card-body.details-tab::text").getall()),
            # overview=response.css(".overview div ul li::text").getall()
            # description=self.clean_text_list(response.xpath("//div[4]/div/div/div[2]/div/div//text()").getall()),
            overview=self.clean_text_list(response.css(".overview div ul li::text").getall()),
            # Alternative using XPath:
            # overview=self.clean_text_list(response.xpath("//div[@class='short-desc-attr']//li/text()").getall())
        )

        
        self.logger.info(f"Created item with data: {item}")
        yield item
    
    def clean_text_list(self, text_list):
        """Clean and join a list of text fragments."""
        if text_list:
            return ' '.join(text.strip() for text in text_list if text.strip())
        return None
    
    def clean_price(self, price_str):
        """Clean the price string and return an integer value."""
        if price_str:
            cleaned_price = re.sub(r"\D", "", price_str.strip())
            return int(cleaned_price) if cleaned_price else None
        return None


class RyansSpider(scrapy.Spider):
    name = "ryans"
    allowed_domains = ["ryans.com"]

    def start_requests(self):
        search_term = getattr(self, "search_term", None)
        if not search_term:
            self.log(
                "No search term provided. Use -a search_term='product_name' to search."
            )
            return

        self.search_words = search_term.lower().split()
        search_url = f"https://www.ryans.com/search?q={search_term}"
        yield scrapy.Request(url=search_url, callback=self.parse)

    def parse(self, response):
        products = response.css("div.category-single-product")
        store = Shop.objects.get(name="Ryans")
        product_count = 0

        for product in products:
            if product_count >= 2:
                break

            title_element = product.css(".card-body .grid-view-text a::text").get()
            if not title_element or not self.title_contains_search_words(title_element.strip()):
                continue

            raw_price = product.css("div.card-body .pr-text::text").get()
            cleaned_price = self.clean_price(raw_price)

            item = SearchResultItem(
                search_id=self.search_obj.id,
                title=title_element.strip(),
                price=cleaned_price,
                url=response.urljoin(product.css("div.image-box a::attr(href)").get()),
                store_id=store.id,
                stock=bool(cleaned_price and cleaned_price > 0),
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
