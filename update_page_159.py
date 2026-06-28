#!/opt/hermes/.venv/bin/python3
"""Update page 159: replace paragraph in pink cover with gbm-slider-2 slider-grid."""
import subprocess, json, sys

HOST = "91.132.57.16"
PASSWORD = "@ceTenn1s"
WP_PATH = "/var/www/html"

# Build the new pink cover content with gbm-slider-2 and 4 bm-card-stack cards
new_pink_cover = '''<!-- wp:cover {"style":{"color":{"gradient":"linear-gradient(135deg,#fce7f3 0%,#fbcfe8 100%)"}},"dimRatio":0,"minHeight":300,"align":"full","tagName":"div"} -->
<div class="wp-block-cover alignfull" style="min-height:300px;background:linear-gradient(135deg,#fce7f3 0%,#fbcfe8 100%)"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-0 has-background-dim"></span><div class="wp-block-cover__inner-container">

<!-- wp:heading {"textAlign":"center","level":2,"style":{"color":{"text":"#831843"}}} -->
<h2 class="wp-block-heading has-text-align-center" style="color:#831843">🌸 Второй Cover — розовый</h2>
<!-- /wp:heading -->

<!-- wp:group {"className":"gbm-slider-2 swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider-2 swiper">

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Услуга 1</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Описание первой услуги в карточке слайдера</p><!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Услуга 2</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Описание второй услуги с деталями</p><!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Услуга 3</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Третья услуга с подробным описанием</p><!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Услуга 4</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Четвёртая услуга в слайдере</p><!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

</div>
<!-- /wp:group -->

</div></div>
<!-- /wp:cover -->'''

new_full_content = '''<!-- wp:cover {"style":{"color":{"gradient":"linear-gradient(135deg,#0d9488 0%,#0891b2 100%)"}},"dimRatio":0,"minHeight":300,"align":"full","tagName":"div"} -->
<div class="wp-block-cover alignfull" style="min-height:300px;background:linear-gradient(135deg,#0d9488 0%,#0891b2 100%)"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-0 has-background-dim"></span><div class="wp-block-cover__inner-container">

<!-- wp:heading {"textAlign":"center","level":3,"style":{"color":{"text":"#ffffff"}}} -->
<h3 class="wp-block-heading has-text-align-center" style="color:#ffffff">🎯 Cover + Слайдер — тест</h3>
<!-- /wp:heading -->

<!-- wp:group {"className":"gbm-slider swiper","layout":{"type":"flex","flexWrap":"nowrap"}} -->
<div class="wp-block-group gbm-slider swiper">

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Слайд 1</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Первый слайд с текстом</p><!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Слайд 2</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Второй слайд с текстом</p><!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

<!-- wp:group {"className":"bm-card-stack","layout":{"type":"constrained"}} -->
<div class="wp-block-group bm-card-stack">
<div class="card-body"><!-- wp:heading {"level":3} --><h3 class="wp-block-heading">Слайд 3</h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Третий слайд с текстом</p><!-- /wp:paragraph --></div></div>
<!-- /wp:group -->

</div>
<!-- /wp:group -->

</div></div>
<!-- /wp:cover -->

''' + new_pink_cover + '''

<!-- wp:spacer {"height":"40px"} --><div style="height:40px" aria-hidden="true" class="wp-block-spacer"></div><!-- /wp:spacer -->

<!-- wp:heading --><h2 class="wp-block-heading">После Cover — обычный контент</h2><!-- /wp:heading -->
<!-- wp:paragraph --><p>Этот текст вне Cover блока, для сравнения.</p><!-- /wp:paragraph -->'''

# Escape the content for shell
import shlex
escaped_content = shlex.quote(new_full_content)

# Update via wp-cli
cmd = f'''
export SSH_ASKPASS=/tmp/ssh_askpass.sh
export DISPLAY=:0
ssh -o StrictHostKeyChecking=no -o BatchMode=no root@{HOST} "docker exec wp-demo wp post update 159 --post_content={escaped_content} --path={WP_PATH} --allow-root"
'''

result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
print("STDOUT:", result.stdout)
print("STDERR:", result.stderr)
print("RC:", result.returncode)
