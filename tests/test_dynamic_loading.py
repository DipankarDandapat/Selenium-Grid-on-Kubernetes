import time

import pytest

@pytest.mark.ui
@pytest.mark.regression
class TestDynamicLoading:
    def test_dynamic_content_element_hidden(self, dynamic_loading_page):
        dynamic_loading_page.open_dynamic_loading_page(render_type=1)
        time.sleep(30)
        result_text = dynamic_loading_page.trigger_dynamic_content_and_wait()
        assert result_text == "Hello World!", f"Expected 'Hello World!', got '{result_text}'"
        assert dynamic_loading_page.is_finish_text_displayed(), "Finish text should be displayed after loading completes"

    def test_dynamic_content_element_not_rendered(self, dynamic_loading_page):
        dynamic_loading_page.open_dynamic_loading_page(render_type=2)
        time.sleep(30)
        result_text = dynamic_loading_page.trigger_dynamic_content_and_wait()
        assert result_text == "Hello World!", f"Expected 'Hello World!', got '{result_text}'"
        assert dynamic_loading_page.is_finish_text_displayed(), "Finish text should be displayed after loading completes"
