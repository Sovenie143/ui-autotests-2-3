from selenium.webdriver.common.by import By


class LoginPage:
    URL = "https://the-internet.herokuapp.com/login"

    USERNAME = (By.ID, "username")
    PASSWORD = (By.ID, "password")
    SUBMIT = (By.CSS_SELECTOR, "button[type='submit']")

    CSS_BUTTON = (By.CSS_SELECTOR, "button.radius")
    XPATH_BUTTON = (By.XPATH, "//button[normalize-space()='Login']")

    def __init__(self, driver):
        self.driver = driver

    def open(self):
        self.driver.get(self.URL)

    def get_username(self):
        return self.driver.find_element(*self.USERNAME)

    def get_password(self):
        return self.driver.find_element(*self.PASSWORD)

    def get_submit(self):
        return self.driver.find_element(*self.SUBMIT)

    def get_css_button(self):
        return self.driver.find_element(*self.CSS_BUTTON)

    def get_xpath_button(self):
        return self.driver.find_element(*self.XPATH_BUTTON)