import pytest
from selene import Browser, Config, be, have


@pytest.fixture(scope="session")
def selene_config(base_url, browser_name, timeout):
    return Config(
        base_url=base_url,
        driver_name=browser_name,
        timeout=timeout,
        window_width=1280,
        window_height=900,
        reports_folder="artifacts/selene",
    )


@pytest.fixture
def ui(driver, selene_config):
    return Browser(selene_config.with_(driver=driver))


@pytest.mark.parametrize("username,password,expected", [
    ("tomsmith", "SuperSecretPassword!", "You logged into a secure area!"),
    ("tomsmith", "wrong", "Your password is invalid!"),
    ("", "", "Your username is invalid!"),
], ids=["success", "wrong-password", "empty-form"])
def test_login_selene(ui, username, password, expected):
    ui.open("/login")
    ui.element("#username").set_value(username)
    ui.element("#password").set_value(password)
    ui.element("#login button").click()
    ui.element("#flash").should(have.text(expected))


def test_checkbox_selene(ui):
    ui.open("/checkboxes")
    ui.element("#checkboxes input:first-of-type").click().should(be.selected)


def test_add_elements_selene(ui):
    ui.open("/add_remove_elements/")
    ui.element(".example > button").click()
    ui.element(".example > button").click()
    ui.all("#elements button").should(have.size(2))


def test_dynamic_loading_selene(ui):
    ui.open("/dynamic_loading/2")
    ui.element("#start button").click()
    ui.element("#finish").should(be.visible).should(have.text("Hello World!"))


def test_variant_dropdown_selene(ui):
    ui.open("/dropdown")
    ui.element("#dropdown option[value='2']").click().should(be.selected)


def test_variant_broken_images_selene(ui):
    ui.open("/broken_images")
    ui.all("#content .example img").should(have.size(3))
