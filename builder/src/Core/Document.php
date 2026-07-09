<?php
require_once __DIR__ . '/Node.php';

/**
 * Document — модель страницы.
 * Содержит дерево узлов и мета-информацию.
 */
class Document {
    public string $id;
    public string $title;
    public string $slug;
    public array $seo;    // { title, description }
    public array $globalStyles; // [ { selector, rules } ]

    /** @var Node[] индекс по UUID */
    private array $nodes = [];

    public function __construct(array $data = []) {
        $this->id = $data['id'] ?? '';
        $this->title = $data['title'] ?? 'Новая страница';
        $this->slug = $data['slug'] ?? '';
        $this->seo = $data['seo'] ?? ['title' => '', 'description' => ''];
        $this->globalStyles = $data['globalStyles'] ?? [];

        if (isset($data['nodes']) && is_array($data['nodes'])) {
            foreach ($data['nodes'] as $nodeData) {
                $node = Node::fromArray($nodeData);
                $this->nodes[$node->uuid] = $node;
            }
        }
    }

    // === Управление узлами ===

    public function addNode(Node $node): void {
        $this->nodes[$node->uuid] = $node;
    }

    public function getNode(string $uuid): ?Node {
        return $this->nodes[$uuid] ?? null;
    }

    public function removeNode(string $uuid): bool {
        $node = $this->getNode($uuid);
        if (!$node) return false;

        // Удаляем из родителя
        if ($node->parent) {
            $parent = $this->getNode($node->parent);
            if ($parent) {
                $parent->children = array_values(array_filter($parent->children, fn($c) => $c !== $uuid));
            }
        }

        // Рекурсивно удаляем детей
        foreach ($node->children as $childUuid) {
            $this->removeNode($childUuid);
        }

        unset($this->nodes[$uuid]);
        return true;
    }

    public function moveNode(string $uuid, string $newParentId, int $position = -1): bool {
        $node = $this->getNode($uuid);
        $newParent = $this->getNode($newParentId);
        if (!$node || !$newParent) return false;
        if (!$newParent->isContainer()) return false;

        // Удаляем из старого родителя
        if ($node->parent) {
            $oldParent = $this->getNode($node->parent);
            if ($oldParent) {
                $oldParent->children = array_values(array_filter($oldParent->children, fn($c) => $c !== $uuid));
            }
        }

        // Добавляем в нового родителя
        $node->parent = $newParentId;
        if ($position < 0 || $position >= count($newParent->children)) {
            $newParent->children[] = $uuid;
        } else {
            array_splice($newParent->children, $position, 0, $uuid);
        }

        return true;
    }

    public function insertBefore(string $uuid, string $targetId): bool {
        $node = $this->getNode($uuid);
        $target = $this->getNode($targetId);
        if (!$node || !$target) return false;

        $parent = $this->getNode($target->parent ?? '');
        if (!$parent) return false;

        // Удаляем из старого родителя
        if ($node->parent) {
            $oldParent = $this->getNode($node->parent);
            if ($oldParent) {
                $oldParent->children = array_values(array_filter($oldParent->children, fn($c) => $c !== $uuid));
            }
        }

        $pos = array_search($targetId, $parent->children);
        if ($pos === false) return false;

        $node->parent = $target->parent;
        array_splice($parent->children, $pos, 0, $uuid);
        return true;
    }

    public function insertAfter(string $uuid, string $targetId): bool {
        $node = $this->getNode($uuid);
        $target = $this->getNode($targetId);
        if (!$node || !$target) return false;

        $parent = $this->getNode($target->parent ?? '');
        if (!$parent) return false;

        if ($node->parent) {
            $oldParent = $this->getNode($node->parent);
            if ($oldParent) {
                $oldParent->children = array_values(array_filter($oldParent->children, fn($c) => $c !== $uuid));
            }
        }

        $pos = array_search($targetId, $parent->children);
        if ($pos === false) return false;

        $node->parent = $target->parent;
        array_splice($parent->children, $pos + 1, 0, $uuid);
        return true;
    }

    // === Валидация ===

    public function validate(): array {
        $errors = [];
        foreach ($this->nodes as $uuid => $node) {
            // Проверка parent
            if ($node->parent && !isset($this->nodes[$node->parent])) {
                $errors[] = "Node {$uuid}: parent {$node->parent} not found";
            }
            // Проверка children
            foreach ($node->children as $childUuid) {
                if (!isset($this->nodes[$childUuid])) {
                    $errors[] = "Node {$uuid}: child {$childUuid} not found";
                }
            }
        }
        return $errors;
    }

    // === Сериализация ===

    public function getRootNodes(): array {
        return array_values(array_filter($this->nodes, fn($n) => $n->parent === null));
    }

    public function toArray(): array {
        return [
            'id' => $this->id,
            'title' => $this->title,
            'slug' => $this->slug,
            'seo' => $this->seo,
            'globalStyles' => $this->globalStyles,
            'nodes' => array_values(array_map(fn($n) => $n->toArray(), $this->nodes))
        ];
    }

    public static function fromArray(array $data): self {
        return new self($data);
    }
}
