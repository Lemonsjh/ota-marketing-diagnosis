from marketing_diagnosis.site_footer import add_footer


def test_footer_once_at_end_of_page():
    html = '<html><body><main>报告</main><script>let s="</body>"</script></body></html>'
    page = add_footer(html)
    assert page.count("黔ICP备2025055504号-2") == 1
    assert 'href="https://beian.miit.gov.cn/" target="_blank"' in page
    assert page.endswith("</footer></body></html>")
    assert add_footer(page) == page
