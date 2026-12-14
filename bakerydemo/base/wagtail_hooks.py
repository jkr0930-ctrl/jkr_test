from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from bakerydemo.breads.models import Country, BreadIngredient, BreadType
from bakerydemo.base.models import People, FooterText

'''
관리 화면의 「Wagtail Bakery」 메뉴 묶음.
Wagtail 6.0에서 wagtail.contrib.modeladmin이 없어져, 같은 메뉴를 snippet ViewSet 묶음으로 옮겼다
(notes/decisions.md PR5). 메뉴 이름 · 순서 · 검색 칸 · 목록 칸은 modeladmin 때와 같다.
이 다섯 모델은 여기서만 snippet으로 등록한다(models.py의 @register_snippet을 뺐다 — 두 번 등록하면 오류).
'''


class BreadIngredientAdmin(SnippetViewSet):
    model = BreadIngredient
    search_fields = ('name', )


class BreadTypeAdmin(SnippetViewSet):
    model = BreadType
    search_fields = ('title', )


class BreadCountryAdmin(SnippetViewSet):
    model = Country
    search_fields = ('title', )


class BreadModelAdminGroup(SnippetViewSetGroup):
    menu_label = 'Bread Categories'
    menu_icon = 'suitcase'
    menu_order = 200  # will put in 3rd place (000 being 1st, 100 2nd)
    items = (BreadIngredientAdmin, BreadTypeAdmin, BreadCountryAdmin)


class PeopleModelAdmin(SnippetViewSet):
    model = People
    menu_label = 'People'  # ditch this to use verbose_name_plural from model
    icon = 'group'
    list_display = ('first_name', 'last_name', 'job_title', 'thumb_image')
    list_filter = ('job_title', )
    search_fields = ('first_name', 'last_name', 'job_title')


class FooterTextAdmin(SnippetViewSet):
    model = FooterText
    search_fields = ('body',)


class BakeryModelAdminGroup(SnippetViewSetGroup):
    menu_label = 'Bakery Misc'
    menu_icon = 'cog'
    menu_order = 300  # will put in 4th place (000 being 1st, 100 2nd)
    items = (PeopleModelAdmin, FooterTextAdmin)


register_snippet(BreadModelAdminGroup)
register_snippet(BakeryModelAdminGroup)
