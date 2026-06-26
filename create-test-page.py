import json, urllib.request, base64

WP_URL = "http://91.132.57.16:8095/wp-json/wp/v2/pages"
AUTH = base64.b64encode(b"admin:admin123").decode()

blocks_content = """<!-- wp:heading {"level":1} --><h1>Тестовая страница BM Blocks</h1><!-- /wp:heading -->

<!-- wp:paragraph --><p>Демонстрация всех блоков: Card (3 режима изображения), Slider (3 конфигурации), Tooltip (2 режима).</p><!-- /wp:paragraph -->

<!-- wp:heading {"level":2} --><h2>1. Карточка — изображение сверху + тень</h2><!-- /wp:heading -->

<!-- wp:bm/card {"imageMode":"top","shadow":true,"borderRadius":12} /-->

<!-- wp:heading {"level":2} --><h2>2. Карточка — фон, градиент снизу</h2><!-- /wp:heading -->

<!-- wp:bm/card {"imageMode":"bg-bottom","overlayOpacity":60,"borderRadius":16} /-->

<!-- wp:heading {"level":2} --><h2>3. Карточка — фон, градиент слева</h2><!-- /wp:heading -->

<!-- wp:bm/card {"imageMode":"bg-left","overlayOpacity":40,"borderRadius":8} /-->

<!-- wp:heading {"level":2} --><h2>4. Слайдер — 3 слайда, автовоспр.</h2><!-- /wp:heading -->

<!-- wp:bm/slider {"slidesDesktop":3,"slidesTablet":2,"slidesMobile":1,"autoplay":true,"gap":16} /-->

<!-- wp:heading {"level":2} --><h2>5. Слайдер — 2 слайда, без точек</h2><!-- /wp:heading -->

<!-- wp:bm/slider {"slidesDesktop":2,"slidesTablet":2,"slidesMobile":1,"loop":true,"arrows":true,"dots":false} /-->

<!-- wp:heading {"level":2} --><h2>6. Слайдер — 1 слайд (герой)</h2><!-- /wp:heading -->

<!-- wp:bm/slider {"slidesDesktop":1,"slidesTablet":1,"slidesMobile":1,"autoplay":true,"autoplaySpeed":4000,"dots":true} /-->

<!-- wp:heading {"level":2} --><h2>7. Tooltip — режим Details</h2><!-- /wp:heading -->

<!-- wp:bm/tooltip {"summary":"Подробнее о продукте","open":false} /-->

<!-- wp:heading {"level":2} --><h2>8. Tooltip — режим всплывашки</h2><!-- /wp:heading -->

<!-- wp:bm/tooltip {"summary":"Наведи курсор","tooltipMode":true} /-->

<!-- wp:heading {"level":2} --><h2>9. Карточка с синей рамкой</h2><!-- /wp:heading -->

<!-- wp:bm/card {"imageMode":"top","borderWidth":2,"borderColor":"#3182CE","shadow":false,"borderRadius":4} /-->

<!-- wp:heading {"level":2} --><h2>10. Сетка карточек в колонках</h2><!-- /wp:heading -->

<!-- wp:columns --><div class="wp-block-columns"><!-- wp:column --><div class="wp-block-column"><!-- wp:bm/card {"imageMode":"bg-bottom","overlayOpacity":55,"borderRadius":16,"shadow":true} /--></div><!-- /wp:column --><!-- wp:column --><div class="wp-block-column"><!-- wp:bm/card {"imageMode":"bg-left","overlayOpacity":45,"borderRadius":16,"shadow":true} /--></div><!-- /wp:column --><!-- wp:column --><div class="wp-block-column"><!-- wp:bm/card {"imageMode":"top","shadow":true,"borderRadius":16} /--></div><!-- /wp:column --></div><!-- /wp:columns -->"""

data = json.dumps({
    "title": "Тест BM Blocks — все блоки",
    "content": blocks_content,
    "status": "publish",
    "slug": "test-bm-blocks"
}).encode()

req = urllib.request.Request(
    WP_URL,
    data=data,
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Basic {AUTH}"
    },
    method="POST"
)

try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read())
        print(f"✅ Страница создана!")
        print(f"   Заголовок: {result['title']['rendered']}")
        print(f"   Ссылка: http://91.132.57.16:8095/{result['slug']}/")
        print(f"   ID: {result['id']}")
except urllib.error.HTTPError as e:
    print(f"❌ HTTP {e.code}: {e.read().decode()}")
