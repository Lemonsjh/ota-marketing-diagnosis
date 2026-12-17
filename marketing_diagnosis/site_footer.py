"""Shared footer for standalone diagnosis pages."""

ICP_LINK = ('<a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer" '
            'style="color:#495f59;text-decoration:underline;text-underline-offset:3px">'
            '黔ICP备2025055504号-2</a>')
FOOTER = ('<footer id="site-icp" style="display:block;clear:both;text-align:center;'
          'padding:20px 12px;background:#f5f8f7;font:14px/1.6 sans-serif">'
          + ICP_LINK + '</footer>')


def add_footer(html):
    if 'id="site-icp"' in html:
        return html
    before, tag, after = html.rpartition("</body>")
    return before + FOOTER + tag + after if tag else html
