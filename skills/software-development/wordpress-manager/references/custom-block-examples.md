# Примеры кастомных Gutenberg-блоков

Из проекта robodog (робот-собака). Каждый блок — динамический (PHP-рендер + JS-редактор без сборки).

## Блок «Card» (карточка)

### Назначение
Карточка с изображением/иконкой, заголовком, текстом, кнопкой. 6 вариантов стилизации — от стандартной до прозрачной с границей.

### Именование
- Блок: `robodog/card` (в коде), отображается как **«Card»** (английское название в редакторе)
- Базовый CSS-класс: **`wp-block-group-card`**
- Модификаторы стиля: `is-style-*`

### 6 вариантов стилизации

| # | Стиль | is-style | Описание |
|---|-------|----------|----------|
| 1 | Image on top | `is-style-image-top` | Изображение сверху, контент снизу (дефолтный) |
| 2 | Background + gradient | `is-style-bg-gradient` | Изображение на фоне, градиент слева (90% тень) → направо (0%), контент поверх на 70% ширины от верхнего края |
| 3 | Background + bottom | `is-style-bg-bottom` | Изображение на фоне, контент прижат к нижнему краю |
| 4 | Transparent | `is-style-transparent` | Полностью прозрачная — без фона и фонового изображения |
| 5 | Bordered | `is-style-bordered` | Прозрачная с настраиваемой границей (цвет через Border Color в панели) |
| 6 | Solid color | `is-style-solid` | Просто фоновый цвет (цвет через Background Color в панели) |

### block.json

```json
{
  "apiVersion": 2,
  "name": "robodog/card",
  "title": "Card",
  "description": "Card with image, heading, text and button. Six style variants.",
  "category": "design",
  "icon": "screenoptions",
  "keywords": ["card", "карточка", "feature"],
  "attributes": {
    "title": { "type": "string", "default": "" },
    "text": { "type": "string", "default": "" },
    "buttonText": { "type": "string", "default": "Подробнее" },
    "buttonUrl": { "type": "string", "default": "#" },
    "imageUrl": { "type": "string", "default": "" },
    "imageAlt": { "type": "string", "default": "" },
    "icon": { "type": "string", "default": "" },
    "style": { "type": "string", "default": "image-top" },
    "borderColor": { "type": "string", "default": "#00063A" },
    "borderWidth": { "type": "number", "default": 2 }
  },
  "styles": [
    { "name": "image-top", "label": "Image on top", "isDefault": true },
    { "name": "bg-gradient", "label": "Background + left gradient" },
    { "name": "bg-bottom", "label": "Background + bottom content" },
    { "name": "transparent", "label": "Transparent" },
    { "name": "bordered", "label": "Bordered" },
    { "name": "solid", "label": "Solid color" }
  ],
  "supports": {
    "align": false,
    "html": false,
    "color": { "background": true, "text": true },
    "spacing": { "padding": true, "margin": true },
    "__experimentalBorder": { "color": true, "radius": true, "width": true, "style": true }
  },
  "editorScript": "file:./index.js",
  "style": "file:./style.css",
  "render": "render.php"
}
```

### CSS-классы

- **Базовый:** `.wp-block-group-card`
- **Модификаторы:** `.is-style-image-top`, `.is-style-bg-gradient`, `.is-style-bg-bottom`, `.is-style-transparent`, `.is-style-bordered`, `.is-style-solid`
- **Внутренние:** `.wp-block-group-card-image`, `.wp-block-group-card-body`, `.wp-block-group-card-title`, `.wp-block-group-card-text`, `.wp-block-group-card-button`, `.wp-block-group-card-gradient`, `.wp-block-group-card-icon`

### CSS для стилей

