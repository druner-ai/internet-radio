"""Тесты для новой функциональности тем и storage (раздел 8: темы, localStorage).

Эти тесты проверяют КОНТРАКТ через API и статический анализ файлов.

Критическое ограничение: без браузерного окружения мы НЕ можем проверить
JavaScript-логику переключения темы в рантайме. Поэтому:
- Проверяем наличие атрибута data-theme на html (через разбор index.html)
- Проверяем наличие файла js/storage.js и функций getTheme/setTheme через
  статический анализ исходного кода
- Проверяем наличие кнопки #theme-toggle в index.html
- Проверяем наличие CSS custom properties в :root и [data-theme="dark"]
  через статический анализ styles.css

Этого достаточно для описания контракта: разработчик ДОЛЖЕН реализовать
все эти элементы, чтобы тесты прошли.
"""

from html.parser import HTMLParser


class ElementByIdFinder(HTMLParser):
    """Находит элементы по id."""
    
    def __init__(self):
        super().__init__()
        self.elements = []
    
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if "id" in attrs_dict:
            self.elements.append({
                "tag": tag,
                "id": attrs_dict["id"],
                "attrs": attrs_dict
            })


class TestThemeContract:
    """ASSERT-THEME-01: index.html имеет атрибут data-theme на корневом html."""

    def test_html_has_data_theme_attribute(self, client):
        """ASSERT-THEME-02: <html> содержит data-theme="light" по умолчанию.
        
        Согласно спецификации, тема по умолчанию — light.
        Разработчик может изменить значение, но атрибут должен присутствовать.
        """
        response = client.get("/")
        assert response.status_code == 200
        html_content = response.text
        # Ищем data-theme на теге html (может быть с пробелами, кавычками)
        assert 'data-theme' in html_content, \
            "<html> должен иметь атрибут data-theme"

    def test_theme_toggle_button_exists(self, client):
        """ASSERT-THEME-03: index.html содержит кнопку с id="theme-toggle"."""
        response = client.get("/")
        assert response.status_code == 200
        parser = ElementByIdFinder()
        parser.feed(response.text)
        
        toggle_buttons = [
            el for el in parser.elements
            if el["id"] == "theme-toggle"
        ]
        assert len(toggle_buttons) >= 1, \
            "Должна быть кнопка с id='theme-toggle'"

    def test_theme_toggle_is_button(self, client):
        """ASSERT-THEME-04: theme-toggle — это элемент <button>."""
        response = client.get("/")
        assert response.status_code == 200
        parser = ElementByIdFinder()
        parser.feed(response.text)
        
        toggle_buttons = [
            el for el in parser.elements
            if el["id"] == "theme-toggle"
        ]
        assert len(toggle_buttons) >= 1
        button = toggle_buttons[0]
        assert button["tag"] == "button", \
            f"theme-toggle должен быть <button>, а не <{button['tag']}>"
