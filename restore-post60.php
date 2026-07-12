<?php
require "/var/www/html/wp-load.php";

// — Restore original post 60 content from backup —
$original = <<<'ORIG'
<!-- wp:group {"align":"full","style":{"spacing":{"padding":{"top":"60px","bottom":"60px"}}}} -->
<div class="wp-block-group alignfull" style="padding-top:60px;padding-bottom:60px"><!-- wp:heading {"level":1} -->
<h1 class="wp-block-heading">Большой теннис для детей в Санкт‑Петербурге</h1>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Детская школа тенниса «Эйс» — место, где ребёнок становится сильнее</p>
<!-- /wp:paragraph -->

<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons"><!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Записать ребёнка на пробную тренировку БЕСПЛАТНО</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons --></div>
<!-- /wp:group -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-100 has-background-dim"></span><div class="wp-block-cover__inner-container"><!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px"><!-- wp:heading -->
<h2 class="wp-block-heading">Место, где ребёнок становится сильнее</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>При выборе спортивного направления для ребёнка родители обращают внимание не только на физическую активность, но и на возможности для гармоничного развития.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Регулярные занятия спортом помогают детям укреплять здоровье, развивать полезные навыки и формировать личностные качества.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>В школе «Эйс» мы рассматриваем тренировки не только как спортивный процесс, но и как важный этап развития ребёнка.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Большой теннис для детей это не просто удары по мячу и техника игры, теннис способствует формированию характера и важных жизненных качеств.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Во время тренировочного процесса ребёнок регулярно сталкивается с новыми задачами и учится преодолевать трудности. Это помогает развивать настойчивость, эмоциональную устойчивость и умение двигаться к результату. Детский теннис помогает ребёнку развивать не только физические качества, но и уверенность в себе.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Эти навыки остаются на всю жизнь, даже если ребёнок однажды выберет путь вне большого спорта.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group --></div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-100 has-background-dim"></span><div class="wp-block-cover__inner-container"><!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px"><!-- wp:heading -->
<h2 class="wp-block-heading">В школе тенниса для детей мы помогаем развивать</h2>
<!-- /wp:heading -->

<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group"><!-- wp:group {"className":"card"} -->
<div class="wp-block-group card"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Дисциплина</h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Теннис формирует привычку соблюдать режим, следовать тренировочному процессу и последовательно двигаться к цели.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group -->

<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Физическое развитие и координация</h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Во время тренировок развиваются скорость, выносливость, гибкость, реакция и чувство баланса.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group -->

<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Уверенность и самооценка</h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Каждый новый освоенный элемент и каждый достигнутый результат постепенно укрепляют уверенность ребёнка в собственных силах.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group -->

<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Умение преодолевать сложности</h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Тренировочный процесс включает задачи разного уровня сложности. Не всё получается с первого раза, и именно это помогает детям развивать настойчивость, терпение и способность продолжать движение к цели.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group -->

<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Личностное развитие</h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Детский теннис способствует развитию самостоятельности, ответственности и способности принимать решения.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group -->

