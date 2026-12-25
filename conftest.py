import os
import shutil
import warnings

import allure
import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.service import Service


@pytest.fixture(scope="function")
def driver():
    # Каждый тест получает независимый браузер и новый профиль.
    options = webdriver.ChromeOptions()

    # В CI нет графического рабочего стола; локально окно остаётся видимым.
    headless = os.getenv("CI", "").lower() == "true" or os.getenv("HEADLESS") == "1"
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-dev-shm-usage")

        # GitLab Docker runner может выполнять команды от root.
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            options.add_argument("--no-sandbox")

    # GitLab использует Chromium, GitHub — предустановленный Google Chrome.
    chrome_binary = os.getenv("CHROME_BIN")
    if chrome_binary:
        options.binary_location = chrome_binary

    # Если драйвер уже есть, используем его; иначе Selenium Manager
    # подберёт драйвер для локальной версии Chrome.
    chromedriver = os.getenv("CHROMEDRIVER") or (
        shutil.which("chromedriver") if headless else None
    )
    service = Service(executable_path=chromedriver) if chromedriver else Service()
    browser = webdriver.Chrome(service=service, options=options)

    try:
        browser.set_page_load_timeout(45)
        if not headless:
            browser.maximize_window()
        yield browser
    finally:
        browser.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Получаем итог соответствующей фазы теста.
    outcome = yield
    report = outcome.get_result()

    # При ошибке в самом тесте браузер ещё не закрыт.
    if report.when == "call" and report.failed:
        browser = item.funcargs.get("driver")
        if browser is not None:
            try:
                # Allure сохранит PNG с уникальным именем — без общих
                # файлов screenshot.png при параллельном запуске.
                allure.attach(
                    browser.get_screenshot_as_png(),
                    name="failure-screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
            except WebDriverException as exc:
                warnings.warn(
                    f"Не удалось сохранить скриншот: {type(exc).__name__}",
                    RuntimeWarning,
                )
