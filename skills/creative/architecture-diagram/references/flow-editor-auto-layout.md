# Flow Editor — Auto-Layout Pattern (mobile-first)

When building a process-flow editor in the style of make.com/n8n with 3-12 blocks, the **fixed huge viewBox + pan/zoom** pattern fails on mobile. The user sees "huge canvas, tiny drawing somewhere on the left."

## Solution: Auto-layout + dynamic viewBox

Instead of a fixed `viewBox="0 0 4000 3000"`, compute block positions and set viewBox to exactly fit the content. The SVG fills the viewport perfectly — no pan/zoom needed for small-to-medium processes.

### Step 1: Define blocks with no coordinates

```js
var PROCESSES = [{
  name: 'Контент-завод',
  blocks: [
    {id:'r', i:'🔍', n:'Исследователь', t:'Аналитика', cat:'research',
     d:'Описание блока', pr:'Промт', inp:'Вход', out:'Выход'},
    {id:'w', i:'✍️', n:'Писатель', t:'Контент', cat:'creation', ...},
  ]
}];
```

### Step 2: Auto-layout function

```js
var BLOCK_W=160, BLOCK_H=110, GAP=50;

function layout(pro){
  var blocks=pro.blocks;
  var svgW=svg.clientWidth||360;
  if(svgW<200)svgW=360;
  var needed=blocks.length*(BLOCK_W+GAP)-GAP;
  
  if(needed>svgW-40){
    // Wrap to multiple rows
    var perRow=Math.max(2,Math.floor((svgW-40)/(BLOCK_W+GAP)));
    for(var i=0;i<blocks.length;i++){
      var r=Math.floor(i/perRow), c=i%perRow;
      blocks[i]._x=20+c*(BLOCK_W+GAP);
      blocks[i]._y=20+r*(BLOCK_H+GAP+30);
    }
    pro._totalW=perRow*(BLOCK_W+GAP)-GAP+40;
    pro._totalH=Math.ceil(blocks.length/perRow)*(BLOCK_H+GAP+30)-30+40;
  } else {
    // Single row
    for(var i=0;i<blocks.length;i++){
      blocks[i]._x=20+i*(BLOCK_W+GAP);
      blocks[i]._y=20;
    }
    pro._totalW=needed+40;
    pro._totalH=BLOCK_H+50;
  }
}
```

### Step 3: Set dynamic viewBox and render

```js
function renderProcess(idx){
  var pro=PROCESSES[idx];
  layout(pro);
  svg.setAttribute('viewBox','0 0 '+pro._totalW+' '+pro._totalH);
  // ... render blocks at blocks[i]._x, blocks[i]._y ...
}
```

### Step 4: SVG container fills the screen

```css
#svgWrap{flex:1;position:relative;overflow:hidden}
#cv{width:100%;height:100%;display:block}
```

```html
<div id="svgWrap">
  <svg id="cv"></svg>
</div>
```

## Arrow routing for multi-row layouts

When blocks wrap, arrows may need elbow routing instead of straight lines:

```js
if(dy<20){
  // Horizontal arrow
  path.setAttribute('d','M'+x1+' '+y1+' L'+(x2-8)+' '+y2);
} else {
  // Elbow: right → down → left
  var hw=Math.min(30,(x2-x1)/2);
  path.setAttribute('d','M'+x1+' '+y1+' L'+(x1+hw)+' '+y1+' L'+(x1+hw)+' '+y2+' L'+(x2-8)+' '+y2);
}
```

## When to use which pattern

| Pattern | Use case | Block count | Mobile |
|---------|----------|-------------|--------|
| Auto-layout + dynamic viewBox | Process flows, pipelines, agent chains | 3-12 | ✅ Perfect |
| Fixed 4000×3000 + pan/zoom | Architecture maps, org charts, large schemas | 15+ | ⚠️ Needs pan/zoom |

## Reference

Working example: `/opt/data/dashboard-project/flow.html` (deployed at `/office/flow.html`).
