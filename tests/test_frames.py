import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.mark.regression
def test_iframe(driver):
    driver.get("https://the-internet.herokuapp.com/iframe")

    wait = WebDriverWait(driver, 10)

    # Поиск iframe
    frame = wait.until(
        EC.presence_of_element_located(
            (By.ID, "mce_0_ifr")
        )
    )

    # Переключение в iframe
    driver.switch_to.frame(frame)

    try:
        # Поиск текстового редактора
        editor = wait.until(
            EC.visibility_of_element_located(
                (By.ID, "tinymce")
            )
        )

        # Очистка редактора
        editor.clear()

        # Ввод нового текста
        editor.click()
        editor.send_keys("UI automation test")

        # Проверка введённого текста
        assert editor.get_attribute("textContent").strip() == "UI automation test"

    finally:
        # Возврат в основной документ
        driver.switch_to.default_content()

    # Поиск заголовка основной страницы
    heading = wait.until(
        EC.visibility_of_element_located(
            (By.TAG_NAME, "h3")
        )
    )

    assert heading.is_displayed()