```css
/* Базовый блок */
.wp-block-group-card {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  transition: all .25s;
  height: 100%;
  display: flex;
  flex-direction: column;
}

/* Вариант 1: Image on top */
.is-style-image-top {
  background: #fff;
  box-shadow: 0 2px 12px rgba(0,0,0,.06);
}
.is-style-image-top:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 24px rgba(0,0,0,.1);
}

/* Вариант 2: Background + gradient left-to-right (90% → 0%) */
.is-style-bg-gradient {
  min-height: 320px;
  color: #fff;
  background-size: cover;
  background-position: center;
}
.is-style-bg-gradient .wp-block-group-card-gradient {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgba(0,0,0,.92) 0%, rgba(0,0,0,.7) 40%, rgba(0,0,0,.4) 65%, transparent 100%);
  pointer-events: none;
}
.is-style-bg-gradient .wp-block-group-card-body {
  position: relative;
  z-index: 1;
  width: 70%;
  padding: 28px 24px;
  display: flex;
  flex-direction: column;
  flex: 1;
}
.is-style-bg-gradient .wp-block-group-card-title,
.is-style-bg-gradient .wp-block-group-card-text {
  color: #fff;
}
.is-style-bg-gradient .wp-block-group-card-button {
  background: #fff;
  color: #000 !important;
}

/* Вариант 3: Background + bottom content */
.is-style-bg-bottom {
  min-height: 340px;
  justify-content: flex-end;
  color: #fff;
  background-size: cover;
  background-position: center;
}
.is-style-bg-bottom .wp-block-group-card-gradient {
  position: absolute;
  inset: 0;
  background: linear-gradient(0deg, rgba(0,0,0,.9) 0%, rgba(0,0,0,.6) 40%, rgba(0,0,0,.2) 70%, transparent 100%);
  pointer-events: none;
}
.is-style-bg-bottom .wp-block-group-card-body {
  position: relative;
  z-index: 1;
  padding: 28px 24px;
}
.is-style-bg-bottom .wp-block-group-card-title,
.is-style-bg-bottom .wp-block-group-card-text {
  color: #fff;
}
.is-style-bg-bottom .wp-block-group-card-button {
  background: #fff;
  color: #000 !important;
}

/* Вариант 4: Transparent — без фона */
.is-style-transparent {
  background: transparent;
  box-shadow: none;
}

/* Вариант 5: Bordered — прозрачная с границей */
.is-style-bordered {
  background: transparent;
  box-shadow: none;
  border: 2px solid currentColor;
}

/* Вариант 6: Solid color — заливка */
.is-style-solid {
  box-shadow: 0 2px 12px rgba(0,0,0,.06);
}

/* Внутренние элементы */
.wp-block-group-card-image {
  width: 100%;
  height: 180px;
  object-fit: cover;
  display: block;
}
.wp-block-group-card-image--placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  color: #999;
  background: #D4D9E6;
  height: 180px;
}
.wp-block-group-card-icon {
  font-size: 36px;
  margin-bottom: 8px;
  line-height: 1;
}
.wp-block-group-card-body {
  padding: 20px;
  flex: 1;
  display: flex;
  flex-direction: column;
}
.wp-block-group-card-title {
  font-size: 16px;
  font-weight: 800;
  margin-bottom: 8px;
  text-transform: uppercase;
}
.wp-block-group-card-text {
  font-size: 13px;
  line-height: 1.6;
  flex: 1;
  margin-bottom: 16px;
}
.wp-block-group-card-button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  border-radius: 10px;
  font-weight: 700;
  font-size: 13px;
  transition: all .2s;
  text-decoration: none !important;
  align-self: flex-start;
}
```

### render.php

Файл рендеринга занимается только HTML-разметкой. Стилизация — в CSS (style.css). Шесть веток для шести вариантов + общий блок для transparent/bordered/solid.

