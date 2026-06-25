# Layout verification cheat sheet

Используй когда browser_vision недоступен или юзер жалуется на «поплыло»/«разбегается».

## Быстрая проверка всех блоков на единую ширину

```js
(function(){
  var sel = document.querySelectorAll('.block, section, [class*=section], .card, [class*=card]');
  var r = [];
  var ref = null;
  sel.forEach(function(b, i){
    var cr = b.getBoundingClientRect();
    if(i===0) ref = {w:cr.width, x:cr.left};
    var flags = [];
    if(ref && Math.abs(cr.width-ref.w)>1) flags.push('WIDTH='+Math.round(cr.width)+' expected='+Math.round(ref.w));
    if(ref && Math.abs(cr.left-ref.x)>1) flags.push('X='+Math.round(cr.left)+' expected='+Math.round(ref.x));
    r.push('#'+i+' x:'+Math.round(cr.left)+' w:'+Math.round(cr.width)+' h:'+Math.round(cr.height)+(flags.length?' *** '+flags.join(', '):''));
  });
  return r.join('\n');
})()
```

## Проверка кнопки CTA

```js
(function(){
  var btn = document.querySelector('[class*=cta], [class*=btn-hero], .btn-primary, .hero a, .hero button');
  if(!btn) return 'NO CTA FOUND';
  var br = btn.getBoundingClientRect();
  var pw = btn.closest('.block, .hero, section') || btn.parentElement;
  var cw = pw.getBoundingClientRect();
  var ok = br.width >= cw.width - 4;
  return (ok ? 'OK' : '*** NARROW')+' CTA: '+Math.round(br.width)+'px vs container '+Math.round(cw.width)+'px | disp:'+getComputedStyle(btn).display+' pos:'+getComputedStyle(btn).position;
})()
```

## Проверка сетки (grid items)

```js
(function(){
  var grids = document.querySelectorAll('[class*=grid]');
  return Array.from(grids).map(function(g, gi){
    var items = g.children;
    if(items.length < 2) return 'Grid #'+gi+': <2 items';
    var r0 = items[0].getBoundingClientRect();
    var h0 = r0.height, w0 = r0.width;
    var problems = [];
    Array.from(items).slice(1).forEach(function(it, i){
      var ir = it.getBoundingClientRect();
      if(Math.abs(ir.height - h0) > 2) problems.push('item'+(i+1)+' h='+Math.round(ir.height)+' vs '+Math.round(h0));
    });
    return 'Grid #'+gi+' items:'+items.length+' h:'+Math.round(h0)+' w:'+Math.round(w0)+(problems.length?' *** '+problems.join(', '):' OK');
  }).join('\n');
})()
```

## Скриншот юзеру

После browser_vision (даже если анализ упал, скриншот сохраняется):
В ответе указать: `MEDIA:<screenshot_path>`
screenshot_path берётся из error-сообщения browser_vision (поле screenshot_path).