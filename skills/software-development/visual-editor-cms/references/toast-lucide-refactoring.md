# Toast + Lucide refactoring pattern

When replacing emoji in toast messages with Lucide icons, a multi-step refactoring is needed. Simply replacing `toast('✅ OK')` with `toast('<i data-lucide="check-circle">OK</i>')` won't work — the toast function itself needs to change from `textContent` to `innerHTML`, and each call needs `lucide.createIcons()`.

## Symptom

After replacing emoji in toast calls, the toast shows raw HTML like:
```
<i data-lucide="check-circle" style="width:14px;height:14px"></i> Секция создана
```
instead of a rendered checkmark icon + text.

## Root cause chain

1. Toast function uses `el.textContent = msg` — sets literal text, not HTML
2. Even if changed to `innerHTML`, the `<i data-lucide="...">` tag won't render because `lucide.createIcons()` isn't called
3. After `innerHTML` assignment, Lucide JS needs to be explicitly re-invoked on the new DOM content

## Fix: 3-step refactoring

### Step 1: Change toast function from textContent to innerHTML

```js
// BEFORE
function toast(msg, type) {
  const el = document.getElementById('toast');
  el.textContent = msg;  // ← shows raw HTML
  ...
}

// AFTER
function toast(msg, type) {
  const el = document.getElementById('toast');
  el.innerHTML = msg;  // ← parses HTML
  ...
}
```

### Step 2: Add flex/gap to toast CSS for icons

```css
.toast {
  display: flex;
  align-items: center;
  gap: 6px;  /* space between icon and text */
}
```

### Step 3: Replace each emoji toast call

For every `toast('✅ message')` → `toast('<i data-lucide="check-circle"></i> message')` with `createIcons()`:

```js
// BEFORE
toast('✅ Секция создана');

// AFTER
toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Секция создана');
try { lucide.createIcons(); } catch(e){}
```

Add `try { lucide.createIcons(); } catch(e){}` AFTER every `toast()` call that now contains `<i data-lucide>`.

**Important:** Even `lucide.createIcons()` inside the toast function itself is NOT enough — the toast timer (setTimeout) clears and re-shows the toast, and each `innerHTML` assignment needs a fresh `createIcons()` call.

## Emoji→lucide icon mapping

| Emoji | Lucide icon | Size |
|-------|-------------|------|
| ✅ (success) | `check-circle` | `14px` |
| ❌ (error) | `x-circle` | `14px` |
| ⏳ (loading) | `loader` + class `spin` | `14px` |
| ♻️ (rebuild) | `refresh-cw` | `16px` |

## Verification checklist

After refactoring all toasts:

```js
// In browser console — should be 0
document.querySelectorAll('i[data-lucide]').length
// All <i> elements with data-lucide should be rendered → 0
// (SVGs with data-lucide are expected — those are properly rendered)
```

## Example: full toast refactoring diff

```diff
- function toast(msg, type) {
-   const el = document.getElementById('toast');
-   el.textContent = msg;
+ function toast(msg, type) {
+   const el = document.getElementById('toast');
+   el.innerHTML = msg;
    el.className = 'toast show ' + (type || 'success');
    clearTimeout(el._timer);
    el._timer = setTimeout(() => el.classList.remove('show'), 2500);
  }

- toast('✅ Секция создана');
+ toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Секция создана');
+ try { lucide.createIcons(); } catch(e){}

- toast('❌ Ошибка соединения', 'error');
+ toast('<i data-lucide="x-circle" style="width:14px;height:14px"></i> Ошибка соединения', 'error');
+ try { lucide.createIcons(); } catch(e){}
```

## Pitfall: emoji in template literals with dynamic content

For toasts with dynamic content (template literals with `${...}`):

```diff
- toast('✅ Сайт собран: ~' + Math.round((data.size||0)/1024) + ' KB');
+ toast('<i data-lucide="check-circle" style="width:14px;height:14px"></i> Сайт собран: ~' + Math.round((data.size||0)/1024) + ' KB');
+ try { lucide.createIcons(); } catch(e){}
```

The emoji is always at the start, so just prefix the lucide icon before the dynamic part.

## Pitfall: PHP heredoc with ${...} template literals

When writing this JS refactoring via a PHP heredoc in docker exec, the `${Math.round(...)}` syntax is interpreted by PHP as variable interpolation and causes a fatal error.

**Fix:** Write the PHP script to a temp file first, don't inline in heredoc:

```bash
docker exec -i container sh -c "cat > /tmp/script.php && php /tmp/script.php" << 'PHPEOF'
<?php
// No ${...} in this context — PHP sees it as variable interpolation
// Use string concatenation instead
$search = "toast('✅ Сайт собран: ~' + Math.round(...)";
$replace = "toast('<i data-lucide=\"check-circle\"></i> Сайт собран: ~' + Math.round(...)";
PHPEOF
```

Or avoid template literals entirely — use string concatenation in the JS source.