```php
<?php
$style = $attributes['style'] ?? 'image-top';
$title = $attributes['title'] ?? '';
$text = $attributes['text'] ?? '';
$buttonText = $attributes['buttonText'] ?? 'Подробнее';
$buttonUrl = $attributes['buttonUrl'] ?? '#';
$imageUrl = $attributes['imageUrl'] ?? '';
$imageAlt = $attributes['imageAlt'] ?? '';
$icon = $attributes['icon'] ?? '';
$borderColor = $attributes['borderColor'] ?? '#00063A';
$borderWidth = $attributes['borderWidth'] ?? 2;
$className = $attributes['className'] ?? '';

$wrapper_class = 'wp-block-group-card is-style-' . $style . ' ' . $className;
$bg_style = $imageUrl ? 'background-image:url(' . esc_url($imageUrl) . ');background-size:cover;background-position:center' : '';
?><div class="<?php echo esc_attr($wrapper_class); ?>"<?php if ($bg_style): ?> style="<?php echo $bg_style; ?>"<?php endif; ?>>

<?php if ($style === 'bg-gradient'): ?>
	<div class="card-gradient"></div>
	<div class="card-overlay-top">
		<?php if ($icon): ?><div class="card-icon"><?php echo esc_html($icon); ?></div><?php endif; ?>
		<?php if ($title): ?><h3 class="card-title"><?php echo esc_html($title); ?></h3><?php endif; ?>
		<?php if ($text): ?><p class="card-text"><?php echo esc_html($text); ?></p><?php endif; ?>
		<?php if ($buttonText): ?><a href="<?php echo esc_url($buttonUrl); ?>" class="card-button"><?php echo esc_html($buttonText); ?></a><?php endif; ?>
	</div>

<?php elseif ($style === 'bg-bottom'): ?>
	<div class="card-gradient-bottom"></div>
	<div class="card-overlay-bottom">
		<?php if ($icon): ?><div class="card-icon"><?php echo esc_html($icon); ?></div><?php endif; ?>
		<?php if ($title): ?><h3 class="card-title"><?php echo esc_html($title); ?></h3><?php endif; ?>
		<?php if ($text): ?><p class="card-text"><?php echo esc_html($text); ?></p><?php endif; ?>
		<?php if ($buttonText): ?><a href="<?php echo esc_url($buttonUrl); ?>" class="card-button"><?php echo esc_html($buttonText); ?></a><?php endif; ?>
	</div>

<?php elseif ($style === 'bordered'): ?>
	<div class="card-content" style="border:<?php echo intval($borderWidth); ?>px solid <?php echo esc_attr($borderColor); ?>;border-radius:16px">
		<?php if ($icon): ?><div class="card-icon"><?php echo esc_html($icon); ?></div><?php endif; ?>
		<?php if ($title): ?><h3 class="card-title"><?php echo esc_html($title); ?></h3><?php endif; ?>
		<?php if ($text): ?><p class="card-text"><?php echo esc_html($text); ?></p><?php endif; ?>
		<?php if ($buttonText): ?><a href="<?php echo esc_url($buttonUrl); ?>" class="card-button"><?php echo esc_html($buttonText); ?></a><?php endif; ?>
	</div>

<?php elseif ($style === 'transparent' || $style === 'solid'): ?>
	<div class="card-content">
		<?php if ($icon): ?><div class="card-icon"><?php echo esc_html($icon); ?></div><?php endif; ?>
		<?php if ($title): ?><h3 class="card-title"><?php echo esc_html($title); ?></h3><?php endif; ?>
		<?php if ($text): ?><p class="card-text"><?php echo esc_html($text); ?></p><?php endif; ?>
		<?php if ($buttonText): ?><a href="<?php echo esc_url($buttonUrl); ?>" class="card-button"><?php echo esc_html($buttonText); ?></a><?php endif; ?>
	</div>

<?php else: /* image-top default */ ?>
	<?php if ($imageUrl): ?>
		<img class="card-image" src="<?php echo esc_url($imageUrl); ?>" alt="<?php echo esc_attr($imageAlt); ?>">
	<?php elseif ($icon): ?>
		<div class="card-icon card-icon--placeholder"><?php echo esc_html($icon); ?></div>
	<?php else: ?>
		<div class="card-image card-image--placeholder">📦</div>
	<?php endif; ?>
	<div class="card-body">
		<?php if ($title): ?><h3 class="card-title"><?php echo esc_html($title); ?></h3><?php endif; ?>
		<?php if ($text): ?><p class="card-text"><?php echo esc_html($text); ?></p><?php endif; ?>
		<?php if ($buttonText): ?><a href="<?php echo esc_url($buttonUrl); ?>" class="card-button"><?php echo esc_html($buttonText); ?></a><?php endif; ?>
	</div>
<?php endif; ?>
</div>
```

**Принцип:** render.php — тупой рендерер, без стилей. Вся стилизация — в style.css через `is-style-*`.

### index.js (редактор) — SelectControl с 6 вариантами + border customization

Для 6+ вариантов используйте `SelectControl` (выпадающий список), а не `RadioControl` (радиокнопки) — компактнее в инспекторе. Для варианта 5 (bordered) динамически показываются поля настройки границы.

