from src.processing.schema import DEFAULT_CATEGORY, assign_category

BASE = "https://mayaict.com.tr"


def test_assign_category_known_static_pages():
    assert assign_category(f"{BASE}/") == "Anasayfa"
    assert assign_category(f"{BASE}/hakkimizda/") == "Hakkımızda"
    assert assign_category(f"{BASE}/iletisim/") == "İletişim"
    assert assign_category(f"{BASE}/musterilerimiz/") == "Müşterilerimiz / Referanslar"


def test_assign_category_service_pages_use_brand_casing():
    assert assign_category(f"{BASE}/faaliyet-alanlarimiz/mayasales/") == "Hizmetler - mayaSales"
    assert assign_category(f"{BASE}/faaliyet-alanlarimiz/mayacloud/") == "Hizmetler - mayaCloud"


def test_assign_category_service_list_page_is_not_a_service_detail():
    assert assign_category(f"{BASE}/faaliyet-alanlarimiz/") == "Faaliyet Alanları (liste sayfası)"


def test_assign_category_unknown_service_slug_falls_back_to_slug_itself():
    assert assign_category(f"{BASE}/faaliyet-alanlarimiz/yenihizmet/") == "Hizmetler - yenihizmet"


def test_assign_category_unknown_path_returns_default():
    assert assign_category(f"{BASE}/hic-beklenmeyen-bir-sayfa/") == DEFAULT_CATEGORY
