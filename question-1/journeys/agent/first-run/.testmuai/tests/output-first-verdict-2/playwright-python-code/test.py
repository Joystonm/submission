import os
import testmu
from testmu import expect, var, set_var
from playwright.async_api import Page

testmu.configure(
    build="79ac4910-fd16-4a88-b42a-904972c06cb8",
    name="Retrieve Titles and Prices of First Three Books",
    tc_id="TC-56",
    network=os.getenv("NETWORK", "false").lower() == "true",
    variables={"first_three_book_titles_and_prices": "[{\"title\":\"A Light in the Attic\",\"price\":\"\u00a351.77\"},{\"title\":\"Tipping the Velvet\",\"price\":\"\u00a353.74\"},{\"title\":\"Soumission\",\"price\":\"\u00a350.10\"}]"},
    auto_heal_version="AH2",
    default_action_timeout_ms=60000,
    default_navigation_timeout_ms=60000,
    kane_run_v4=True,
)

@testmu.test
async def test(page: Page):
    async with testmu.step('Navigate to https://books.toscrape.com/', instruction_id='f4b82ba4-9ea7-40a3-bbc0-306a1ad674ac'):
        await page.goto("https://books.toscrape.com/")
    
    async with testmu.step('Extracting the titles and prices of the first three books'):
        set_var('first_three_book_titles_and_prices', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {173: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (JSON.stringify(Array.from(el(173).querySelectorAll(':scope > li'), li => ({title: li.querySelector('h3 a').getAttribute('title') || li.querySelector('h3 a').innerText.trim(), price: li.querySelector('.price_color').innerText.trim()})).slice(0, 3)));\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="A Light in the ... £51.77 In stock Add to basket Tipping the Velvet £53.74 In"i'], query='the titles and prices of the first three book cards in the product list', expected_value='', needs_unit_conversion=False, operator='equals', transforms=['strip'], condition='The titles and prices of the first three books listed on the page are saved as {{first_three_book_titles_and_prices}}.'))


if __name__ == "__main__":
    testmu.run(test)