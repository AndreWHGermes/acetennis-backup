<?php

interface Command {
    public function execute(Document &$doc): void;
    public function rollback(Document &$doc): void;
    public function getType(): string;
    public function getDescription(): string;
}

// ============================================================

class InsertNodeCommand implements Command {
    private Node $node;
    private ?string $parentId;
    private int $position;
    private bool $wasExecuted = false;

    public function __construct(Node $node, ?string $parentId = null, int $position = -1) {
        $this->node = $node;
        $this->parentId = $parentId;
        $this->position = $position;
    }

    public function execute(Document &$doc): void {
        $doc->addNode($this->node);
        if ($this->parentId) {
            $doc->moveNode($this->node->uuid, $this->parentId, $this->position);
        }
        $this->wasExecuted = true;
    }

    public function rollback(Document &$doc): void {
        $doc->removeNode($this->node->uuid);
        $this->wasExecuted = false;
    }

    public function getType(): string { return 'insert'; }
    public function getDescription(): string { return "Insert {$this->node->type} ({$this->node->uuid})"; }
    public function getNodeUuid(): string { return $this->node->uuid; }
}

// ============================================================

class DeleteNodeCommand implements Command {
    private string $nodeUuid;
    private ?array $savedNode = null;
    private ?string $savedParentId = null;
    private int $savedPosition = -1;
    private ?array $savedChildren = null;

    public function __construct(string $nodeUuid) {
        $this->nodeUuid = $nodeUuid;
    }

    public function execute(Document &$doc): void {
        $node = $doc->getNode($this->nodeUuid);
        if (!$node) return;

        $this->savedNode = $node->toArray();
        $this->savedParentId = $node->parent;

        if ($node->parent) {
            $parent = $doc->getNode($node->parent);
            if ($parent) {
                $this->savedPosition = array_search($this->nodeUuid, $parent->children);
            }
        }

        // Сохраняем поддерево для rollback
        $this->saveSubtree($doc, $node);

        $doc->removeNode($this->nodeUuid);
    }

    private function saveSubtree(Document &$doc, Node $node): void {
        $this->savedChildren = [];
        foreach ($node->children as $childUuid) {
            $child = $doc->getNode($childUuid);
            if ($child) {
                $this->savedChildren[] = $child->toArray();
            }
        }
    }

    public function rollback(Document &$doc): void {
        if (!$this->savedNode) return;

        // Восстанавливаем узел
        $node = Node::fromArray($this->savedNode);
        $doc->addNode($node);

        // Восстанавливаем детей
        if ($this->savedChildren) {
            foreach ($this->savedChildren as $childData) {
                $child = Node::fromArray($childData);
                $child->parent = $this->nodeUuid;
                $doc->addNode($child);
                $node->children[] = $child->uuid;
            }
        }

        // Восстанавливаем позицию в родителе
        if ($this->savedParentId) {
            $doc->moveNode($this->nodeUuid, $this->savedParentId, $this->savedPosition);
        }
    }

    public function getType(): string { return 'delete'; }
    public function getDescription(): string { return "Delete {$this->nodeUuid}"; }
}

// ============================================================

class MoveNodeCommand implements Command {
    private string $nodeUuid;
    private string $newParentId;
    private int $newPosition;
    private ?string $oldParentId = null;
    private int $oldPosition = -1;

    public function __construct(string $nodeUuid, string $newParentId, int $newPosition = -1) {
        $this->nodeUuid = $nodeUuid;
        $this->newParentId = $newParentId;
        $this->newPosition = $newPosition;
    }

    public function execute(Document &$doc): void {
        $node = $doc->getNode($this->nodeUuid);
        if (!$node) return;

        $this->oldParentId = $node->parent;

        if ($node->parent) {
            $oldParent = $doc->getNode($node->parent);
            if ($oldParent) {
                $this->oldPosition = array_search($this->nodeUuid, $oldParent->children);
            }
        }

        $doc->moveNode($this->nodeUuid, $this->newParentId, $this->newPosition);
    }

    public function rollback(Document &$doc): void {
        if ($this->oldParentId) {
            $doc->moveNode($this->nodeUuid, $this->oldParentId, $this->oldPosition);
        }
    }

    public function getType(): string { return 'move'; }
    public function getDescription(): string { return "Move {$this->nodeUuid}"; }
}

// ============================================================

class UpdateNodeCommand implements Command {
    private string $nodeUuid;
    private array $newProps;
    private ?array $oldProps = null;

    public function __construct(string $nodeUuid, array $newProps) {
        $this->nodeUuid = $nodeUuid;
        $this->newProps = $newProps;
    }

    public function execute(Document &$doc): void {
        $node = $doc->getNode($this->nodeUuid);
        if (!$node) return;
        $this->oldProps = $node->props;
        $node->props = array_replace_recursive($node->props, $this->newProps);
    }

    public function rollback(Document &$doc): void {
        if ($this->oldProps) {
            $node = $doc->getNode($this->nodeUuid);
            if ($node) {
                $node->props = $this->oldProps;
            }
        }
    }

    public function getType(): string { return 'update'; }
    public function getDescription(): string { return "Update {$this->nodeUuid}"; }
}

// ============================================================

class DuplicateNodeCommand implements Command {
    private string $sourceUuid;
    private ?string $newUuid = null;

    public function __construct(string $sourceUuid) {
        $this->sourceUuid = $sourceUuid;
    }

    public function execute(Document &$doc): void {
        $source = $doc->getNode($this->sourceUuid);
        if (!$source) return;

        $this->deepClone($doc, $source, $source->parent);
    }

    private function deepClone(Document &$doc, Node $source, ?string $newParentId): void {
        $data = $source->toArray();
        unset($data['uuid']);
        $data['parent'] = $newParentId;
        $clone = new Node($data);

        if (!$this->newUuid) {
            $this->newUuid = $clone->uuid;
        }

        $doc->addNode($clone);

        foreach ($source->children as $childUuid) {
            $child = $doc->getNode($childUuid);
            if ($child) {
                $this->deepClone($doc, $child, $clone->uuid);
            }
        }

        // Вставляем после оригинала
        $parent = $doc->getNode($newParentId ?? '');
        if ($parent) {
            $pos = array_search($this->sourceUuid, $parent->children);
            if ($pos !== false) {
                array_splice($parent->children, $pos + 1, 0, $clone->uuid);
            }
        }
    }

    public function rollback(Document &$doc): void {
        if ($this->newUuid) {
            $doc->removeNode($this->newUuid);
        }
    }

    public function getType(): string { return 'duplicate'; }
    public function getDescription(): string { return "Duplicate {$this->sourceUuid}"; }
}
