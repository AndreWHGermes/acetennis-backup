<?php

/**
 * FileStorage — работа с JSON-файлами на диске.
 * Единая точка доступа к файлам проекта.
 */
class FileStorage {
    private string $basePath;
    private string $projectDir;

    public function __construct(string $projectName = 'current') {
        $this->basePath = __DIR__ . '/../../projects/';
        $this->projectDir = $this->basePath . $projectName . '/';
    }

    // === Страницы ===

    public function loadPage(string $slug): ?array {
        $path = $this->projectDir . 'pages/' . $slug . '.json';
        if (!file_exists($path)) return null;
        return json_decode(file_get_contents($path), true);
    }

    public function savePage(string $slug, array $data): bool {
        $dir = $this->projectDir . 'pages/';
        if (!is_dir($dir)) mkdir($dir, 0755, true);

        $data['_updated'] = time();
        $data['_schema'] = '0.1';

        return file_put_contents(
            $dir . $slug . '.json',
            json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)
        ) !== false;
    }

    public function deletePage(string $slug): bool {
        $path = $this->projectDir . 'pages/' . $slug . '.json';
        if (file_exists($path)) {
            return unlink($path);
        }
        return true;
    }

    public function listPages(): array {
        $dir = $this->projectDir . 'pages/';
        if (!is_dir($dir)) return [];

        $pages = [];
        foreach (glob($dir . '*.json') as $path) {
            $slug = basename($path, '.json');
            $data = json_decode(file_get_contents($path), true);
            $pages[] = [
                'slug' => $slug,
                'title' => $data['title'] ?? $slug,
                'updated' => $data['_updated'] ?? filemtime($path)
            ];
        }
        return $pages;
    }

    // === Компоненты ===

    public function loadComponent(string $uuid): ?array {
        $path = $this->projectDir . 'components/' . $uuid . '.json';
        if (!file_exists($path)) return null;
        return json_decode(file_get_contents($path), true);
    }

    public function saveComponent(string $uuid, array $data): bool {
        $dir = $this->projectDir . 'components/';
        if (!is_dir($dir)) mkdir($dir, 0755, true);
        return file_put_contents(
            $dir . $uuid . '.json',
            json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)
        ) !== false;
    }

    public function listComponents(): array {
        $dir = $this->projectDir . 'components/';
        if (!is_dir($dir)) return [];

        $components = [];
        foreach (glob($dir . '*.json') as $path) {
            $data = json_decode(file_get_contents($path), true);
            $components[] = [
                'uuid' => basename($path, '.json'),
                'name' => $data['name'] ?? basename($path, '.json'),
                'type' => $data['type'] ?? 'unknown'
            ];
        }
        return $components;
    }

    // === Пресеты ===

    public function loadPreset(string $slug): ?array {
        $path = $this->projectDir . 'presets/' . $slug . '.json';
        if (!file_exists($path)) return null;
        return json_decode(file_get_contents($path), true);
    }

    public function savePreset(string $slug, array $data): bool {
        $dir = $this->projectDir . 'presets/';
        if (!is_dir($dir)) mkdir($dir, 0755, true);
        return file_put_contents(
            $dir . $slug . '.json',
            json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)
        ) !== false;
    }

    public function listPresets(): array {
        $dir = $this->projectDir . 'presets/';
        if (!is_dir($dir)) return [];
        $presets = [];
        foreach (glob($dir . '*.json') as $path) {
            $data = json_decode(file_get_contents($path), true);
            $presets[] = [
                'slug' => basename($path, '.json'),
                'name' => $data['name'] ?? basename($path, '.json'),
                'type' => $data['type'] ?? 'unknown'
            ];
        }
        return $presets;
    }

    // === Проект ===

    public function loadProjectMeta(): ?array {
        $path = $this->projectDir . 'meta.json';
        if (!file_exists($path)) return null;
        return json_decode(file_get_contents($path), true);
    }

    public function saveProjectMeta(array $data): bool {
        return file_put_contents(
            $this->projectDir . 'meta.json',
            json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)
        ) !== false;
    }

    public function listProjects(): array {
        $path = $this->basePath . 'projects.json';
        if (!file_exists($path)) return [];
        return json_decode(file_get_contents($path), true) ?? [];
    }
}
