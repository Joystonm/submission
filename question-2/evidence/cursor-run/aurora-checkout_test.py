import os
import testmu
from testmu import expect, var, set_var
from playwright.async_api import Page

testmu.configure(
    build="2083b968-1912-4093-9473-9d5d19426119",
    name="Place Order for Alpine Lamp",
    tc_id="TC-57",
    network=os.getenv("NETWORK", "false").lower() == "true",
    variables={"order_id_shown": "true", "total_charged_shown": "true"},
    auto_heal_version="AH2",
    default_action_timeout_ms=60000,
    default_navigation_timeout_ms=60000,
    kane_run_v4=True,
)

@testmu.test
async def test(page: Page):
    async with testmu.step('Navigate to http://127.0.0.1:8787/', instruction_id='92d4fc78-9b1d-45ed-b367-87bde5bee8c7'):
        await page.goto("http://127.0.0.1:8787/")
    
    async with testmu.step('Clicking Add to cart for the Alpine Lamp', instruction_id='890d0fa5-1fd5-47db-baa0-efe53a12f547'):
        _loc_1 = page.locator("div >> internal:has-text=\"Alpine Lamp £34.00 In stock — 7 left Add to cart\"i >> internal:role=button")
        
        await _loc_1.click()
    
    async with testmu.step('Clicking Go to cart button', instruction_id='5d4f7c5a-9070-4265-b760-4f040a677dbe'):
        _loc_2 = page.locator("internal:role=button[name=\"Go to cart\"i]")
        
        await _loc_2.click()
    
    async with testmu.step('Clicking Checkout in the cart totals section below Alpine Lamp', instruction_id='166965b9-dead-498e-a3b3-2b356b8ca206'):
        _loc_3 = page.locator("internal:role=button[name=\"Checkout\"i]")
        
        await _loc_3.click()
    
    async with testmu.step('Waiting for the plan to finish entering the email and delivery address', instruction_id='98b38435-06a1-4919-b428-b745c0202fb8'):
        await page.wait_for_timeout(1000)
    
    async with testmu.step('Type "sam@example.com" into "Email"', instruction_id='1d3ecf5a-b92d-4353-9f4b-abbbbccf6b1c'):
        element_0 = page.locator("internal:role=textbox[name=\"Email\"i]")
        
        await testmu.fill(element_0, "sam@example.com")
    
    async with testmu.step('Type "1 Harbour Road Bristol" into "Delivery address"', instruction_id='c419a162-5c11-4412-89f9-c08bdd617b0a'):
        element_1 = page.locator("internal:role=textbox[name=\"Delivery address\"i]")
        
        await testmu.fill(element_1, "1 Harbour Road Bristol")
    
    async with testmu.step('Waiting for checkout contact details to be entered', instruction_id='6db3ba70-bd30-40ae-ba7b-2e984229541d'):
        await page.wait_for_timeout(200)
    
    async with testmu.step('Clicking Place order button in the checkout form', instruction_id='d6c08494-2638-4c9f-84d8-8cd7ccffed1b'):
        _loc_4 = page.locator("internal:role=button[name=\"Place order\"i]")
        
        await _loc_4.click()
    _condition_met = False
    _until_retries = 0
    while _until_retries < 10:
        print(f"[until-loop] iteration {_until_retries + 1}/10")
        async with testmu.step('Waiting for the order confirmation page to load', instruction_id='a468eefb-67e5-478d-802a-4542b1ac0549'):
            await page.wait_for_timeout(500)
        await page.wait_for_timeout(500)
        if await testmu.check_until_condition(page, "the heading 'Order confirmed' is visible"):
            _condition_met = True
            break
        _until_retries += 1
    set_var("__result__", {"condition_met": _condition_met, "retries": _until_retries + 1})
    
    async with testmu.step('Checking whether the order ID is shown'):
        set_var('order_id_shown', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {5: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (/AUR-\\d+/.test(el(5).innerText));\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="Order AUR-8312. A receipt is"i'], query='whether the order ID is present in the order confirmation paragraph', expected_value='true', needs_unit_conversion=False, operator='equals', transforms=[], condition='the order id is shown'))
    
    async with testmu.step('Checking whether the total charged amount is shown'):
        set_var('total_charged_shown', await testmu.textual_analyzer(page, wrapped_js="(els) => {\n  const __m = {6: 0};\n  const el = (i) => els[__m[i]];\n  const __v = (/Total charged:\\s*[^\\s]+/.test(el(6).innerText));\n  return (typeof __v === 'boolean' ? String(__v) : __v);\n}", locators=['internal:text="Total charged: £"i'], query='whether the total charged amount is present in the order confirmation message', expected_value='true', needs_unit_conversion=False, operator='equals', transforms=[], condition='the total charged is shown'))
    
    async with testmu.step('Assertion check', instruction_id='b6a4d945-c6ae-4565-b6bc-8a7f083fc93a'):
        await testmu.verify_assertion(page, 'Assertion check', {'operator': ['equals'], 'assertion_operands': [], 'left_operand': None, 'right_operand': None, 'operands': [], 'sub_results': [{'description': 'the order id is shown', 'passed': True, 'operator': 'equals', 'transforms': [], 'json_path': None, 'expected': 'true', 'extracted_value': '{{order_id_shown}}', 'store_key': 'order_id_shown', 'variable_refs': {'{{order_id_shown}}': 'true'}}, {'description': 'the total charged is shown', 'passed': True, 'operator': 'equals', 'transforms': [], 'json_path': None, 'expected': 'true', 'extracted_value': '{{total_charged_shown}}', 'store_key': 'total_charged_shown', 'variable_refs': {'{{total_charged_shown}}': 'true'}}], 'sub_checks': [{'description': 'the order id is shown', 'store_key': 'order_id_shown', 'expected_value': 'true', 'extracted_value': '{{order_id_shown}}', 'operator': 'equals', 'transforms': []}, {'description': 'the total charged is shown', 'store_key': 'total_charged_shown', 'expected_value': 'true', 'extracted_value': '{{total_charged_shown}}', 'operator': 'equals', 'transforms': []}], 'composite_operator': 'and', 'claim': 'the order id and the total charged are confirmed'})


if __name__ == "__main__":
    testmu.run(test)