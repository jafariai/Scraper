import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


BASE_URL = "https://www.kalasanati.com"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/127.0.0.0 Safari/537.36"
    )
}


def fetch_soup(url: str) -> BeautifulSoup:
    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()
    return BeautifulSoup(response.content, "lxml")


def extract_similar_products(soup: BeautifulSoup) -> list[dict[str, str]]:
    """
    Extract similar products from the new slider/tab structure.

    Returns list of dicts: title, href, price, status
    """
    # New section root: <li class="__similar-products ...">
    similar_section = soup.select_one("li.__similar-products")
    if not similar_section:
        return []

    items = []
    for product in similar_section.select("a.product-box__item"):
        title_el = product.select_one(".product-box__title span")
        price_el = product.select_one(".product-box__new-price span")
        status_el = product.select_one(".product-box__status")

        title = title_el.get_text(strip=True) if title_el else ""
        href = urljoin(BASE_URL, product.get("href", ""))
        price = price_el.get_text(strip=True) if price_el else "تماس بگیرید"
        status = status_el.get_text(strip=True) if status_el else ""

        if title:
            items.append(
                {
                    "title": title,
                    "href": href,
                    "price": price,
                    "status": status,
                }
            )

    return items


def main() -> None:
    print("=" * 50)
    print("KALASANATI PRO SCRAPER")
    print("=" * 50)

    url = input("\nURL محصول را وارد کنید: ").strip()
    if not url:
        return

    try:
        soup = fetch_soup(url)
        print("✅ صفحه با موفقیت دریافت شد.\n")
    except Exception as exc:
        print(f"❌ خطا در اتصال: {exc}")
        return

    similar_products = extract_similar_products(soup)
    if not similar_products:
        print("⚠️ هیچ محصول مشابهی در این صفحه پیدا نشد.")
        return

    print("🔄 محصولات مشابه:")
    for idx, product in enumerate(similar_products, 1):
        print(f"{idx}. {product['title']}")
        print(f"   لینک: {product['href']}")
        print(f"   قیمت: {product['price']} | وضعیت: {product['status']}")


if __name__ == "__main__":
    main()
