<?php
require_once __DIR__ . '/Command.php';

/**
 * CommandBus — единая точка входа для всех изменений документа.
 * Каждая команда выполняется, записывается в историю и может быть отменена.
 */
class CommandBus {
    private History $history;

    public function __construct(?History $history = null) {
        $this->history = $history ?? new History();
    }

    public function dispatch(Command $cmd, Document &$doc): void {
        $cmd->execute($doc);
        $this->history->push($cmd);
    }

    public function undo(Document &$doc): ?Command {
        return $this->history->undo($doc);
    }

    public function redo(Document &$doc): ?Command {
        return $this->history->redo($doc);
    }

    public function getHistory(): History {
        return $this->history;
    }
}

/**
 * History — стек команд для Undo/Redo.
 */
class History {
    /** @var Command[] */
    private array $commands = [];
    private int $cursor = -1;
    private int $maxStack = 100;

    public function __construct(int $maxStack = 100) {
        $this->maxStack = $maxStack;
    }

    public function push(Command $cmd): void {
        // Удаляем всё, что после курсора (redo-стек)
        if ($this->cursor < count($this->commands) - 1) {
            $this->commands = array_slice($this->commands, 0, $this->cursor + 1);
        }

        $this->commands[] = $cmd;
        $this->cursor = count($this->commands) - 1;

        // Ограничиваем размер стека
        if (count($this->commands) > $this->maxStack) {
            array_shift($this->commands);
            $this->cursor--;
        }
    }

    public function undo(Document &$doc): ?Command {
        if ($this->cursor < 0) return null;
        $cmd = $this->commands[$this->cursor];
        $cmd->rollback($doc);
        $this->cursor--;
        return $cmd;
    }

    public function redo(Document &$doc): ?Command {
        if ($this->cursor >= count($this->commands) - 1) return null;
        $this->cursor++;
        $cmd = $this->commands[$this->cursor];
        $cmd->execute($doc);
        return $cmd;
    }

    public function canUndo(): bool {
        return $this->cursor >= 0;
    }

    public function canRedo(): bool {
        return $this->cursor < count($this->commands) - 1;
    }

    public function toArray(): array {
        return [
            'canUndo' => $this->canUndo(),
            'canRedo' => $this->canRedo(),
            'count' => count($this->commands),
            'cursor' => $this->cursor,
            'commands' => array_map(fn($c) => [
                'type' => $c->getType(),
                'description' => $c->getDescription()
            ], $this->commands)
        ];
    }

    public function fromArray(array $data): void {
        // История не восстанавливается из JSON
        // При загрузке страницы история начинается заново
        $this->commands = [];
        $this->cursor = -1;
    }
}
