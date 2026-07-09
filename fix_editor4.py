import re, subprocess

with open('/opt/data/builder/editor.html', 'r') as f:
    content = f.read()

# Find where to insert render() - after updateUndoButtons, before // === Commands
insert_point = "        updateUndoButtons() {\n            document.getElementById('btn-undo').disabled = this.historyCursor < 0;\n            document.getElementById('btn-redo').disabled = this.historyCursor >= this.history.length - 1;\n        },\n\n        // === Commands ==="

render_method = """        updateUndoButtons() {
            document.getElementById('btn-undo').disabled = this.historyCursor < 0;
            document.getElementById('btn-redo').disabled = this.historyCursor >= this.history.length - 1;
        },

        render() {
            const canvas = document.getElementById('canvas-frame');
            canvas.innerHTML = '';

            // Find root nodes (those without a parent)
            const rootNodes = Object.values(this.nodes).filter(n => !n.parent);

            rootNodes.forEach(node => {
                canvas.appendChild(this.renderNode(node, this.nodes));
            });

            this.updateUndoButtons();
        },

        renderNode(node, nodes) {
            const el = document.createElement('div');
            el.className = `canvas-block block-${node.type}`;
            el.dataset.uuid = node.uuid;

            // Grip handle
            const grip = document.createElement('div');
            grip.className = 'grip-handle';
            grip.innerHTML = '⠿';
            grip.draggable = true;
            el.appendChild(grip);

            // Block label
            const label = document.createElement('div');
            label.className = 'block-label';
            label.textContent = node.type;
            label.draggable = true;
            el.appendChild(label);

            // Click to select
            el.addEventListener('click', (e) => {
                e.stopPropagation();
                this.selectBlock(node.uuid);
            });

            // Content based on type
            const props = node.props || {};
            switch (node.type) {
                case 'section':
                    el.className += ' container-block';
                    el.style.padding = `${props.spacing?.paddingTop || 60}px ${props.spacing?.paddingRight || 20}px ${props.spacing?.paddingBottom || 60}px ${props.spacing?.paddingLeft || 20}px`;
                    if (props.background?.color) el.style.backgroundColor = props.background.color;
                    renderChildren(el, node, nodes);
                    break;
                case 'container':
                    el.className += ' container-block';
                    el.style.padding = `${props.spacing?.paddingTop || 20}px ${props.spacing?.paddingRight || 20}px ${props.spacing?.paddingBottom || 20}px ${props.spacing?.paddingLeft || 20}px`;
                    renderChildren(el, node, nodes);
                    break;
                case 'grid':
                    el.className += ' container-block';
                    const cols = props.content || '3';
                    el.style.display = 'grid';
                    el.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
                    el.style.gap = props.style?.gap || '16px';
                    el.style.padding = '12px';
                    renderChildren(el, node, nodes);
                    break;
                case 'card':
                    el.className += ' container-block';
                    el.style.padding = '16px';
                    el.style.minHeight = '60px';
                    if (props.background?.color) el.style.backgroundColor = props.background.color;
                    renderChildren(el, node, nodes);
                    break;
                case 'columns':
                    el.className += ' container-block';
                    el.style.display = 'flex';
                    el.style.gap = props.style?.gap || '16px';
                    renderChildren(el, node, nodes);
                    break;
                case 'heading':
                    const level = props.style?.level || 'h2';
                    const h = document.createElement(level);
                    h.contentEditable = true;
                    h.textContent = props.content || 'Заголовок';
                    h.addEventListener('input', () => {
                        this.updateProp(node.uuid, 'content', h.textContent);
                    });
                    el.appendChild(h);
                    break;
                case 'text':
                    const p = document.createElement('div');
                    p.contentEditable = true;
                    p.innerHTML = props.content || '<p>Текст</p>';
                    p.addEventListener('input', () => {
                        this.updateProp(node.uuid, 'content', p.innerHTML);
                    });
                    el.appendChild(p);
                    break;
                case 'button':
                    const a = document.createElement('a');
                    a.className = 'btn';
                    a.textContent = props.content || 'Кнопка';
                    el.appendChild(a);
                    break;
                case 'divider':
                    const hr = document.createElement('hr');
                    el.appendChild(hr);
                    break;
                case 'spacer':
                    el.style.height = props.size?.minHeight || '40px';
                    break;
                default:
                    renderChildren(el, node, nodes);
            }

            // Apply styles
            if (props.style) {
                if (props.style.color) el.style.color = props.style.color;
                if (props.style.fontSize) el.style.fontSize = props.style.fontSize;
                if (props.style.textAlign) el.style.textAlign = props.style.textAlign;
            }

            return el;

            function renderChildren(parentEl, parentNode, allNodes) {
                parentNode.children.forEach(childId => {
                    const child = allNodes[childId];
                    if (child) {
                        parentEl.appendChild(this.renderNode(child, allNodes));
                    }
                }, this);
            }
        },

        // === Commands ==="""

# Replace
if insert_point in content:
    content = content.replace(insert_point, render_method)
    print("Added render method!")
else:
    print("Insert point not found!")
    # Debug
    idx = content.find("updateUndoButtons")
    if idx >= 0:
        print(content[idx:idx+200])

with open('/opt/data/builder/editor.html', 'w') as f:
    f.write(content)

# Check syntax
m = re.search(r'<script>(.*?)</script>', content, re.DOTALL)
if m:
    with open('/opt/data/builder/fix_check.js', 'w') as f:
        f.write(m.group(1))
    r = subprocess.run(['node', '--check', '/opt/data/builder/fix_check.js'], capture_output=True, text=True)
    print(f'Syntax: {"OK" if r.returncode == 0 else r.stderr[:300]}')