```javascript
(function(wp) {
	var el = wp.element.createElement;
	var InspectorControls = wp.blockEditor.InspectorControls;
	var PanelBody = wp.components.PanelBody;
	var TextControl = wp.components.TextControl;
	var TextareaControl = wp.components.TextareaControl;
	var MediaUpload = wp.blockEditor.MediaUpload;
	var MediaUploadCheck = wp.blockEditor.MediaUploadCheck;
	var Button = wp.components.Button;
	var SelectControl = wp.components.SelectControl;
	var __ = wp.i18n.__;

	// Общая функция превью — вызывается из edit()
	function cardPreview(s, attrs) {
		var imgBg = attrs.imageUrl ? 'url(' + attrs.imageUrl + ') center/cover no-repeat' : '#D4D9E6';
		var iconEl = attrs.icon ? el('div', {style:{fontSize:'32px',marginBottom:'8px',lineHeight:1}}, attrs.icon) : null;
		var titleEl = attrs.title ? el('div', {style:{fontSize:'16px',fontWeight:800,marginBottom:'6px'}}, attrs.title) : null;
		var textEl = attrs.text ? el('div', {style:{fontSize:'13px',opacity:.85,marginBottom:'12px'}}, attrs.text) : null;
		var btnEl = el('span', {style:{display:'inline-block',padding:'10px 20px',borderRadius:'10px',fontSize:'13px',fontWeight:700}}, attrs.buttonText || 'Подробнее');

		if (s === 'bg-gradient') {
			return el('div', {style:{position:'relative',minHeight:'280px',borderRadius:'16px',overflow:'hidden',background:imgBg,fontFamily:'Montserrat,sans-serif'}},
				el('div', {style:{position:'absolute',inset:0,background:'linear-gradient(90deg,rgba(0,6,58,.92) 0%,transparent 100%)'}}),
				el('div', {style:{position:'relative',zIndex:1,width:'70%',padding:'28px 24px',color:'#fff',display:'flex',flexDirection:'column'}},
					iconEl, titleEl, textEl,
					el('span', {style:{...btnEl.props.style,background:'#fff',color:'#00063A'}}, attrs.buttonText || 'Подробнее')
				)
			);
		}
		if (s === 'bg-bottom') {
			return el('div', {style:{position:'relative',minHeight:'300px',borderRadius:'16px',overflow:'hidden',background:imgBg,fontFamily:'Montserrat,sans-serif',display:'flex',flexDirection:'column',justifyContent:'flex-end'}},
				el('div', {style:{position:'absolute',inset:0,background:'linear-gradient(0deg,rgba(0,6,58,.9) 0%,transparent 70%)'}}),
				el('div', {style:{position:'relative',zIndex:1,padding:'28px 24px',color:'#fff'}},
					iconEl, titleEl, textEl,
					el('span', {style:{...btnEl.props.style,background:'#fff',color:'#00063A'}}, attrs.buttonText || 'Подробнее')
				)
			);
		}
		if (s === 'transparent') {
			return el('div', {style:{padding:'20px 16px',fontFamily:'Montserrat,sans-serif',borderRadius:'16px'}},
				iconEl, titleEl, textEl,
				el('span', {style:{...btnEl.props.style,background:'#00063A',color:'#fff'}}, attrs.buttonText || 'Подробнее')
			);
		}
		if (s === 'bordered') {
			return el('div', {style:{padding:'20px 16px',fontFamily:'Montserrat,sans-serif',borderRadius:'16px',border:attrs.borderWidth + 'px solid ' + (attrs.borderColor || '#00063A')}},
				iconEl, titleEl, textEl,
				el('span', {style:{...btnEl.props.style,background:'#00063A',color:'#fff'}}, attrs.buttonText || 'Подробнее')
			);
		}
		if (s === 'solid') {
			return el('div', {style:{padding:'20px 16px',fontFamily:'Montserrat,sans-serif',borderRadius:'16px',background:'#f0f0f0',color:'#333'}},
				iconEl, titleEl, textEl,
				el('span', {style:{...btnEl.props.style,background:'#00063A',color:'#fff'}}, attrs.buttonText || 'Подробнее')
			);
		}
		/* default: image-top */
		return el('div', {style:{borderRadius:'16px',overflow:'hidden',background:'#fff',boxShadow:'0 2px 8px rgba(0,0,0,.06)',fontFamily:'Montserrat,sans-serif'}},
			attrs.imageUrl
				? el('div', {style:{height:'150px',background:imgBg}})
				: el('div', {style:{height:'150px',background:'#D4D9E6',display:'flex',alignItems:'center',justifyContent:'center',fontSize:'36px',color:'#999'}}, attrs.icon || '📦'),
			el('div', {style:{padding:'18px'}},
				attrs.title ? el('div', {style:{fontSize:'16px',fontWeight:800,color:'#00063A',marginBottom:'6px',textTransform:'uppercase'}}, attrs.title) : null,
				attrs.text ? el('div', {style:{fontSize:'13px',color:'#555',marginBottom:'12px'}}, attrs.text) : null,
				el('span', {style:{display:'inline-block',padding:'10px 20px',background:'#00063A',color:'#fff',borderRadius:'10px',fontSize:'13px',fontWeight:700}}, attrs.buttonText || 'Подробнее')
			)
		);
	}

	wp.blocks.registerBlockType('robodog/card', {
		title: __('Card', 'robodog'),
		icon: 'screenoptions',
		category: 'design',
		attributes: {
			title: {type:'string',default:''},
			text: {type:'string',default:''},
			buttonText: {type:'string',default:'Подробнее'},
			buttonUrl: {type:'string',default:'#'},
			imageUrl: {type:'string',default:''},
			imageAlt: {type:'string',default:''},
			icon: {type:'string',default:''},
			style: {type:'string',default:'image-top'},
			borderColor: {type:'string',default:'#00063A'},
			borderWidth: {type:'number',default:2}
		},
		edit: function(props) {
			var attrs = props.attributes;
			var setAttrs = props.setAttributes;
			var s = attrs.style || 'image-top';

			var styleOptions = [
				{label:'Image on top', value:'image-top'},
				{label:'Background + gradient left', value:'bg-gradient'},
				{label:'Background + bottom content', value:'bg-bottom'},
				{label:'Transparent', value:'transparent'},
				{label:'Transparent with border', value:'bordered'},
				{label:'Solid color fill', value:'solid'}
			];

			var inspector = el(InspectorControls, null,
				el(PanelBody, {title: __('Card Settings', 'robodog')},
					el(SelectControl, {
						label: __('Style variant', 'robodog'),
						value: s,
						options: styleOptions,
						onChange: function(v) { setAttrs({style:v}); }
					}),
					// Для bordered показываем настройки границы
					s === 'bordered' ? el('div', {style:{display:'flex',gap:'8px',alignItems:'center',marginBottom:'16px'}},
						el(TextControl, {
							label: __('Border color', 'robodog'),
							value: attrs.borderColor,
							onChange: function(v) { setAttrs({borderColor:v}); },
							style:{flex:1}
						}),
						el(TextControl, {
							label: __('Width', 'robodog'),
							value: String(attrs.borderWidth),
							onChange: function(v) { setAttrs({borderWidth:parseInt(v)||2}); },
							style:{width:'60px'}
						})
					) : null,
					el(TextControl, {
						label: __('Title', 'robodog'),
						value: attrs.title,
						onChange: function(v) { setAttrs({title:v}); }
					}),
					el(TextareaControl, {
						label: __('Text', 'robodog'),
						value: attrs.text,
						onChange: function(v) { setAttrs({text:v}); }
					}),
					el(TextControl, {
						label: __('Button text', 'robodog'),
						value: attrs.buttonText,
						onChange: function(v) { setAttrs({buttonText:v}); }
					}),
					el(TextControl, {
						label: __('Button URL', 'robodog'),
						value: attrs.buttonUrl,
						onChange: function(v) { setAttrs({buttonUrl:v}); }
					}),
					el(TextControl, {
						label: __('Icon (emoji)', 'robodog'),
						value: attrs.icon,
						onChange: function(v) { setAttrs({icon:v}); }
					}),
					el(MediaUploadCheck, null,
						el(MediaUpload, {
							onSelect: function(media) {
								setAttrs({imageUrl:media.url, imageAlt:media.alt || ''});
							},
							allowedTypes: ['image'],
							render: function(obj) {
								return el(Button, {
									onClick: obj.open,
									className: 'button button-primary',
									style: {marginTop:'10px'}
								}, attrs.imageUrl ? 'Change image' : 'Select image');
							}
						})
					),
					attrs.imageUrl ? el(Button, {
						onClick: function() { setAttrs({imageUrl:'',imageAlt:''}); },
						className: 'button button-secondary',
						style: {marginTop:'6px'}
					}, 'Remove image') : null
				)
			);

			return el('div', {
				className: 'wp-block-group-card is-style-' + s
			}, inspector, cardPreview(s, attrs));
		},
		save: function() { return null; }
	});
})(window.wp);
```

