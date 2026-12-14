from pages.entry_ad import EntryAdPage


def test_variant_7_entry_ad_full_cycle(driver, wait, base_url):
    page = EntryAdPage(driver, base_url, wait).open()
    expected = "this is a modal window"
    assert page.title().casefold() == expected

    page.close().refresh()
    assert page.remains_hidden(), page.reload_details()

    page.reset_ad_state().refresh()
    assert page.title().casefold() == expected
