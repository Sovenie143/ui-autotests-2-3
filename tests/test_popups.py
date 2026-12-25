import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# Шаг 5.1.1. Подтверждение JavaScript alert
@pytest.mark.smoke
def test_javascript_alert(driver):
    driver.get(
        "https://the-internet.herokuapp.com/javascript_alerts"
    )

    # Нажатие кнопки открытия alert
    driver.find_element(
        By.XPATH, "//button[text()='Click for JS Alert']"
    ).click()

    # Ожидание появления диалогового окна
    WebDriverWait(driver, 5).until(
        EC.alert_is_present()
    )

    # Переключение в alert
    alert = driver.switch_to.alert

    # Проверка текста диалога
    assert alert.text == "I am a JS Alert"

    # Подтверждение диалога
    alert.accept()

    # Проверка результата
    result = driver.find_element(By.ID, "result")

    assert result.text == "You successfully clicked an alert"


# Шаг 5.2.1. Переключение между окнами
@pytest.mark.regression
def test_new_window(driver):
    driver.get(
        "https://the-internet.herokuapp.com/windows"
    )

    wait = WebDriverWait(driver, 10)

    # Сохранение идентификатора исходного окна
    original_window = driver.current_window_handle

    # Сохранение множества существующих окон
    old_handles = set(driver.window_handles)

    # Открытие нового окна
    driver.find_element(
        By.LINK_TEXT, "Click Here"
    ).click()

    # Ожидание появления нового окна
    wait.until(
        lambda d: len(d.window_handles) > len(old_handles)
    )

    # Определение идентификатора нового окна
    new_handles = set(driver.window_handles) - old_handles

    assert len(new_handles) == 1

    new_handle = new_handles.pop()

    # Переключение в новое окно
    driver.switch_to.window(new_handle)

    try:
        # Проверка заголовка нового окна
        heading = wait.until(
            EC.visibility_of_element_located(
                (By.TAG_NAME, "h3")
            )
        )

        assert heading.text == "New Window"

    finally:
        # Закрытие нового окна
        driver.close()

        # Возврат в исходное окно
        driver.switch_to.window(original_window)

    # Проверка возврата в исходное окно
    assert driver.current_window_handle == original_window
    assert set(driver.window_handles) == old_handles

    # Проверка доступности исходной страницы
    assert driver.find_element(
        By.LINK_TEXT, "Click Here"
    ).is_displayed()