### Правила для проектов-клиентов

1. Если проект не использует `robodog/card`, а нужен аналогичный блок — использовать имя `projectname/card`
2. Базовый класс всегда `wp-block-group-card` — стилизация через `is-style-*`
3. Каждый новый проект требует уникальной CSS-композиции, не копировать блоки из других проектов
4. Имя блока в редакторе — английское («Card»), атрибуты и настройки в панели — на русском

## Блок «Слайдер» (robodog/slider)

### Назначение
Карусель на основе стандартных блоков. Внутрь кладутся Columns + Card. Использует CSS scroll-snap.

### block.json (доп. атрибуты)
```json
{
  "attributes": {
    "autoplay": { "type": "boolean", "default": false },
    "interval": { "type": "number", "default": 4 }
  }
}
```

### Интеграция с InnerBlocks + template
```javascript
// Внутри edit():
el(InnerBlocks, {
  allowedBlocks: ['core/columns', 'core/column', 'robodog/card', 'core/image'],
  template: [
    ['core/columns', { className: 'is-not-stacked-on-mobile' }, [
      ['core/column', {}, [['robodog/card', { title: 'Слайд 1' }]]],
      ['core/column', {}, [['robodog/card', { title: 'Слайд 2' }]]],
      ['core/column', {}, [['robodog/card', { title: 'Слайд 3' }]]]
    ]]
  ]
})
```

