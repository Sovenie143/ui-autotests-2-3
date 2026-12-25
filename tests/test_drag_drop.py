import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver import ActionChains


@pytest.mark.regression
def test_drag_and_drop(driver):
    driver.get(
        "https://the-internet.herokuapp.com/drag_and_drop"
    )

    wait = WebDriverWait(driver, 5)

    # Поиск исходного блока
    source = wait.until(
        EC.visibility_of_element_located(
            (By.ID, "column-a")
        )
    )

    # Поиск целевого блока
    target = wait.until(
        EC.visibility_of_element_located(
            (By.ID, "column-b")
        )
    )

    # Проверка начального состояния
    assert source.text == "A"
    assert target.text == "B"

    # Выполнение перетаскивания
    ActionChains(driver).drag_and_drop(
        source, target
    ).perform()

    # Ожидание изменения содержимого блоков
    wait.until(
        lambda d: d.find_element(
            By.ID, "column-b"
        ).text == "A"
    )

    # Проверка результата перетаскивания
    assert driver.find_element(
        By.ID, "column-b"
    ).text == "A"

    assert driver.find_element(
        By.ID, "column-a"
    ).text == "B"