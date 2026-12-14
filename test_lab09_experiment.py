import pytest
from selene import Browser, Config, have


@pytest.mark.experiment
def test_intentional_selene_failure(driver, base_url):
    ui = Browser(Config(
        driver=driver,
        base_url=base_url,
        timeout=2,
        reports_folder="artifacts/selene",
    ))
    ui.open("/dropdown")
    ui.element("#content h3").should(have.exact_text("Intentional mismatch"))
