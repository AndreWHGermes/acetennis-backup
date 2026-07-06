# Dashboard Auto-Refresh Pattern

## React implementation

```jsx
const [lastUpdated, setLastUpdated] = useState(null);
const REFRESH_INTERVAL = 60_000; // 60 seconds

const fetchData = useCallback(() => {
  // ... fetch all API endpoints ...
  Promise.all([...]).then(() => {
    setLastUpdated(new Date());
  });
}, [searchParams]);

useEffect(() => {
  const cancel = fetchData();
  const interval = setInterval(fetchData, REFRESH_INTERVAL);
  return () => {
    if (typeof cancel === "function") cancel();
    clearInterval(interval);
  };
}, [fetchData]);
```

## UI indicator
```jsx
{lastUpdated && (
  <div className="flex items-center justify-between gap-2 px-1">
    <div className="flex items-center gap-1.5">
      <span className="w-1.5 h-1.5 rounded-full bg-[var(--color-success)] animate-pulse" />
      <span className="text-[10px] text-[var(--color-on-surface-variant)]">
        Данные актуальны на {lastUpdated.toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit", second: "2-digit" })}
      </span>
    </div>
    <span className="text-[10px] text-[var(--color-on-surface-variant)]">
      автообновление каждые 60с
    </span>
  </div>
)}
```

Uses `useCallback` for the fetch function, `setInterval` + `clearInterval` for cleanup.
