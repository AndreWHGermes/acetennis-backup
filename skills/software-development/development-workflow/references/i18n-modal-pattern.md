# i18n Modal Content Pattern

## Problem

When building multilingual sites, the `data-i18n` attribute approach only covers **static HTML elements**. Content generated dynamically in JavaScript — especially modal popups opened by `onclick` handlers — stays in the original language when the user toggles languages.

**Symptom:** User clicks language toggle → page translates → clicks cave card → modal shows Russian text on Chinese site.

## Solution

### Step 1: Add translation keys to the i18n object

For each modal's title and body text, add keys to both `ru` and `zh` objects:

```javascript
var i18n = {
  ru: {
    // ... existing keys ...
    cave_zhem_title: '💎 Пещера Жемчужная',
    cave_zhem_text: '<p><strong>Почему Жемчужная?</strong> ...</p>',
    hist_caves_full: '<p>То, что мы называем «пещерами»...</p>',
  },
  zh: {
    // ... existing keys ...
    cave_zhem_title: '💎 珍珠洞',
    cave_zhem_text: '<p><strong>为什么叫珍珠洞?</strong> ...</p>',
    hist_caves_full: '<p>我们称之为"洞穴"的...</p>',
  }
};
```

**Key naming convention:** `cave_{id}_title`, `cave_{id}_text` for caves, `hist_{id}_full` for history modals.

### Step 2: Modify modal-opening functions to use i18n

**Before (hardcoded):**
```javascript
function openCave(id){
  var c = caves[id];
  var html = '<h3>'+c.title+'</h3>'+c.text;
  // ...
}
```

**After (i18n-aware):**
```javascript
function openCave(id){
  // Map cave IDs to i18n key prefixes
  var prefix = id.replace('zhemchuzhnaya','zhem')
                  .replace('santamaria','santa')
                  .replace('vodopad','vod');
  var titleKey = 'cave_'+prefix+'_title';
  var textKey = 'cave_'+prefix+'_text';
  
  // Try i18n first, fall back to hardcoded
  var title = (i18n[lang] && i18n[lang][titleKey]) 
              ? i18n[lang][titleKey] 
              : caves[id].title;
  var text = (i18n[lang] && i18n[lang][textKey]) 
             ? i18n[lang][textKey] 
             : caves[id].text;
  
  var c = caves[id];
  var html = '<h3>'+title+'</h3>'+text;
  // ... rest stays the same
}
```

### Step 3: Same pattern for history modals

```javascript
function openHistory(id){
  var h = historyData[id];
  var title = h.title;  // Title can stay hardcoded (usually short)
  var text = h.text;
  var fullKey = 'hist_'+id+'_full';
  if(i18n[lang] && i18n[lang][fullKey]) text = i18n[lang][fullKey];
  // ...
}
```

## Pitfalls

- **Don't nest data-i18n elements inside modals.** The modal HTML is built as a string in JS — there's no DOM to query with `[data-i18n]`. All translation must happen at string-building time.
- **Image alt texts also need translation if they appear in modals** — use the translated title as alt fallback.
- **Test both languages** by calling `openCave('id')` from `browser_console` after toggling language.
