import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.login_page import LoginPage


# Шаг 3.1.1. Проверка элементов страницы Login
@pytest.mark.smoke
def test_login_page_elements(driver):
    page = LoginPage(driver)
    page.open()

    username = page.get_username()
    password = page.get_password()
    submit = page.get_submit()

    assert username.is_displayed()
    assert password.is_displayed()
    assert submit.is_displayed()


# Шаг 3.1.2. Сравнение CSS и XPath
@pytest.mark.regression
def test_css_and_xpath(driver):
    page = LoginPage(driver)
    page.open()

    css_button = page.get_css_button()
    xpath_button = page.get_xpath_button()

    # XPath зависит от текста интерфейса.
    # CSS-селектор не зависит от языка интерфейса,
    # но может измениться при изменении CSS-класса.

    assert css_button == xpath_button
    assert css_button.text == xpath_button.text
    assert css_button.text == "WRONG"


# Шаг 3.2.1. Явное ожидание
@pytest.mark.smoke
def test_dynamic_loading_explicit(driver):
    driver.get(
        "https://the-internet.herokuapp.com/dynamic_loading/1"
    )

    wait = WebDriverWait(driver, 10)

    driver.find_element(
        By.CSS_SELECTOR, "#start button"
    ).click()

    # Ожидание видимости элемента
    message = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "#finish h4")
        )
    )

    assert message.text == "Hello World!"


# Шаг 3.2.2. Неявное ожидание
@pytest.mark.regression
def test_dynamic_loading_implicit(driver):
    driver.implicitly_wait(3)

    driver.get(
        "https://the-internet.herokuapp.com/dynamic_loading/1"
    )

    driver.find_element(
        By.CSS_SELECTOR, "#start button"
    ).click()

    # Поиск элемента без ожидания его видимости
    message = driver.find_element(
        By.CSS_SELECTOR, "#finish h4"
    )

    print("Элемент найден в DOM")
    print("Элемент отображается:", message.is_displayed())

    assert message.tag_name == "h4"