<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card"><!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Социальные навыки</h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Занятия в группе учат взаимодействовать со сверстниками, работать в команде и уважать соперников.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group --></div>
<!-- /wp:group --></div>
<!-- /wp:group --></div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Правильная техника — основа успеха</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>При этом мы уделяем большое внимание не только атмосфере и развитию личности, но и спортивной базе. Правильная техника формируется с первых занятий.</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Поэтому значительная часть тренировочного процесса посвящена постановке техники теннисных ударов детям, работе ног, координации движений и формированию правильных игровых привычек.</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Если вы ищете школу тенниса для детей в Санкт‑Петербурге, где ребёнка развивают комплексно, вы находитесь в правильном месте.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Записать ребёнка на теннис</a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">С какого возраста можно заниматься теннисом</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Со скольки лет теннис детям приносит пользу и когда лучше начинать занятия?</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Универсального возраста не существует, поскольку каждый ребёнок развивается в своём темпе. Поэтому в школе «Эйс» группы формируются не только по возрасту, но и по уровню подготовки.</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Для обучения детей мы используем международные принципы системы Tennis10s (10S), которая применяется во всём мире для подготовки юных спортсменов.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"layout":{"type":"grid","columnCount":4}} -->
<div class="wp-block-group">
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">4–5 лет</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Красный мяч</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Теннис строится через игру и развитие базовых навыков. Используются более медленные мячи и уменьшенный формат корта.</p>
<!-- /wp:paragraph -->
<!-- wp:list -->
<ul class="wp-block-list"><li>развивают координацию</li><li>знакомятся с мячом</li><li>улучшают чувство пространства</li><li>учатся взаимодействовать</li></ul>
<!-- /wp:list -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">7–8 лет</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Переход к Оранжевому мячу</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Теннис становится более структурированным. Упор делается на развитие техники ударов.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">8–10 лет</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Зелёный мяч</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Ребёнок начинает более осознанно воспринимать тренировочный процесс. Увеличивается уровень сложности.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Подростки</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Подростки могут заниматься как для физического развития, так и для подготовки к соревнованиям.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Расписание и стоимость занятий</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Подробную информацию о расписании и стоимости занятий уточняйте у администратора школы.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Узнать расписание</a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Как проходят тренировки по теннису в школе «Эйс»</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Тренировочный процесс включает несколько последовательных этапов и направлен на комплексное развитие ребёнка.</p>
<!-- /wp:paragraph -->
<!-- wp:group {"className":"gbm-slider-3","layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group gbm-slider-3">
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Разминка</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Подготавливаем мышцы и организм к нагрузке.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Координационные упражнения</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Развиваем скорость, ловкость, реакцию и баланс.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Работа с ракеткой и мячом</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Постановка техники. Ребёнок осваивает правильную механику движений.</p>
<!-- /wp:paragraph -->
<!-- wp:list -->
<ul class="wp-block-list"><li>техника ударов справа и слева</li><li>положение корпуса</li><li>движение ног</li><li>чувство мяча</li></ul>
<!-- /wp:list -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Игровая часть</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Через игровые упражнения дети легче учатся и не теряют интерес.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Завершение тренировки</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Растяжка и обратная связь.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
<!-- wp:quote {"className":"gbm-quote-accent"} -->
<blockquote class="wp-block-quote gbm-quote-accent"><p>Закладываем правильные привычки, которые в будущем будут давать результат и преимущество</p></blockquote>
<!-- /wp:quote -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Программы обучения</h2>
<!-- /wp:heading -->
<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group">
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Групповые занятия</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Подходят детям, которые любят взаимодействовать и учиться вместе. Группа помогает развивать коммуникацию.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Индивидуальные тренировки</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Помогают быстрее прорабатывать отдельные навыки. Подходит детям с конкретными целями.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Для начинающих</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Создан для ребят без спортивного опыта. Никакой специальной подготовки не требуется.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Почему родители выбирают школу тенниса «Эйс» в Санкт-Петербурге</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Мы понимаем, что родители выбирают не просто спортивную секцию. Они выбирают место, где ребёнок будет проводить время, учиться новому и общаться.</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Для нас важно сохранять баланс между развитием личности ребёнка и качественной спортивной подготовкой.</p>
<!-- /wp:paragraph -->
<!-- wp:list -->
<ul class="wp-block-list"><li>чувствовали поддержку</li><li>не боялись ошибок</li><li>развивали уверенность</li><li>учились ответственности</li><li>получали удовольствие от процесса</li></ul>
<!-- /wp:list -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Наши тренеры</h2>
<!-- /wp:heading -->
<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group">
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Фёдор</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Главный тренер школы «Эйс». Чемпион Санкт-Петербурга и России в парном разряде. Стаж с 2015 года.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Алёна</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Тренер по теннису. Психолог. Работает с детьми с 2023 года. Находит подход к каждому ребёнку.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card"} -->
<div class="wp-block-group card">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Анастасия</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Начинающий тренер. Помогает детям сделать первые шаги в теннисе.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Часто задаваемые вопросы</h2>
<!-- /wp:heading -->
<!-- wp:accordion {"autoclose":true} -->
<div class="wp-block-accordion">
</div>
<!-- /wp:accordion -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->

<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-10 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading -->
<h2 class="wp-block-heading">Ждём вас на пробной тренировке!</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Запишите ребёнка на бесплатное пробное занятие и познакомьтесь с нашей школой.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Записать ребёнка на пробную тренировку БЕСПЛАТНО</a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->
ORIG;

$post_id = wp_update_post(wp_slash(array(
    'ID' => 60,
    'post_content' => $original
)));
if (is_wp_error($post_id)) {
    echo "RESTORE ERROR: " . $post_id->get_error_message() . "\n";
} else {
    echo "OK: Post 60 restored, content length: " . strlen($original) . "\n";
}
