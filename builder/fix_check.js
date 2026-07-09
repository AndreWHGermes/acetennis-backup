
    // ============================================================
    // AI Page Builder — Editor Core (vanilla JS SPA)
    // ============================================================

    const editor = {
        // === State ===
        pageSlug: 'index',
        document: null,
        nodes: {},        // uuid → Node
        selectedUuid: null,
        history: [],
        historyCursor: -1,
        maxHistory: 100,
        isDirty: false,
        autoSaveTimer: null,
        navVisible: false,
        responsive: 'desktop',
        clipboard: null,

        // === Init ===
        async init() {
            // Get page slug from URL
            const params = new URLSearchParams(window.location.search);
            this.pageSlug = params.get('page') || 'index';

            document.getElementById('editor-loading').style.display = 'none';
            document.getElementById('editor-root').style.display = 'block';

            document.getElementById('page-title').textContent = this.pageSlug;

            await this.loadPage();
            this.bindEvents();
            this.render();
        },

        // === API ===
        async apiFetch(endpoint, options = {}) {
            const resp = await fetch(endpoint, {
                headers: { 'Content-Type': 'application/json', ...options.headers },
                ...options
            });
            return resp.json();
        },

        async loadPage() {
            const resp = await this.apiFetch(`/api/page/get/${this.pageSlug}`);
            if (!resp.success) {
                // Create if not exists
                const create = await this.apiFetch('/api/page/create', {
                    method: 'POST',
                    body: JSON.stringify({ slug: this.pageSlug, title: this.pageSlug })
                });
                if (create.success) {
                    this.document = create.data;
                } else {
                    alert('Failed to create page');
                    return;
                }
            } else {
                this.document = resp.data;
            }

            // Build node index
            this.nodes = {};
            (this.document.nodes || []).forEach(n => this.nodes[n.uuid] = n);
        },

        async save() {
            const doc = this.serialize();
            const resp = await this.apiFetch('/api/page/save', {
                method: 'POST',
                body: JSON.stringify(doc)
            });
            if (resp.success) {
                this.isDirty = false;
                this.showToast('Saved ✓');
            } else {
                this.showToast('Error: ' + resp.error);
            }
            return resp;
        },

        serialize() {
            return {
                id: this.document.id,
                title: this.document.title,
                slug: this.document.slug,
                seo: this.document.seo || {},
                nodes: Object.values(this.nodes).map(n => this.nodeToObj(n))
            };
        },

        nodeToObj(n) {
            return {
                uuid: n.uuid,
                type: n.type,
                parent: n.parent || null,
                children: n.children || [],
                props: n.props || {},
                htmlId: n.htmlId || '',
                preset: n.preset || null,
                meta: n.meta || {}
            };
        },

        // === Commands (local undo/redo) ===
        execute(command) {
            command.execute(this.nodes);
            if (this.historyCursor < this.history.length - 1) {
                this.history = this.history.slice(0, this.historyCursor + 1);
            }
            this.history.push(command);
            this.historyCursor = this.history.length - 1;
            if (this.history.length > this.maxHistory) {
                this.history.shift();
                this.historyCursor--;
            }
            this.isDirty = true;
            this.render();
            this.updateUndoButtons();
        },

        undo() {
            if (this.historyCursor < 0) return;
            const cmd = this.history[this.historyCursor];
            cmd.rollback(this.nodes);
            this.historyCursor--;
            this.isDirty = true;
            this.render();
            this.updateUndoButtons();
        },

        redo() {
            if (this.historyCursor >= this.history.length - 1) return;
            this.historyCursor++;
            const cmd = this.history[this.historyCursor];
            cmd.execute(this.nodes);
            this.isDirty = true;
            this.render();
            this.updateUndoButtons();
        },

        updateUndoButtons() {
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

        // === Commands ===
        cmdInsert(type, parentId, position) {
            return new InsertCommand(type, parentId, position);
        },

        cmdDelete(uuid) {
            return new DeleteCommand(uuid);
        },

        cmdMove(uuid, newParentId, position) {
            return new MoveCommand(uuid, newParentId, position);
        },

        cmdUpdate(uuid, props) {
            return new UpdateCommand(uuid, props);
        },

        // === Navigator ===
        toggleNavigator() {
            this.navVisible = !this.navVisible;
            document.getElementById('navigator').classList.toggle('visible', this.navVisible);
            if (this.navVisible) this.renderNavigator();
        },

        renderNavigator() {
            const tree = document.getElementById('nav-tree');
            if (!this.navVisible) return;
            tree.innerHTML = '';
            const roots = Object.values(this.nodes).filter(n => !n.parent);
            roots.forEach(r => tree.appendChild(this.renderNavNode(r, 0)));
        },

        renderNavNode(node, depth) {
            const div = document.createElement('div');
            div.className = 'nav-item';
            if (this.selectedUuid === node.uuid) div.classList.add('selected');
            div.style.paddingLeft = (8 + depth * 16) + 'px';
            div.innerHTML = `<span class="nav-icon">${this.getIcon(node.type)}</span> ${node.type}`;
            div.addEventListener('click', () => this.selectBlock(node.uuid));
            return div;
        },

        getIcon(type) {
            const icons = {
                section: '▣', container: '▢', grid: '⊞', card: '▨', columns: '⊟',
                heading: 'H', text: 'T', button: '🔘', image: '🖼',
                divider: '—', spacer: '⬚', accordion: '≡'
            };
            return icons[type] || '•';
        },

        // === Responsive ===
        setResponsive(mode) {
            this.responsive = mode;
            const wrapper = document.getElementById('canvas-wrapper');
            wrapper.className = 'canvas-wrapper res-' + mode;
            document.querySelectorAll('.res-mode').forEach(b => b.classList.toggle('active', b.dataset.mode === mode));
        },

        // === Preview ===
        preview() {
            this.save().then(() => {
                // Open in new tab
                const url = `/index.html?slug=${this.pageSlug}&preview=${Date.now()}`;
                window.open(url, '_blank');
            });
        },

        // === Build ===
        async build() {
            await this.save();
            const resp = await this.apiFetch('/api/build/start', { method: 'POST' });
            if (resp.success) {
                this.showToast('Build started ✓');
            }
        },

        // === Events ===
        bindEvents() {
            // Keyboard shortcuts
            document.addEventListener('keydown', (e) => {
                if (e.ctrlKey && e.key === 'z' && !e.shiftKey) { e.preventDefault(); this.undo(); }
                if (e.ctrlKey && e.shiftKey && e.key === 'z') { e.preventDefault(); this.redo(); }
                if (e.ctrlKey && e.key === 's') { e.preventDefault(); this.save(); }
                if (e.key === 'Delete' || e.key === 'Backspace') {
                    if (this.selectedUuid && !e.target.contentEditable) {
                        this.deleteBlock(this.selectedUuid);
                    }
                }
                if (e.key === 'Escape') { this.deselectAll(); }
            });

            // Deselect on canvas click
            document.getElementById('canvas-frame').addEventListener('click', (e) => {
                if (e.target === e.currentTarget) this.deselectAll();
            });

            // Context menu
            document.addEventListener('contextmenu', (e) => {
                const block = e.target.closest('.canvas-block[data-uuid]');
                if (block) {
                    e.preventDefault();
                    this.showContextMenu(e.clientX, e.clientY, block.dataset.uuid);
                }
            });
            document.addEventListener('click', () => this.hideContextMenu());

            // Drag from palette
            document.querySelectorAll('.block-item[draggable]').forEach(item => {
                item.addEventListener('dragstart', (e) => {
                    e.dataTransfer.setData('text/plain', 'palette:' + item.dataset.type);
                    e.dataTransfer.effectAllowed = 'copy';
                    editor._dragData = 'palette:' + item.dataset.type;
                });
            });

            // Canvas drop zone
            const canvas = document.getElementById('canvas-frame');
            let dragCounter = 0;

canvas.addEventListener('dragend', (e) => {
                document.querySelectorAll('.drag-ghost').forEach(el => el.classList.remove('drag-ghost'));
                this.clearDragHover();
                this._dragSourceUuid = null;
                editor._dragData = null;
            });

            // Auto-save every 30 seconds
            this.autoSaveTimer = setInterval(() => {
                if (this.isDirty) this.save();
            }, 30000);

            // Save on beforeunload
            window.addEventListener('beforeunload', (e) => {
                if (this.isDirty) {
                    this.save();
                    e.preventDefault();
                }
            });
        },

        // === Context Menu ===
        showContextMenu(x, y, uuid) {
            const menu = document.getElementById('context-menu');
            menu.innerHTML = `
                <div class="ctx-item" onclick="editor.selectBlock('${uuid}'); editor.hideContextMenu();">Select</div>
                <div class="ctx-item" onclick="editor.duplicateBlock('${uuid}'); editor.hideContextMenu();">Duplicate</div>
                <div class="ctx-sep"></div>
                <div class="ctx-item danger" onclick="editor.deleteBlock('${uuid}'); editor.hideContextMenu();">Delete</div>
            `;
            menu.style.left = x + 'px';
            menu.style.top = y + 'px';
            menu.classList.add('visible');
        },

        hideContextMenu() {
            document.getElementById('context-menu').classList.remove('visible');
        },

        // === Toast ===
        showToast(msg) {
            const toast = document.getElementById('toast');
            toast.textContent = msg;
            toast.classList.add('visible');
            clearTimeout(this._toastTimer);
            this._toastTimer = setTimeout(() => toast.classList.remove('visible'), 2000);
        },

        // === Drag and Drop ===
        isContainerType(type) {
            return ['section', 'container', 'grid', 'card', 'columns', 'accordion'].includes(type);
        },

        handleDragOver(e) {
            const block = e.target.closest('.canvas-block[data-uuid]');
            if (!block) {
                this.clearDragHover();
                return;
            }

            const uuid = block.dataset.uuid;
            const node = this.nodes[uuid];
            if (!node) return;

            const rect = block.getBoundingClientRect();
            const y = e.clientY - rect.top;
            const height = rect.height;
            const threshold = Math.min(height * 0.25, 30);

            // Определяем, какой блок перетаскивается
            const dragData = editor._dragData || '';
            const parts = dragData.split(':');
            const action = parts[0];
            const typeOrUuid = parts[1];
            const sourceNode = action === 'move' && typeOrUuid ? this.nodes[typeOrUuid] : null;
            const isDraggingSection = (action === 'move' && sourceNode && sourceNode.type === 'section') ||
                                      (action === 'palette' && typeOrUuid === 'section');

            let position;

            if (isDraggingSection) {
                // Секция — ТОЛЬКО before/after на любом блоке
                position = y < height / 2 ? 'before' : 'after';
            } else if (y < threshold) {
                position = 'before';
            } else if (y > height - threshold) {
                position = 'after';
            } else if (this.isContainerType(node.type)) {
                position = 'inside';
            } else {
                position = y < height / 2 ? 'before' : 'after';
            }

            // Clear old hover, set new
            this.clearDragHover();
            this._hoverTarget = { uuid, position };
            this._hoverElement = block;

            const data = e.dataTransfer.getData('text/plain') || editor._dragData || '';
            const isValid = this.canDrop(data, node, position);

            if (position === 'inside') {
                block.classList.add(isValid ? 'drag-hover-inside' : 'drag-hover-invalid');
            } else if (position === 'before') {
                block.classList.add(isValid ? 'drag-hover-before' : 'drag-hover-invalid');
            } else if (position === 'after') {
                block.classList.add(isValid ? 'drag-hover-after' : 'drag-hover-invalid');
            }
        },

        canDrop(data, targetNode, position) {
            if (!data || !targetNode) return false;
            const parts = data.split(':');
            const action = parts[0]; // 'palette' or 'move'
            const typeOrUuid = parts[1];

            if (action === 'palette') {
                return this.canDropPalette(typeOrUuid, targetNode, position);
            }

            if (action === 'move') {
                return this.canDropMove(typeOrUuid, targetNode, position);
            }

            return false;
        },

        canDropPalette(type, targetNode, position) {
            // Section нельзя вложить никуда, кроме корня
            if (type === 'section') {
                // section можно только на корневой уровень (before/after другой секции)
                return position === 'before' || position === 'after';
            }

            if (position === 'inside') {
                // Внутрь можно дропать только в контейнеры
                return this.isContainerType(targetNode.type);
            }

            // before/after — можно рядом с любым блоком, у которого есть родитель
            if (position === 'before' || position === 'after') {
                return targetNode.parent !== null;
            }

            return false;
        },

        canDropMove(sourceUuid, targetNode, position) {
            // Нельзя дропнуть на самого себя
            if (sourceUuid === targetNode.uuid) return false;

            const sourceNode = this.nodes[sourceUuid];
            if (!sourceNode) return false;

            // Нельзя дропнуть предка внутрь его собственного потомка
            if (this.isDescendant(targetNode.uuid, sourceUuid)) return false;

            // Section: можно только before/after (перестановка), НЕЛЬЗЯ внутрь
            if (sourceNode.type === 'section') {
                return position !== 'inside';
            }

            // Для не-section: inside разрешён только в контейнеры
            if (position === 'inside') {
                return this.isContainerType(targetNode.type);
            }

            // before/after — всегда можно (меняем порядок)
            return true;
        },

        isDescendant(parentUuid, childUuid) {
            const node = this.nodes[childUuid];
            if (!node) return false;
            if (node.parent === parentUuid) return true;
            if (node.parent) return this.isDescendant(parentUuid, node.parent);
            return false;
        },

        handleDrop(e) {
            const data = e.dataTransfer.getData('text/plain') || editor._dragData || '';
            if (!data) return;

            const parts = data.split(':');
            const action = parts[0];
            const typeOrUuid = parts[1];

            if (!this._hoverTarget) {
                // Drop на пустую область — создаём новую секцию
                if (action === 'palette') {
                    this.addBlock(typeOrUuid, null, -1);
                }
                return;
            }

            const targetUuid = this._hoverTarget.uuid;
            const position = this._hoverTarget.position;
            const targetNode = this.nodes[targetUuid];
            if (!targetNode) return;

            // Проверка валидности
            if (!this.canDrop(data, targetNode, position)) return;

            if (action === 'palette') {
                this.handlePaletteDrop(typeOrUuid, targetUuid, targetNode, position);
            } else if (action === 'move') {
                this.handleMoveDrop(typeOrUuid, targetUuid, position);
            }

            this.clearDragHover();
        },

        handlePaletteDrop(type, targetUuid, targetNode, position) {
            if (position === 'inside') {
                this.addBlock(type, targetUuid, -1);
            } else if (position === 'before' || position === 'after') {
                const parentId = targetNode.parent;
                if (parentId) {
                    // Вставляем в родителя
                    const parent = this.nodes[parentId];
                    if (parent) {
                        const pos = parent.children.indexOf(targetUuid);
                        const insertPos = position === 'before' ? pos : pos + 1;
                        const cmd = this.cmdInsert(type, parentId, insertPos);
                        this.execute(cmd);
                    }
                } else {
                    // root-level (секции без родителя)
                    this.addBlock(type, null, -1);
                }
            }
        },

        handleMoveDrop(sourceUuid, targetUuid, position) {
            const sourceNode = this.nodes[sourceUuid];
            const targetNode = this.nodes[targetUuid];
            if (!sourceNode || !targetNode) return;

            // Секция — always root-level reorder
            if (sourceNode.type === 'section') {
                // Найти корневой родительский раздел цели
                let rootTarget = targetNode;
                while (rootTarget.parent && this.nodes[rootTarget.parent]) {
                    rootTarget = this.nodes[rootTarget.parent];
                }
                if (rootTarget && rootTarget.type === 'section' && !rootTarget.parent) {
                    this.reorderRoot(sourceUuid, rootTarget.uuid, position);
                }
                return;
            }

            if (position === 'inside') {
                if (this.isContainerType(targetNode.type)) {
                    const cmd = this.cmdMove(sourceUuid, targetUuid, -1);
                    this.execute(cmd);
                }
            } else if (position === 'before' || position === 'after') {
                const parentId = targetNode.parent;
                if (!parentId) {
                    this.reorderRoot(sourceUuid, targetUuid, position);
                    return;
                }
                const parent = this.nodes[parentId];
                if (parent) {
                    const pos = parent.children.indexOf(targetUuid);
                    const insertPos = position === 'before' ? pos : pos + 1;
                    const cmd = this.cmdMove(sourceUuid, parentId, insertPos);
                    this.execute(cmd);
                }
            }
        },

        reorderRoot(sourceUuid, targetUuid, position) {
            // Перестановка корневых блоков (секций)
            // Получаем все корневые узлы в текущем порядке
            const rootUuids = Object.keys(this.nodes).filter(id => this.nodes[id] && !this.nodes[id].parent);
            const srcIdx = rootUuids.indexOf(sourceUuid);
            const tgtIdx = rootUuids.indexOf(targetUuid);

            if (srcIdx === -1 || tgtIdx === -1) return;

            // Удаляем source из массива
            rootUuids.splice(srcIdx, 1);
            // Находим новую позицию target (индекс мог сместиться после удаления)
            const newTgtIdx = rootUuids.indexOf(targetUuid);
            if (newTgtIdx === -1) return;

            const insertPos = position === 'before' ? newTgtIdx : newTgtIdx + 1;
            rootUuids.splice(insertPos, 0, sourceUuid);

            // Перестраиваем nodes в новом порядке
            // (delete + re-add для сохранения порядка Object.keys)
            const temp = this.nodes[sourceUuid];
            delete this.nodes[sourceUuid];
            this.nodes[sourceUuid] = temp;

            this.markDirty();
            this.render();
            this.updateUndoButtons();
        },

        markDirty() {
            this.isDirty = true;
        },

        clearDragHover() {
            document.querySelectorAll('.canvas-block.drag-hover-inside, .canvas-block.drag-hover-before, .canvas-block.drag-hover-after, .canvas-block.drag-hover-invalid')
                .forEach(el => {
                    el.classList.remove('drag-hover-inside', 'drag-hover-before', 'drag-hover-after', 'drag-hover-invalid');
                });
            this._hoverTarget = null;
            this._hoverElement = null;
        },

        normalizeColor(val) {
            if (!val) return '#000000';
            // 3-digit hex → 6-digit (e.g. #333 → #333333)
            if (/^#[0-9a-fA-F]{3}$/.test(val)) {
                return '#' + val[1] + val[1] + val[2] + val[2] + val[3] + val[3];
            }
            // Named colors or invalid → default
            if (!/^#[0-9a-fA-F]{6}$/.test(val)) {
                return '#000000';
            }
            return val;
        },

        // === Utils ===
        escHtml(str) {
            const d = document.createElement('div');
            d.textContent = str;
            return d.innerHTML;
        },

        generateId(type) {
            const chars = 'abcdefghijklmnopqrstuvwxyz0123456789';
            let id = '';
            for (let i = 0; i < 6; i++) id += chars[Math.floor(Math.random() * chars.length)];
            return (type || 'blk') + '_' + id;
        }
    };

    // ============================================================
    // Command Classes
    // ============================================================

    class InsertCommand {
        constructor(type, parentId, position) {
            this.type = type;
            this.parentId = parentId;
            this.position = position;
            this.createdUuid = null;
            this.createdChildren = [];
        }

        execute(nodes) {
            const uuid = editor.generateId(this.type);
            this.createdUuid = uuid;

            const node = {
                uuid,
                type: this.type,
                parent: null,
                children: [],
                props: this.getDefaultProps(this.type),
                htmlId: '',
                preset: null,
                meta: { locked: false, hidden: false, label: this.type }
            };

            nodes[uuid] = node;

            // Create children based on type
            if (this.type === 'grid' || this.type === 'columns') {
                const count = parseInt(this.type === 'grid' ? '3' : '2');
                for (let i = 0; i < count; i++) {
                    const childUuid = editor.generateId('cell');
                    this.createdChildren.push(childUuid);
                    nodes[childUuid] = {
                        uuid: childUuid,
                        type: 'text',
                        parent: uuid,
                        children: [],
                        props: { content: `<p>Column ${i+1}</p>` },
                        htmlId: '',
                        preset: null,
                        meta: {}
                    };
                    node.children.push(childUuid);
                }
            }

            // Add to parent
            if (this.parentId && nodes[this.parentId]) {
                node.parent = this.parentId;
                const parent = nodes[this.parentId];
                if (this.position >= 0 && this.position < parent.children.length) {
                    parent.children.splice(this.position, 0, uuid);
                } else {
                    parent.children.push(uuid);
                }
            }
        }

        rollback(nodes) {
            if (this.createdUuid && nodes[this.createdUuid]) {
                // Remove from parent
                const node = nodes[this.createdUuid];
                if (node.parent && nodes[node.parent]) {
                    nodes[node.parent].children = nodes[node.parent].children.filter(c => c !== this.createdUuid);
                }
                // Remove children
                this.createdChildren.forEach(c => delete nodes[c]);
                delete nodes[this.createdUuid];
            }
        }

        getDefaultProps(type) {
            const defs = {
                heading: { content: 'Заголовок', style: { fontSize: '32px', fontWeight: '700' } },
                text: { content: '<p>Текст абзаца</p>' },
                button: { content: 'Кнопка', link: { type: 'url', url: '#', target: '_self' } },
                section: { spacing: { paddingTop: '60', paddingRight: '20', paddingBottom: '60', paddingLeft: '20', marginTop: '0', marginRight: '0', marginBottom: '0', marginLeft: '0' } },
                container: { style: { maxWidth: '1170px' } },
                grid: { content: '3', style: { gap: '24px' } },
                card: { style: { backgroundColor: '#ffffff' }, border: { style: 'solid', width: '1px', color: '#e8e8e8', radius: '8px' }, spacing: { paddingTop: '24', paddingRight: '24', paddingBottom: '24', paddingLeft: '24', marginTop: '0', marginRight: '0', marginBottom: '0', marginLeft: '0' } },
                columns: { content: '2', style: { gap: '20px' } },
                divider: { style: { borderColor: '#e0e0e0', borderWidth: '1px' } },
                spacer: { size: { width: 'auto', maxWidth: '', minHeight: '40px' } }
            };
            return defs[type] || {};
        }
    }

    class DeleteCommand {
        constructor(uuid) {
            this.uuid = uuid;
            this.savedNode = null;
            this.savedChildren = [];
        }

        execute(nodes) {
            const node = nodes[this.uuid];
            if (!node) return;

            this.savedNode = { ...node, children: [...node.children] };

            // Save children
            this.savedChildren = [];
            node.children.forEach(cid => {
                if (nodes[cid]) this.savedChildren.push({ ...nodes[cid], children: [...nodes[cid].children] });
            });

            // Remove from parent
            if (node.parent && nodes[node.parent]) {
                nodes[node.parent].children = nodes[node.parent].children.filter(c => c !== this.uuid);
            }

            // Delete recursively
            const toDelete = [this.uuid, ...node.children];
            toDelete.forEach(id => delete nodes[id]);
        }

        rollback(nodes) {
            if (!this.savedNode) return;
            nodes[this.uuid] = this.savedNode;
            this.savedChildren.forEach(sd => nodes[sd.uuid] = sd);

            const node = this.savedNode;
            if (node.parent && nodes[node.parent]) {
                nodes[node.parent].children.push(this.uuid);
            }
        }
    }

    class MoveCommand {
        constructor(uuid, newParentId, position) {
            this.uuid = uuid;
            this.newParentId = newParentId;
            this.position = position;
            this.oldParentId = null;
            this.oldPosition = -1;
        }

        execute(nodes) {
            const node = nodes[this.uuid];
            const newParent = nodes[this.newParentId];
            if (!node || !newParent) return;

            this.oldParentId = node.parent;
            if (node.parent && nodes[node.parent]) {
                this.oldPosition = nodes[node.parent].children.indexOf(this.uuid);
                nodes[node.parent].children = nodes[node.parent].children.filter(c => c !== this.uuid);
            }

            node.parent = this.newParentId;
            if (this.position >= 0 && this.position <= newParent.children.length) {
                newParent.children.splice(this.position, 0, this.uuid);
            } else {
                newParent.children.push(this.uuid);
            }
        }

        rollback(nodes) {
            const node = nodes[this.uuid];
            if (!node) return;

            // Remove from new parent
            if (nodes[this.newParentId]) {
                nodes[this.newParentId].children = nodes[this.newParentId].children.filter(c => c !== this.uuid);
            }

            // Restore to old parent
            if (this.oldParentId && nodes[this.oldParentId]) {
                node.parent = this.oldParentId;
                if (this.oldPosition >= 0) {
                    nodes[this.oldParentId].children.splice(this.oldPosition, 0, this.uuid);
                } else {
                    nodes[this.oldParentId].children.push(this.uuid);
                }
            }
        }
    }

    class UpdateCommand {
        constructor(uuid, props) {
            this.uuid = uuid;
            this.props = props;
            this.oldProps = null;
        }

        execute(nodes) {
            const node = nodes[this.uuid];
            if (!node) return;
            this.oldProps = JSON.parse(JSON.stringify(node.props));
            node.props = this.deepMerge(node.props, this.props);
        }

        rollback(nodes) {
            if (!this.oldProps) return;
            const node = nodes[this.uuid];
            if (node) node.props = this.oldProps;
        }

        deepMerge(a, b) {
            const result = { ...a };
            for (const key in b) {
                if (b[key] !== null && typeof b[key] === 'object' && !Array.isArray(b[key]) && typeof a[key] === 'object') {
                    result[key] = this.deepMerge(a[key], b[key]);
                } else {
                    result[key] = b[key];
                }
            }
            return result;
        }
    }

    class DuplicateCommand {
        constructor(uuid) {
            this.uuid = uuid;
            this.newUuids = [];
        }

        execute(nodes) {
            const source = nodes[this.uuid];
            if (!source) return;

            const cloneMap = {};
            this.cloneNode(this.uuid, nodes, cloneMap);

            // Place after original
            if (source.parent && nodes[source.parent]) {
                const pos = nodes[source.parent].children.indexOf(this.uuid);
                nodes[source.parent].children.splice(pos + 1, 0, cloneMap[this.uuid]);
            }
        }

        cloneNode(uuid, nodes, cloneMap) {
            const source = nodes[uuid];
            if (!source) return null;

            const newUuid = editor.generateId(source.type);
            this.newUuids.push(newUuid);
            cloneMap[uuid] = newUuid;

            const cloned = JSON.parse(JSON.stringify(source));
            cloned.uuid = newUuid;
            cloned.parent = source.parent ? (cloneMap[source.parent] || source.parent) : null;
            cloned.children = source.children.map(c => {
                const childUuid = this.cloneNode(c, nodes, cloneMap);
                return childUuid;
            });

            nodes[newUuid] = cloned;
            return newUuid;
        }

        rollback(nodes) {
            this.newUuids.forEach(id => {
                const node = nodes[id];
                if (node?.parent && nodes[node.parent]) {
                    nodes[node.parent].children = nodes[node.parent].children.filter(c => c !== id);
                }
                delete nodes[id];
            });
        }
    }

    // ============================================================
    // Boot
    // ============================================================
    document.addEventListener('DOMContentLoaded', () => editor.init());
    