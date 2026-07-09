# WB Sales API: Баг quantity vs paymentSaleAmount

## Проблема
Парсер `parse_sales()` читал:
```python
quantity = item.get("quantity") or item.get("saleQty") or 1  # Всегда 1!
```

Поле `quantity` **отсутствует** в ответе WB API. Реальное количество = `paymentSaleAmount`.

## Масштаб
На 08.07.2026:
- **В БД**: 18 записей × 1 шт = 18 шт
- **Реально**: 18 записей × paymentSaleAmount = **177 единиц** (в 9.8 раз больше)
- **Выручка**: 11 841 ₽ (в БД) vs 112 295 ₽ (реальная) — занижение в 9.5 раз

## Исправление

### В парсере (локальная копия)
```python
quantity = _safe_int(item.get("paymentSaleAmount") or item.get("quantity") or item.get("saleQty") or 1, 1)
```

А также порядок price_rub: **priceWithDisc → totalPrice → forPay** (НЕ forPay первым!)

### В ClickHouse (для существующих данных)
```sql
INSERT INTO mp_analytics.raw_wb_sales
SELECT ..., JSONExtractInt(payload, 'paymentSaleAmount') AS real_qty, ...
FROM mp_analytics.raw_wb_sales
WHERE quantity != JSONExtractInt(payload, 'paymentSaleAmount') AND quantity = 1
```

### Автоматическое исправление
Hermes cron `wb-sales-quantity-fix` (job_id: fb1877e782ff) запускается в :07/:37 каждого часа, исправляет quantity и перестраивает stg_sales → mrt_sales_daily.

## API Response (полный набор полей)
```
date, lastChangeDate, warehouseName, warehouseType, countryName,
oblastOkrugName, regionName, supplierArticle, nmId, barcode,
category, subject, brand, techSize, incomeID, isSupply, isRealization,
totalPrice, discountPercent, spp, paymentSaleAmount, forPay,
finishedPrice, priceWithDisc, saleID, sticker, gNumber, srid
```
