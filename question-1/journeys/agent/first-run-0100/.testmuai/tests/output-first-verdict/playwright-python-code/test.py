import os
import testmu
from testmu import expect, var, set_var
from playwright.async_api import Page

testmu.configure(
    build="718d15c7-ac56-4b4e-9ae4-43f645742083",
    name="Extract Titles and Prices of First Three Books",
    tc_id="TC-52",
    network=os.getenv("NETWORK", "false").lower() == "true",
    variables={"first_book_title": "A Light in the Attic", "first_book_price": "\u00a351.77", "second_book_title": "Tipping the Velvet", "second_book_price": "\u00a353.74", "third_book_title": "Soumission", "third_book_price": "\u00a350.10"},
    auto_heal_version="AH2",
    default_action_timeout_ms=60000,
    default_navigation_timeout_ms=60000,
    kane_run_v4=True,
)

@testmu.test
async def test(page: Page):
    async with testmu.step('Navigate to https://books.toscrape.com/', instruction_id='1c5ed63a-fc4f-43d5-9d20-7af1b8e4254a'):
        await page.goto("https://books.toscrape.com/")
    
    async with testmu.step('Reading the first book title from the product list'):
        set_var('first_book_title', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {180: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (el(180).getAttribute('title') || el(180).textContent.trim());\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:role=link[name="A Light in the ..."i]'], query='the title of the first book listed on the page', expected_value='', needs_unit_conversion=False, operator='equals', transforms=['strip'], condition='the title of the first book listed on the page is saved as {{first_book_title}}'))
    
    async with testmu.step('Reading the first book price from the product list'):
        set_var('first_book_price', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {182: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (el(182).textContent.trim());\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="£51.77"i'], query='the price of the first book listed on the page', expected_value='', needs_unit_conversion=False, operator='equals', transforms=['strip'], condition='the price of the first book listed on the page is saved as {{first_book_price}}'))
    
    async with testmu.step('Reading the second book title from the product list'):
        set_var('second_book_title', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {192: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (el(192).getAttribute('title') || el(192).textContent.trim());\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="Tipping the Velvet"i'], query='the title of the second book listed on the page', expected_value='', needs_unit_conversion=False, operator='equals', transforms=['strip'], condition='the title of the second book listed on the page is saved as {{second_book_title}}'))
    
    async with testmu.step('Reading the second book price from the product list'):
        set_var('second_book_price', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {194: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (el(194).textContent.trim());\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="£53.74"i'], query='the price of the second book listed on the page', expected_value='', needs_unit_conversion=False, operator='equals', transforms=['strip'], condition='the price of the second book listed on the page is saved as {{second_book_price}}'))
    
    async with testmu.step('Reading the third book title from the product list'):
        set_var('third_book_title', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {204: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (el(204).getAttribute('title') || el(204).textContent.trim());\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="Soumission"i'], query='the title of the third book listed on the page', expected_value='', needs_unit_conversion=False, operator='equals', transforms=['strip'], condition='the title of the third book listed on the page is saved as {{third_book_title}}'))
    
    async with testmu.step('Reading the third book price from the product list'):
        set_var('third_book_price', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {206: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (el(206).textContent.trim());\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="£50.10"i'], query='the price of the third book listed on the page', expected_value='', needs_unit_conversion=False, operator='equals', transforms=['strip'], condition='the price of the third book listed on the page is saved as {{third_book_price}}'))


if __name__ == "__main__":
    testmu.run(test)