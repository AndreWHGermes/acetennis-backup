<?php
/**
 * Node — элемент дерева документа.
 * Каждый узел имеет UUID, тип, родителя, детей и единую структуру Props.
 */
class Node {
    public string $uuid;
    public string $type;
    public ?string $parent;
    public array $children;   // string[] UUIDs
    public array $props;      // полная структура настроек
    public string $htmlId;
    public ?string $preset;
    public array $meta;       // { locked, hidden, label }

    public function __construct(array $data = []) {
        $this->type = $data['type'] ?? 'unknown';
        $this->uuid = $data['uuid'] ?? $this->generateId();
        $this->parent = $data['parent'] ?? null;
        $this->children = $data['children'] ?? [];
        $this->props = $data['props'] ?? self::defaultProps();
        $this->htmlId = $data['htmlId'] ?? '';
        $this->preset = $data['preset'] ?? null;
        $this->meta = $data['meta'] ?? ['locked' => false, 'hidden' => false, 'label' => ''];
    }

    public static function defaultProps(): array {
        return [
            'content' => '',
            'style' => [],
            'size' => ['width' => 'auto', 'maxWidth' => '', 'minHeight' => ''],
            'spacing' => [
                'paddingTop' => '0', 'paddingRight' => '0', 'paddingBottom' => '0', 'paddingLeft' => '0',
                'marginTop' => '0', 'marginRight' => 'auto', 'marginBottom' => '0', 'marginLeft' => 'auto'
            ],
            'typography' => ['fontFamily' => '', 'fontSize' => '', 'fontWeight' => '', 'textTransform' => '', 'letterSpacing' => '', 'lineHeight' => ''],
            'background' => ['type' => 'none', 'color' => '', 'image' => '', 'position' => 'center center', 'size' => 'cover', 'repeat' => 'no-repeat'],
            'border' => ['style' => 'none', 'width' => '1px', 'color' => '#e0e0e0', 'radius' => '4px'],
            'shadow' => ['type' => 'none', 'x' => '0', 'y' => '2px', 'blur' => '8px', 'spread' => '0', 'color' => 'rgba(0,0,0,0.1)'],
            'animation' => ['type' => 'none', 'duration' => '0.3s', 'delay' => '0s', 'easing' => 'ease'],
            'responsive' => ['hideDesktop' => false, 'hideTablet' => false, 'hideMobile' => false],
            'link' => ['type' => 'none', 'url' => '', 'target' => '_self'],
            'custom' => ['cssClass' => '', 'htmlId' => '', 'attributes' => []]
        ];
    }

    public function isContainer(): bool {
        return in_array($this->type, ['section', 'container', 'grid', 'card', 'columns', 'accordion']);
    }

    public function isLeaf(): bool {
        return !$this->isContainer();
    }

    public function toArray(): array {
        return [
            'uuid' => $this->uuid,
            'type' => $this->type,
            'parent' => $this->parent,
            'children' => $this->children,
            'props' => $this->props,
            'htmlId' => $this->htmlId,
            'preset' => $this->preset,
            'meta' => $this->meta
        ];
    }

    public static function fromArray(array $data): self {
        return new self($data);
    }

    public static function createDefault(string $type): self {
        $node = new self(['type' => $type]);
        switch ($type) {
            case 'heading':
                $node->props['content'] = 'Заголовок';
                $node->props['style'] = ['fontSize' => '32px', 'fontWeight' => '700'];
                break;
            case 'text':
                $node->props['content'] = '<p>Текст абзаца</p>';
                break;
            case 'button':
                $node->props['content'] = 'Кнопка';
                $node->props['link'] = ['type' => 'url', 'url' => '#', 'target' => '_self'];
                break;
            case 'image':
                $node->props['content'] = '';
                $node->props['custom'] = ['src' => '', 'alt' => ''];
                break;
            case 'divider':
                $node->props['style'] = ['borderColor' => '#e0e0e0', 'borderWidth' => '1px'];
                break;
            case 'spacer':
                $node->props['size'] = ['width' => 'auto', 'maxWidth' => '', 'minHeight' => '40px'];
                break;
            case 'section':
                $node->props['spacing'] = ['paddingTop' => '60', 'paddingRight' => '20', 'paddingBottom' => '60', 'paddingLeft' => '20',
                    'marginTop' => '0', 'marginRight' => '0', 'marginBottom' => '0', 'marginLeft' => '0'];
                break;
            case 'container':
                $node->props['style'] = ['maxWidth' => '1170px'];
                break;
            case 'grid':
                $node->props['content'] = '3';
                $node->props['style'] = ['gap' => '24px'];
                break;
            case 'card':
                $node->props['style'] = ['backgroundColor' => '#ffffff'];
                $node->props['border'] = ['style' => 'solid', 'width' => '1px', 'color' => '#e8e8e8', 'radius' => '8px'];
                $node->props['spacing'] = ['paddingTop' => '24', 'paddingRight' => '24', 'paddingBottom' => '24', 'paddingLeft' => '24',
                    'marginTop' => '0', 'marginRight' => '0', 'marginBottom' => '0', 'marginLeft' => '0'];
                break;
            case 'columns':
                $node->props['content'] = '2';
                $node->props['style'] = ['gap' => '20px'];
                break;
        }
        return $node;
    }

    private function generateId(): string {
        $chars = 'abcdefghijklmnopqrstuvwxyz0123456789';
        $id = substr(str_shuffle($chars), 0, 8);
        return $this->type . '_' . $id;
    }
}