### Фронтенд-рендер
```php
<div class="robodog-slider" data-autoplay="<?php echo $autoplay ? 'true' : ''; ?>">
  <div class="robodog-slider-track"><?php echo $content; ?></div>
  <div class="robodog-slider-nav">
    <button class="robodog-slider-prev">‹</button>
    <div class="robodog-slider-dots"></div>
    <button class="robodog-slider-next">›</button>
  </div>
</div>
```

### CSS scroll-snap механика
```css
.robodog-slider-track {
  display: flex; overflow-x: auto;
  scroll-snap-type: x mandatory;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none; gap: 20px;
}
.robodog-slider-track > * {
  flex: 0 0 calc(33.333% - 14px);
  min-width: 280px;
  scroll-snap-align: start;
}
.robodog-slider-track::-webkit-scrollbar { display: none; }
@media(max-width:900px){ .robodog-slider-track > * { flex: 0 0 calc(50% - 10px); } }
@media(max-width:600px){ .robodog-slider-track > * { flex: 0 0 85%; } }
```

### JS навигация
```javascript
// prev/next: track.scrollBy({ left: -width * 0.8, behavior: 'smooth' })
// dots: scrollIntoView({ behavior: 'smooth', inline: 'start' })
// autoplay: setInterval(...), пауза на mouseenter
```

## Правила создания блоков

1. **Dynamic blocks** — `save: function() { return null; }`, PHP render.
2. **Editor script** — vanilla JS через глобальный `wp` объект, без npm/webpack.
3. **Components:** `wp.element.createElement` (el), `wp.components.*`, `wp.blockEditor.*`.
4. **File references в block.json:** через `file:./index.js`, пути относительно папки блока.
5. **Registration:** `register_block_type(__DIR__ . '/blocks/name')` в `functions.php`.
6. **Проверка:** `wp eval 'WP_Block_Type_Registry::get_instance()->get_all_registered()' | grep robodog`.
7. **Block names in English** («Card»), control labels in Russian («Стиль карточки»).
8. **CSS class:** `wp-block-group-card` + `is-style-*` modifiers.
9. **Supports `__experimentalBorder`** — включать в `supports` для bordered-варианта.
