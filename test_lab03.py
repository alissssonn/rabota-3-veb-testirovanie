from pages.the_internet import AddRemovePage, LoginPage

USER = "tomsmith"
PASSWORD = "SuperSecretPassword!"


def test_page_object_login(driver, base_url, wait):
    page = LoginPage(driver, base_url, wait).open().fill(USER, PASSWORD).submit_valid()
    assert page.heading() == "Secure Area"


def test_page_object_invalid_password(driver, base_url, wait):
    page = LoginPage(driver, base_url, wait).open().fill(USER, "wrong").submit_invalid()
    assert "Your password is invalid!" in page.message()


def test_page_object_empty_fields(driver, base_url, wait):
    page = LoginPage(driver, base_url, wait).open().submit_invalid()
    assert "Your username is invalid!" in page.message()


def test_page_object_logout(driver, base_url, wait):
    secure = LoginPage(driver, base_url, wait).open().fill(USER, PASSWORD).submit_valid()
    assert "You logged out of the secure area!" in secure.logout().message()


def test_page_object_add_three(driver, base_url):
    assert AddRemovePage(driver, base_url).open().add(3).count() == 3


def test_page_object_delete_last(driver, base_url):
    assert AddRemovePage(driver, base_url).open().add(3).delete_last().count() == 2
