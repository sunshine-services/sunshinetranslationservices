Site tools (not published: GitHub Pages skips folders starting with "_").

  python3 _tools/site.py sync    copy shared parts (_partials/) into pages; stamp ?v= on shared scripts;
                                 rebuild the /ru/ /uk/ /de/ language pages and sitemap.xml
  python3 _tools/site.py check   before every publish: links and anchors, sitemap, pages nothing links to,
                                 page weight, no phone numbers or emails in public files, and every page
                                 opened in EN/RU/UK/DE with no script errors and no untranslated text.

Settings in _tools/site.json. Browser checks need: pip install playwright && playwright install chromium

Language pages: /ru/, /uk/, /de/ copies of the pages listed under "localize" in site.json, so search
engines can find each language. Never edit them by hand: change the English page or the dictionaries,
run sync, then publish the language folders too. Their titles and descriptions are in site.json ("seo").
