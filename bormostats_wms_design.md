# WMS Module Design for BormoStats

## Architecture Overview

Following the BormoStats pattern:

| Layer | Technology | Pattern |
|-------|-----------|---------|
| Backend | FastAPI async | Pydantic models → Service → ClickHouse |
| Frontend | React 19 + Vite + TailwindCSS | Pages + shared components |
| Database | ClickHouse (analytics) + Redis (cache/queue) | ReplacingMergeTree + dim/raw layers |
| Workers | Celery | Periodic beat + queued tasks |
| Auth | X-API-Key + Org roles | `require_admin_key_or_org_role` |

---

## 1. ClickHouse Migrations — New File

**File:** `warehouse/migrations/0021_wms.sql`

```sql
-- ============================================================
-- WMS: Warehouses, Locations, Receiving, Tasks, Labels, Shipping
-- ============================================================

-- 1a. WAREHOUSES — складские помещения
CREATE TABLE IF NOT EXISTS dim_warehouse
(
  warehouse_id String,
  organization_id LowCardinality(String),
  name String,
  code String,                         -- короткий код (WH-001)
  address String DEFAULT '',
  contact_person String DEFAULT '',
  contact_phone String DEFAULT '',
  is_active UInt8 DEFAULT 1,
  created_at DateTime DEFAULT now(),
  updated_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, warehouse_id);

-- 1b. LOCATIONS — адресное хранение (ряд/стеллаж/полка/ячейка)
CREATE TABLE IF NOT EXISTS dim_location
(
  location_id String,
  warehouse_id String,
  organization_id LowCardinality(String),
  zone String DEFAULT '',              -- зона (приёмка/хранение/отгрузка)
  aisle String DEFAULT '',             -- ряд
  rack String DEFAULT '',              -- стеллаж
  shelf String DEFAULT '',             -- полка
  bin String DEFAULT '',               -- ячейка
  barcode String DEFAULT '',           -- штрихкод ячейки
  capacity_kg Nullable(Float64),       -- макс. вес
  capacity_m3 Nullable(Float64),       -- макс. объём
  is_pallet UInt8 DEFAULT 0,           -- паллетное место
  is_active UInt8 DEFAULT 1,
  created_at DateTime DEFAULT now(),
  updated_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, warehouse_id, location_id);

CREATE TABLE IF NOT EXISTS dim_location_type
(
  type_id String,
  organization_id LowCardinality(String),
  name String,                         -- "Приёмка", "Хранение", "Комплектация", "Отгрузка"
  code String,                         -- RECEIVING, STORAGE, PICKING, SHIPPING
  created_at DateTime DEFAULT now()
)
ENGINE = TinyLog;

-- 2. SUPPLIERS — поставщики (для приходов)
CREATE TABLE IF NOT EXISTS dim_supplier
(
  supplier_id String,
  organization_id LowCardinality(String),
  name String,
  code String DEFAULT '',
  inn Nullable(String),                -- ИНН
  contact_person String DEFAULT '',
  contact_phone String DEFAULT '',
  is_active UInt8 DEFAULT 1,
  created_at DateTime DEFAULT now(),
  updated_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, supplier_id);

-- 3. RECEIVING — приход товара (поставки)
CREATE TABLE IF NOT EXISTS dim_receiving
(
  receiving_id String,
  organization_id LowCardinality(String),
  warehouse_id String,
  supplier_id Nullable(String),
  doc_number String DEFAULT '',        -- номер документа поставщика
  doc_date Nullable(Date),
  status Enum8(
    'expected' = 1,                    -- ожидается
    'in_progress' = 2,                 -- в приёмке
    'completed' = 3,                   -- принят
    'cancelled' = 4                    -- отменён
  ) DEFAULT 'expected',
  total_items UInt32 DEFAULT 0,
  accepted_items UInt32 DEFAULT 0,
  created_by Nullable(String),         -- user_id
  received_by Nullable(String),
  notes String DEFAULT '',
  created_at DateTime DEFAULT now(),
  updated_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, warehouse_id, receiving_id);

-- 3b. RECEIVING ITEMS — товарные позиции прихода
CREATE TABLE IF NOT EXISTS stg_receiving_item
(
  item_id String,
  receiving_id String,
  organization_id LowCardinality(String),
  product_id String,
  sku String DEFAULT '',
  expected_qty UInt32 DEFAULT 0,
  accepted_qty UInt32 DEFAULT 0,
  rejected_qty UInt32 DEFAULT 0,
  rejection_reason String DEFAULT '',
  cost_price Nullable(Float64),        -- цена закупки
  location_id Nullable(String),        -- куда размещено
  created_at DateTime DEFAULT now()
)
ENGINE = MergeTree
ORDER BY (organization_id, receiving_id, item_id);

-- 4. TASKS — задания кладовщику
CREATE TABLE IF NOT EXISTS wms_task
(
  task_id String,
  organization_id LowCardinality(String),
  warehouse_id String,
  task_type Enum8(
    'picking' = 1,                     — сборка заказа
    'packing' = 2,                     — упаковка
    'shipping' = 3,                    — отгрузка
    'moving' = 4,                      — перемещение
    'receiving' = 5,                   — приёмка
    'inventory' = 6,                   — инвентаризация
    'relocation' = 7                   — перекладка с места на место
  ),
  priority UInt8 DEFAULT 5,            — 1 (крит.) → 10 (низк.)
  status Enum8(
    'new' = 1,
    'assigned' = 2,
    'in_progress' = 3,
    'completed' = 4,
    'cancelled' = 5
  ) DEFAULT 'new',
  assignee_id Nullable(String),        -- user_id кладовщика
  source_location_id Nullable(String), -- откуда (для перемещений)
  target_location_id Nullable(String), -- куда
  reference_type String DEFAULT '',    -- 'order', 'transfer', 'receiving'
  reference_id String DEFAULT '',
  notes String DEFAULT '',
  due_at Nullable(DateTime),
  completed_at Nullable(DateTime),
  created_by String DEFAULT '',
  created_at DateTime DEFAULT now(),
  updated_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, warehouse_id, status, task_id);

-- 4b. TASK ITEMS — позиции задания
CREATE TABLE IF NOT EXISTS stg_task_item
(
  task_item_id String,
  task_id String,
  organization_id LowCardinality(String),
  product_id String,
  sku String DEFAULT '',
  location_id Nullable(String),
  expected_qty UInt32 DEFAULT 0,
  picked_qty UInt32 DEFAULT 0,
  created_at DateTime DEFAULT now()
)
ENGINE = MergeTree
ORDER BY (organization_id, task_id, task_item_id);

-- 5. LABELS — этикетки/штрихкоды
CREATE TABLE IF NOT EXISTS wms_label
(
  label_id String,
  organization_id LowCardinality(String),
  warehouse_id String,
  label_type Enum8(
    'product' = 1,                     — этикетка товара
    'pallet' = 2,                      — паллетная
    'location' = 3,                    — этикетка ячейки
    'batch' = 4,                       — партия
    'order' = 5                        — заказ
  ),
  barcode String,                      -- GS1-128 / EAN-13 / Code128
  product_id Nullable(String),
  sku Nullable(String),
  batch_id Nullable(String),
  location_id Nullable(String),
  reference_type String DEFAULT '',
  reference_id String DEFAULT '',
  qty Nullable(UInt32),
  printed_by Nullable(String),
  printed_at Nullable(DateTime),
  print_count UInt16 DEFAULT 1,
  created_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(print_count)
ORDER BY (organization_id, warehouse_id, barcode);

-- 6. SHIPPING — отгрузки
CREATE TABLE IF NOT EXISTS wms_shipment
(
  shipment_id String,
  organization_id LowCardinality(String),
  warehouse_id String,
  marketplace Enum8('wb' = 1, 'ozon' = 2, 'direct' = 3),
  account_id Nullable(String),
  status Enum8(
    'preparing' = 1,                   — формируется
    'ready' = 2,                       — готов к отгрузке
    'in_transit' = 3,                  — передан перевозчику
    'delivered' = 4,                   — доставлен
    'cancelled' = 5
  ) DEFAULT 'preparing',
  marketplace_shipment_id Nullable(String), -- ID отгрузки в Ozon/WB
  marketplace_order_ids Array(String) DEFAULT [], -- номера заказов в составе
  carrier String DEFAULT '',           -- перевозчик
  tracking_number String DEFAULT '',
  total_weight_kg Nullable(Float64),
  total_volume_m3 Nullable(Float64),
  total_items UInt32 DEFAULT 0,
  shipped_at Nullable(DateTime),
  created_by String DEFAULT '',
  created_at DateTime DEFAULT now(),
  updated_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, warehouse_id, marketplace, status);

-- 6b. SHIPMENT ITEMS
CREATE TABLE IF NOT EXISTS stg_shipment_item
(
  shipment_item_id String,
  shipment_id String,
  organization_id LowCardinality(String),
  product_id String,
  sku String DEFAULT '',
  quantity UInt32 DEFAULT 0,
  ozon_posting_number Nullable(String), -- для Ozon
  wb_order_id Nullable(String),         -- для WB
  label_id Nullable(String),
  created_at DateTime DEFAULT now()
)
ENGINE = MergeTree
ORDER BY (organization_id, shipment_id, shipment_item_id);

-- 7. TRANSFERS — перемещения между складами
CREATE TABLE IF NOT EXISTS wms_transfer
(
  transfer_id String,
  organization_id LowCardinality(String),
  from_warehouse_id String,
  to_warehouse_id String,
  status Enum8(
    'draft' = 1,
    'in_transit' = 2,
    'received' = 3,
    'cancelled' = 4
  ) DEFAULT 'draft',
  total_items UInt32 DEFAULT 0,
  shipped_at Nullable(DateTime),
  received_at Nullable(DateTime),
  created_by Nullable(String),
  notes String DEFAULT '',
  created_at DateTime DEFAULT now(),
  updated_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (organization_id, from_warehouse_id, status);

-- 7b. TRANSFER ITEMS
CREATE TABLE IF NOT EXISTS stg_transfer_item
(
  transfer_item_id String,
  transfer_id String,
  organization_id LowCardinality(String),
  product_id String,
  sku String DEFAULT '',
  quantity UInt32 DEFAULT 0,
  from_location_id Nullable(String),
  to_location_id Nullable(String),
  created_at DateTime DEFAULT now()
)
ENGINE = MergeTree
ORDER BY (organization_id, transfer_id, transfer_item_id);

-- 8. INVENTORY — инвентаризация (счёты)
CREATE TABLE IF NOT EXISTS wms_inventory
(
  inventory_id String,
  organization_id LowCardinality(String),
  warehouse_id String,
  location_id Nullable(String),
  status Enum8(
    'planned' = 1,
    'in_progress' = 2,
    'completed' = 3
  ) DEFAULT 'planned',
  counted_at Nullable(DateTime),
  counted_by Nullable(String),
  notes String DEFAULT '',
  created_at DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(counted_at)
ORDER BY (organization_id, warehouse_id, status);

-- 8b. INVENTORY ITEMS
CREATE TABLE IF NOT EXISTS stg_inventory_item
(
  inventory_item_id String,
  inventory_id String,
  organization_id LowCardinality(String),
  product_id String,
  sku String DEFAULT '',
  location_id Nullable(String),
  expected_qty UInt32 DEFAULT 0,
  actual_qty UInt32 DEFAULT 0,
  difference Int32 DEFAULT 0,
  created_at DateTime DEFAULT now()
)
ENGINE = MergeTree
ORDER BY (organization_id, inventory_id, product_id);

-- 9. MV — материализованное представление для текущих остатков по WMS
-- (суммирует приход - отгрузка + коррекции)
CREATE MATERIALIZED VIEW IF NOT EXISTS mrt_wms_stock_current
ENGINE = AggregatingMergeTree
ORDER BY (organization_id, warehouse_id, product_id, location_id)
AS SELECT
  organization_id,
  '' AS warehouse_id,
  '' AS product_id,
  '' AS location_id,
  0 AS stock_qty
WHERE 1=0;  -- будет заполняться через ETL
```

---

## 2. Backend Models — New Files

### 2.1. `backend/app/models/wms.py`

```python
"""WMS models — warehouses, receiving, tasks, labels, shipping, transfers."""

from __future__ import annotations

from datetime import date, datetime
from enum import IntEnum

from pydantic import BaseModel, Field


# -- Enums -------------------------------------------------------------------

class ReceivingStatus(IntEnum):
    expected = 1
    in_progress = 2
    completed = 3
    cancelled = 4


class TaskType(IntEnum):
    picking = 1
    packing = 2
    shipping = 3
    moving = 4
    receiving = 5
    inventory = 6
    relocation = 7


class TaskStatus(IntEnum):
    new = 1
    assigned = 2
    in_progress = 3
    completed = 4
    cancelled = 5


class LabelType(IntEnum):
    product = 1
    pallet = 2
    location = 3
    batch = 4
    order = 5


class ShipmentStatus(IntEnum):
    preparing = 1
    ready = 2
    in_transit = 3
    delivered = 4
    cancelled = 5


class MarketplaceEnum(IntEnum):
    wb = 1
    ozon = 2
    direct = 3


class TransferStatus(IntEnum):
    draft = 1
    in_transit = 2
    received = 3
    cancelled = 4


# -- Warehouses ---------------------------------------------------------------

class Warehouse(BaseModel):
    warehouse_id: str
    organization_id: str = "default"
    name: str
    code: str
    address: str = ""
    contact_person: str = ""
    contact_phone: str = ""
    is_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None


class WarehouseCreate(BaseModel):
    warehouse_id: str = Field(default="", description="leave empty for auto")
    name: str = Field(min_length=1, max_length=200)
    code: str = Field(min_length=1, max_length=20)
    address: str = ""
    contact_person: str = ""
    contact_phone: str = ""


class WarehouseUpdate(BaseModel):
    name: str | None = None
    code: str | None = None
    address: str | None = None
    contact_person: str | None = None
    contact_phone: str | None = None
    is_active: bool | None = None


# -- Locations (addressable storage) ------------------------------------------

class Location(BaseModel):
    location_id: str
    warehouse_id: str
    organization_id: str = "default"
    zone: str = ""
    aisle: str = ""
    rack: str = ""
    shelf: str = ""
    bin: str = ""
    barcode: str = ""
    capacity_kg: float | None = None
    capacity_m3: float | None = None
    is_pallet: bool = False
    is_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None


class LocationCreate(BaseModel):
    location_id: str = Field(default="", description="leave empty for auto")
    warehouse_id: str = Field(min_length=1)
    zone: str = ""
    aisle: str = Field(default="", max_length=20)
    rack: str = Field(default="", max_length=20)
    shelf: str = Field(default="", max_length=20)
    bin: str = Field(default="", max_length=20)
    barcode: str = Field(default="", max_length=50)
    capacity_kg: float | None = None
    capacity_m3: float | None = None
    is_pallet: bool = False


class LocationUpdate(BaseModel):
    zone: str | None = None
    aisle: str | None = None
    rack: str | None = None
    shelf: str | None = None
    bin: str | None = None
    barcode: str | None = None
    capacity_kg: float | None = None
    capacity_m3: float | None = None
    is_pallet: bool | None = None
    is_active: bool | None = None


# -- Suppliers ----------------------------------------------------------------

class Supplier(BaseModel):
    supplier_id: str
    organization_id: str = "default"
    name: str
    code: str = ""
    inn: str | None = None
    contact_person: str = ""
    contact_phone: str = ""
    is_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None


class SupplierCreate(BaseModel):
    supplier_id: str = Field(default="", description="leave empty for auto")
    name: str = Field(min_length=1, max_length=200)
    code: str = ""
    inn: str | None = None
    contact_person: str = ""
    contact_phone: str = ""


# -- Receiving ----------------------------------------------------------------

class Receiving(BaseModel):
    receiving_id: str
    organization_id: str = "default"
    warehouse_id: str
    supplier_id: str | None = None
    doc_number: str = ""
    doc_date: date | None = None
    status: ReceivingStatus = ReceivingStatus.expected
    total_items: int = 0
    accepted_items: int = 0
    created_by: str | None = None
    received_by: str | None = None
    notes: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ReceivingCreate(BaseModel):
    receiving_id: str = Field(default="")
    warehouse_id: str = Field(min_length=1)
    supplier_id: str | None = None
    doc_number: str = ""
    doc_date: date | None = None
    notes: str = ""
    items: list[ReceivingItemCreate] = []


class ReceivingUpdate(BaseModel):
    status: ReceivingStatus | None = None
    supplier_id: str | None = None
    doc_number: str | None = None
    doc_date: date | None = None
    received_by: str | None = None
    notes: str | None = None


class ReceivingItem(BaseModel):
    item_id: str
    receiving_id: str
    organization_id: str = "default"
    product_id: str
    sku: str = ""
    expected_qty: int = 0
    accepted_qty: int = 0
    rejected_qty: int = 0
    rejection_reason: str = ""
    cost_price: float | None = None
    location_id: str | None = None
    created_at: datetime | None = None


class ReceivingItemCreate(BaseModel):
    product_id: str = Field(min_length=1)
    sku: str = ""
    expected_qty: int = Field(ge=1)
    cost_price: float | None = None


class ReceivingItemUpdate(BaseModel):
    accepted_qty: int | None = Field(default=None, ge=0)
    rejected_qty: int | None = Field(default=None, ge=0)
    rejection_reason: str | None = None
    location_id: str | None = None


# -- Tasks --------------------------------------------------------------------

class WmsTask(BaseModel):
    task_id: str
    organization_id: str = "default"
    warehouse_id: str
    task_type: TaskType
    priority: int = 5
    status: TaskStatus = TaskStatus.new
    assignee_id: str | None = None
    source_location_id: str | None = None
    target_location_id: str | None = None
    reference_type: str = ""
    reference_id: str = ""
    notes: str = ""
    due_at: datetime | None = None
    completed_at: datetime | None = None
    created_by: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None


class WmsTaskCreate(BaseModel):
    task_id: str = Field(default="")
    warehouse_id: str = Field(min_length=1)
    task_type: TaskType
    priority: int = Field(default=5, ge=1, le=10)
    assignee_id: str | None = None
    source_location_id: str | None = None
    target_location_id: str | None = None
    reference_type: str = ""
    reference_id: str = ""
    notes: str = ""
    due_at: datetime | None = None
    items: list[WmsTaskItemCreate] = []


class WmsTaskUpdate(BaseModel):
    status: TaskStatus | None = None
    assignee_id: str | None = None
    priority: int | None = Field(default=None, ge=1, le=10)
    notes: str | None = None
    due_at: datetime | None = None


class WmsTaskItem(BaseModel):
    task_item_id: str
    task_id: str
    organization_id: str = "default"
    product_id: str
    sku: str = ""
    location_id: str | None = None
    expected_qty: int = 0
    picked_qty: int = 0
    created_at: datetime | None = None


class WmsTaskItemCreate(BaseModel):
    product_id: str = Field(min_length=1)
    sku: str = ""
    location_id: str | None = None
    expected_qty: int = Field(ge=1)


class WmsTaskItemUpdate(BaseModel):
    picked_qty: int | None = Field(default=None, ge=0)
    location_id: str | None = None


# -- Labels -------------------------------------------------------------------

class WmsLabel(BaseModel):
    label_id: str
    organization_id: str = "default"
    warehouse_id: str
    label_type: LabelType
    barcode: str
    product_id: str | None = None
    sku: str | None = None
    batch_id: str | None = None
    location_id: str | None = None
    reference_type: str = ""
    reference_id: str = ""
    qty: int | None = None
    printed_by: str | None = None
    printed_at: datetime | None = None
    print_count: int = 1
    created_at: datetime | None = None


class WmsLabelBatchCreate(BaseModel):
    warehouse_id: str = Field(min_length=1)
    label_type: LabelType
    items: list[WmsLabelCreateItem]


class WmsLabelCreateItem(BaseModel):
    barcode: str = Field(min_length=1)
    product_id: str | None = None
    sku: str | None = None
    batch_id: str | None = None
    location_id: str | None = None
    reference_type: str = ""
    reference_id: str = ""
    qty: int | None = None


class WmsLabelPrintRequest(BaseModel):
    label_ids: list[str] = Field(min_length=1)


# -- Shipments ----------------------------------------------------------------

class WmsShipment(BaseModel):
    shipment_id: str
    organization_id: str = "default"
    warehouse_id: str
    marketplace: MarketplaceEnum
    account_id: str | None = None
    status: ShipmentStatus = ShipmentStatus.preparing
    marketplace_shipment_id: str | None = None
    marketplace_order_ids: list[str] = []
    carrier: str = ""
    tracking_number: str = ""
    total_weight_kg: float | None = None
    total_volume_m3: float | None = None
    total_items: int = 0
    shipped_at: datetime | None = None
    created_by: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None


class WmsShipmentCreate(BaseModel):
    shipment_id: str = Field(default="")
    warehouse_id: str = Field(min_length=1)
    marketplace: MarketplaceEnum
    account_id: str | None = None
    carrier: str = ""
    tracking_number: str = ""
    items: list[WmsShipmentItemCreate] = []


class WmsShipmentUpdate(BaseModel):
    status: ShipmentStatus | None = None
    marketplace_shipment_id: str | None = None
    marketplace_order_ids: list[str] | None = None
    carrier: str | None = None
    tracking_number: str | None = None
    total_weight_kg: float | None = None
    total_volume_m3: float | None = None
    shipped_at: datetime | None = None


class WmsShipmentItem(BaseModel):
    shipment_item_id: str
    shipment_id: str
    organization_id: str = "default"
    product_id: str
    sku: str = ""
    quantity: int = 0
    ozon_posting_number: str | None = None
    wb_order_id: str | None = None
    label_id: str | None = None
    created_at: datetime | None = None


class WmsShipmentItemCreate(BaseModel):
    product_id: str = Field(min_length=1)
    sku: str = ""
    quantity: int = Field(ge=1)
    ozon_posting_number: str | None = None
    wb_order_id: str | None = None


# -- Transfers ----------------------------------------------------------------

class WmsTransfer(BaseModel):
    transfer_id: str
    organization_id: str = "default"
    from_warehouse_id: str
    to_warehouse_id: str
    status: TransferStatus = TransferStatus.draft
    total_items: int = 0
    shipped_at: datetime | None = None
    received_at: datetime | None = None
    created_by: str | None = None
    notes: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None


class WmsTransferCreate(BaseModel):
    transfer_id: str = Field(default="")
    from_warehouse_id: str = Field(min_length=1)
    to_warehouse_id: str = Field(min_length=1)
    notes: str = ""
    items: list[WmsTransferItemCreate] = []


class WmsTransferUpdate(BaseModel):
    status: TransferStatus | None = None
    shipped_at: datetime | None = None
    received_at: datetime | None = None
    notes: str | None = None


class WmsTransferItem(BaseModel):
    transfer_item_id: str
    transfer_id: str
    organization_id: str = "default"
    product_id: str
    sku: str = ""
    quantity: int = 0
    from_location_id: str | None = None
    to_location_id: str | None = None
    created_at: datetime | None = None


class WmsTransferItemCreate(BaseModel):
    product_id: str = Field(min_length=1)
    sku: str = ""
    quantity: int = Field(ge=1)
    from_location_id: str | None = None
    to_location_id: str | None = None


# -- Inventory ----------------------------------------------------------------

class WmsInventory(BaseModel):
    inventory_id: str
    organization_id: str = "default"
    warehouse_id: str
    location_id: str | None = None
    status: str = "planned"  # planned | in_progress | completed
    counted_at: datetime | None = None
    counted_by: str | None = None
    notes: str = ""
    created_at: datetime | None = None


class WmsInventoryCreate(BaseModel):
    inventory_id: str = Field(default="")
    warehouse_id: str = Field(min_length=1)
    location_id: str | None = None
    notes: str = ""


class WmsInventoryItem(BaseModel):
    inventory_item_id: str
    inventory_id: str
    organization_id: str = "default"
    product_id: str
    sku: str = ""
    location_id: str | None = None
    expected_qty: int = 0
    actual_qty: int = 0
    difference: int = 0
    created_at: datetime | None = None


class WmsInventoryItemCreate(BaseModel):
    product_id: str = Field(min_length=1)
    sku: str = ""
    location_id: str | None = None
    expected_qty: int = Field(ge=0)
    actual_qty: int = Field(ge=0)


# -- Batch label / label printing stats ---------------------------------------

class WmsLabelPrintStats(BaseModel):
    total_labels: int
    total_printed: int
    last_printed_at: datetime | None = None
```

### 2.2. `backend/app/models/wms_sync.py` — Ozon/WB Sync Models

```python
"""Models for WMS ↔ marketplace sync."""

from __future__ import annotations

from pydantic import BaseModel, Field


class WmsOzonOrderSyncRequest(BaseModel):
    """Get new Ozon FBS orders for picking."""
    account_id: str = Field(default="default")
    limit: int = Field(default=50, ge=1, le=1000)


class WmsOzonShipmentPush(BaseModel):
    """Push shipment data back to Ozon."""
    marketplace_shipment_id: str
    posting_numbers: list[str]
    track_number: str = ""


class WmsWbOrderSyncRequest(BaseModel):
    """Get new WB FBS orders for picking."""
    account_id: str = Field(default="default")
    warehouse_id: int | None = None


class WmsWbShipmentPush(BaseModel):
    """Push shipment data back to WB."""
    marketplace_shipment_id: str
    order_ids: list[str]
    track_number: str = ""
```

---

## 3. Backend API Endpoints — New File

**File:** `backend/app/api/v1/wms.py`

```python
"""WMS API endpoints — warehouses, receiving, tasks, labels, shipping, transfers."""

from __future__ import annotations

from app.api.errors import API_ERROR_RESPONSES
from app.core.config import get_settings
from app.core.deps import ChClientDependency, CurrentUserDependency, require_admin_key_or_org_role
from app.models.organization import OrgMemberRole
from app.models.wms import (
    Warehouse, WarehouseCreate, WarehouseUpdate,
    Location, LocationCreate, LocationUpdate,
    Supplier, SupplierCreate,
    Receiving, ReceivingCreate, ReceivingUpdate,
    ReceivingItem, ReceivingItemCreate, ReceivingItemUpdate,
    WmsTask, WmsTaskCreate, WmsTaskUpdate,
    WmsTaskItem, WmsTaskItemCreate, WmsTaskItemUpdate,
    WmsLabel, WmsLabelBatchCreate, WmsLabelPrintRequest, WmsLabelPrintStats,
    WmsShipment, WmsShipmentCreate, WmsShipmentUpdate,
    WmsShipmentItem, WmsShipmentItemCreate,
    WmsTransfer, WmsTransferCreate, WmsTransferUpdate,
    WmsTransferItem, WmsTransferItemCreate,
    WmsInventory, WmsInventoryCreate,
    WmsInventoryItem, WmsInventoryItemCreate,
)
from app.services.wms_service import WmsService
from fastapi import APIRouter, Depends, HTTPException, Query, status

router = APIRouter(prefix="/wms", tags=["wms"], responses=API_ERROR_RESPONSES)


def _svc(ch: ChClientDependency) -> WmsService:
    return WmsService(ch)


# -- Warehouses ---------------------------------------------------------------

@router.get("/warehouses")
def list_warehouses(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    q: str | None = Query(default=None),
) -> list[Warehouse]:
    return _svc(ch).list_warehouses(organization_id="default", q=q)


@router.post("/warehouses", status_code=status.HTTP_201_CREATED)
def create_warehouse(
    body: WarehouseCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> Warehouse:
    return _svc(ch).create_warehouse(body)


@router.patch("/warehouses/{warehouse_id}")
def update_warehouse(
    warehouse_id: str,
    body: WarehouseUpdate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> Warehouse:
    wh = _svc(ch).update_warehouse(warehouse_id, body)
    if wh is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="warehouse not found")
    return wh


@router.delete("/warehouses/{warehouse_id}")
def delete_warehouse(
    warehouse_id: str,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.admin)),
) -> dict[str, bool]:
    deleted = _svc(ch).delete_warehouse(warehouse_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="warehouse not found")
    return {"ok": True}


# -- Locations ----------------------------------------------------------------

@router.get("/locations")
def list_locations(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
    zone: str | None = Query(default=None),
) -> list[Location]:
    return _svc(ch).list_locations(organization_id="default", warehouse_id=warehouse_id, zone=zone)


@router.post("/locations/bulk", status_code=status.HTTP_201_CREATED)
def bulk_create_locations(
    body: list[LocationCreate],
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> list[Location]:
    return _svc(ch).bulk_create_locations(body)


@router.patch("/locations/{location_id}")
def update_location(
    location_id: str,
    body: LocationUpdate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> Location:
    loc = _svc(ch).update_location(location_id, body)
    if loc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="location not found")
    return loc


# -- Suppliers ----------------------------------------------------------------

@router.get("/suppliers")
def list_suppliers(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
) -> list[Supplier]:
    return _svc(ch).list_suppliers(organization_id="default")


@router.post("/suppliers", status_code=status.HTTP_201_CREATED)
def create_supplier(
    body: SupplierCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> Supplier:
    return _svc(ch).create_supplier(body)


# -- Receiving ----------------------------------------------------------------

@router.get("/receivings")
def list_receivings(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
    status: int | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[Receiving]:
    return _svc(ch).list_receivings(
        organization_id="default",
        warehouse_id=warehouse_id,
        status=status,
        limit=limit + 1,
        offset=offset,
    )


@router.get("/receivings/{receiving_id}")
def get_receiving(
    receiving_id: str,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
) -> dict[str, object]:
    receiving = _svc(ch).get_receiving(receiving_id)
    if receiving is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="receiving not found")
    items = _svc(ch).list_receiving_items(receiving_id)
    return {"receiving": receiving, "items": items}


@router.post("/receivings", status_code=status.HTTP_201_CREATED)
def create_receiving(
    body: ReceivingCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> Receiving:
    return _svc(ch).create_receiving(body)


@router.patch("/receivings/{receiving_id}")
def update_receiving(
    receiving_id: str,
    body: ReceivingUpdate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> Receiving:
    rec = _svc(ch).update_receiving(receiving_id, body)
    if rec is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="receiving not found")
    return rec


@router.post("/receivings/{receiving_id}/items", status_code=status.HTTP_201_CREATED)
def add_receiving_item(
    receiving_id: str,
    body: list[ReceivingItemCreate],
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> list[ReceivingItem]:
    return _svc(ch).add_receiving_items(receiving_id, body)


@router.patch("/receivings/{receiving_id}/items/{item_id}")
def update_receiving_item(
    receiving_id: str,
    item_id: str,
    body: ReceivingItemUpdate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> ReceivingItem:
    item = _svc(ch).update_receiving_item(item_id, body)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="receiving item not found")
    return item


@router.post("/receivings/{receiving_id}/complete")
def complete_receiving(
    receiving_id: str,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> Receiving:
    """Complete receiving: generate tasks for put-away."""
    rec = _svc(ch).complete_receiving(receiving_id)
    if rec is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="receiving not found")
    return rec


# -- Tasks --------------------------------------------------------------------

@router.get("/tasks")
def list_tasks(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
    status: int | None = Query(default=None),
    assignee_id: str | None = Query(default=None),
    task_type: int | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[WmsTask]:
    return _svc(ch).list_tasks(
        organization_id="default",
        warehouse_id=warehouse_id,
        status=status,
        assignee_id=assignee_id,
        task_type=task_type,
        limit=limit + 1,
        offset=offset,
    )


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(
    body: WmsTaskCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsTask:
    return _svc(ch).create_task(body)


@router.patch("/tasks/{task_id}")
def update_task(
    task_id: str,
    body: WmsTaskUpdate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsTask:
    task = _svc(ch).update_task(task_id, body)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return task


@router.post("/tasks/{task_id}/assign")
def assign_task(
    task_id: str,
    assignee_id: str = Query(min_length=1),
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsTask:
    task = _svc(ch).assign_task(task_id, assignee_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return task


@router.post("/tasks/{task_id}/complete")
def complete_task(
    task_id: str,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsTask:
    task = _svc(ch).complete_task(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return task


# -- Labels -------------------------------------------------------------------

@router.get("/labels")
def list_labels(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
    label_type: int | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
) -> list[WmsLabel]:
    return _svc(ch).list_labels(organization_id="default", warehouse_id=warehouse_id, label_type=label_type, limit=limit + 1, offset=offset)


@router.post("/labels/batch", status_code=status.HTTP_201_CREATED)
def batch_create_labels(
    body: WmsLabelBatchCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> list[WmsLabel]:
    return _svc(ch).batch_create_labels(body)


@router.post("/labels/print")
def print_labels(
    body: WmsLabelPrintRequest,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> dict[str, object]:
    result = _svc(ch).mark_labels_printed(body.label_ids)
    return result


@router.get("/labels/stats")
def label_print_stats(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
) -> WmsLabelPrintStats:
    return _svc(ch).label_stats(organization_id="default", warehouse_id=warehouse_id)


# -- Shipments ----------------------------------------------------------------

@router.get("/shipments")
def list_shipments(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
    marketplace: int | None = Query(default=None),
    status: int | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[WmsShipment]:
    return _svc(ch).list_shipments(
        organization_id="default",
        warehouse_id=warehouse_id,
        marketplace=marketplace,
        status=status,
        limit=limit + 1,
        offset=offset,
    )


@router.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(
    body: WmsShipmentCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsShipment:
    return _svc(ch).create_shipment(body)


@router.patch("/shipments/{shipment_id}")
def update_shipment(
    shipment_id: str,
    body: WmsShipmentUpdate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsShipment:
    ship = _svc(ch).update_shipment(shipment_id, body)
    if ship is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="shipment not found")
    return ship


@router.post("/shipments/{shipment_id}/push-to-marketplace")
def push_shipment_to_marketplace(
    shipment_id: str,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.admin)),
) -> dict[str, object]:
    """Push shipment data to Ozon/WB FBS API."""
    result = _svc(ch).push_shipment_to_marketplace(shipment_id)
    return result


# -- Transfers ----------------------------------------------------------------

@router.get("/transfers")
def list_transfers(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    from_warehouse_id: str | None = Query(default=None),
    status: int | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[WmsTransfer]:
    return _svc(ch).list_transfers(
        organization_id="default",
        from_warehouse_id=from_warehouse_id,
        status=status,
        limit=limit + 1,
        offset=offset,
    )


@router.post("/transfers", status_code=status.HTTP_201_CREATED)
def create_transfer(
    body: WmsTransferCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsTransfer:
    return _svc(ch).create_transfer(body)


@router.patch("/transfers/{transfer_id}")
def update_transfer(
    transfer_id: str,
    body: WmsTransferUpdate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsTransfer:
    tr = _svc(ch).update_transfer(transfer_id, body)
    if tr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="transfer not found")
    return tr


# -- Inventory ----------------------------------------------------------------

@router.get("/inventories")
def list_inventories(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
) -> list[WmsInventory]:
    return _svc(ch).list_inventories(organization_id="default", warehouse_id=warehouse_id)


@router.post("/inventories", status_code=status.HTTP_201_CREATED)
def create_inventory(
    body: WmsInventoryCreate,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> WmsInventory:
    return _svc(ch).create_inventory(body)


# -- Stock view (WMS current stock at locations) ------------------------------

@router.get("/stock/current")
def wms_stock_current(
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.viewer)),
    warehouse_id: str | None = Query(default=None),
    location_id: str | None = Query(default=None),
    limit: int = Query(default=1000, ge=1, le=5000),
    offset: int = Query(default=0, ge=0),
) -> dict[str, object]:
    items = _svc(ch).stock_current(
        organization_id="default",
        warehouse_id=warehouse_id,
        location_id=location_id,
        limit=limit + 1,
        offset=offset,
    )
    from app.models.api import build_paginated_response
    return build_paginated_response(items=items, limit=limit, offset=offset)
```

---

### 3.1. WMS Sync Endpoints — `backend/app/api/v1/wms_sync.py`

```python
"""WMS ↔ Marketplace sync endpoints (Ozon/WB FBS)."""

from __future__ import annotations

from app.api.errors import API_ERROR_RESPONSES
from app.core.config import get_settings
from app.core.deps import ChClientDependency, CurrentUserDependency, require_admin_key_or_org_role
from app.models.organization import OrgMemberRole
from app.models.wms_sync import (
    WmsOzonOrderSyncRequest,
    WmsOzonShipmentPush,
    WmsWbOrderSyncRequest,
    WmsWbShipmentPush,
)
from app.services.wms_sync_service import WmsSyncService
from fastapi import APIRouter, Depends, HTTPException, status

router = APIRouter(prefix="/wms/sync", tags=["wms"], responses=API_ERROR_RESPONSES)


def _svc(ch: ChClientDependency) -> WmsSyncService:
    s = get_settings()
    return WmsSyncService(
        ch,
        wb_token=s.wb_statistics_token,
        wb_supplier_token=s.wb_supplier_token,
        ozon_client_id=s.ozon_client_id,
        ozon_api_key=s.ozon_api_key,
    )


@router.get("/ozon/orders")
def sync_ozon_orders(
    body: WmsOzonOrderSyncRequest = Depends(),
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> dict[str, object]:
    """Fetch new FBS orders from Ozon and create picking tasks."""
    result = _svc(ch).sync_ozon_fbs_orders(body)
    return result


@router.post("/ozon/shipment")
def push_ozon_shipment(
    body: WmsOzonShipmentPush,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.admin)),
) -> dict[str, object]:
    """Push shipment (track numbers, status) to Ozon."""
    result = _svc(ch).push_ozon_shipment(body)
    return result


@router.get("/wb/orders")
def sync_wb_orders(
    body: WmsWbOrderSyncRequest = Depends(),
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.manager)),
) -> dict[str, object]:
    """Fetch new FBS orders from WB and create picking tasks."""
    result = _svc(ch).sync_wb_fbs_orders(body)
    return result


@router.post("/wb/shipment")
def push_wb_shipment(
    body: WmsWbShipmentPush,
    ch: ChClientDependency,
    _auth: None = Depends(require_admin_key_or_org_role(OrgMemberRole.admin)),
) -> dict[str, object]:
    """Push shipment data to WB."""
    result = _svc(ch).push_wb_shipment(body)
    return result
```

---

## 4. Backend Services — New Files

### 4.1. `backend/app/services/wms_service.py`

```python
"""Service layer for WMS operations."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from clickhouse_connect.driver import Client
from app.models.wms import (
    Warehouse, WarehouseCreate, WarehouseUpdate,
    Location, LocationCreate, LocationUpdate,
    Supplier, SupplierCreate,
    Receiving, ReceivingCreate, ReceivingUpdate,
    ReceivingItem, ReceivingItemCreate, ReceivingItemUpdate,
    WmsTask, WmsTaskCreate, WmsTaskUpdate,
    WmsTaskItem, WmsTaskItemCreate, WmsTaskItemUpdate,
    WmsLabel, WmsLabelBatchCreate,
    WmsShipment, WmsShipmentCreate, WmsShipmentUpdate,
    WmsShipmentItem, WmsShipmentItemCreate,
    WmsTransfer, WmsTransferCreate, WmsTransferUpdate,
    WmsTransferItem, WmsTransferItemCreate,
    WmsInventory, WmsInventoryCreate,
    WmsInventoryItem, WmsInventoryItemCreate,
    ReceivingStatus, TaskType, TaskStatus, LabelType,
    ShipmentStatus, MarketplaceEnum, TransferStatus,
)


class WmsService:
    def __init__(self, ch: Client) -> None:
        self._ch = ch

    # ── Warehouses ──────────────────────────────────────────────────────────

    def list_warehouses(self, organization_id: str, q: str | None = None) -> list[Warehouse]:
        where = ["organization_id = {oid:String}"]
        params: dict[str, object] = {"oid": organization_id}
        if q:
            where.append("(name ILIKE {q:String} OR code ILIKE {q2:String})")
            params["q"] = f"%{q}%"
            params["q2"] = f"%{q}%"
        clause = " AND ".join(where)
        rows = self._ch.query(
            "SELECT warehouse_id, organization_id, name, code, address, contact_person,"
            " contact_phone, is_active, created_at, updated_at"
            f" FROM dim_warehouse FINAL WHERE {clause}"
            " ORDER BY name",
            parameters=params,
        )
        return [Warehouse(**r) for r in rows.named_results()]

    def get_warehouse(self, warehouse_id: str) -> Warehouse | None:
        rows = self._ch.query(
            "SELECT warehouse_id, organization_id, name, code, address, contact_person,"
            " contact_phone, is_active, created_at, updated_at"
            " FROM dim_warehouse FINAL WHERE warehouse_id = {wid:String}",
            parameters={"wid": warehouse_id},
        )
        for r in rows.named_results():
            return Warehouse(**r)
        return None

    def create_warehouse(self, data: WarehouseCreate) -> Warehouse:
        wh_id = data.warehouse_id or str(uuid.uuid4())[:12]
        now = datetime.utcnow()
        self._ch.command(
            "INSERT INTO dim_warehouse (warehouse_id, organization_id, name, code, address,"
            " contact_person, contact_phone, is_active, created_at, updated_at)"
            " VALUES ({wid:String}, {oid:String}, {name:String}, {code:String}, {addr:String},"
            " {cp:String}, {cph:String}, 1, {created:DateTime}, {updated:DateTime})",
            parameters={
                "wid": wh_id, "oid": "default", "name": data.name, "code": data.code,
                "addr": data.address, "cp": data.contact_person, "cph": data.contact_phone,
                "created": now, "updated": now,
            },
        )
        return Warehouse(
            warehouse_id=wh_id, organization_id="default", name=data.name, code=data.code,
            address=data.address, contact_person=data.contact_person,
            contact_phone=data.contact_phone, is_active=True, created_at=now, updated_at=now,
        )

    def update_warehouse(self, warehouse_id: str, data: WarehouseUpdate) -> Warehouse | None:
        existing = self.get_warehouse(warehouse_id)
        if not existing:
            return None
        now = datetime.utcnow()
        self._ch.command(
            "INSERT INTO dim_warehouse (warehouse_id, organization_id, name, code, address,"
            " contact_person, contact_phone, is_active, created_at, updated_at)"
            " VALUES ({wid:String}, {oid:String}, {name:String}, {code:String}, {addr:String},"
            " {cp:String}, {cph:String}, {active:UInt8}, {created:DateTime}, {updated:DateTime})",
            parameters={
                "wid": warehouse_id, "oid": existing.organization_id,
                "name": data.name or existing.name,
                "code": data.code or existing.code,
                "addr": data.address if data.address is not None else existing.address,
                "cp": data.contact_person if data.contact_person is not None else existing.contact_person,
                "cph": data.contact_phone if data.contact_phone is not None else existing.contact_phone,
                "active": 1 if (data.is_active if data.is_active is not None else existing.is_active) else 0,
                "created": existing.created_at or now,
                "updated": now,
            },
        )
        return self.get_warehouse(warehouse_id)

    def delete_warehouse(self, warehouse_id: str) -> bool:
        existing = self.get_warehouse(warehouse_id)
        if not existing:
            return False
        self._ch.command(
            "ALTER TABLE dim_warehouse DELETE WHERE warehouse_id = {wid:String}",
            parameters={"wid": warehouse_id},
        )
        return True

    # ── Locations ───────────────────────────────────────────────────────────

    def list_locations(
        self, organization_id: str, warehouse_id: str | None = None, zone: str | None = None
    ) -> list[Location]:
        where = ["organization_id = {oid:String}"]
        params: dict[str, object] = {"oid": organization_id}
        if warehouse_id:
            where.append("warehouse_id = {wid:String}")
            params["wid"] = warehouse_id
        if zone:
            where.append("zone = {zone:String}")
            params["zone"] = zone
        clause = " AND ".join(where)
        rows = self._ch.query(
            "SELECT location_id, warehouse_id, organization_id, zone, aisle, rack, shelf, bin,"
            " barcode, capacity_kg, capacity_m3, is_pallet, is_active, created_at, updated_at"
            f" FROM dim_location FINAL WHERE {clause}"
            " ORDER BY aisle, rack, shelf, bin",
            parameters=params,
        )
        return [Location(**r) for r in rows.named_results()]

    def _insert_location(self, data: LocationCreate, existing_org: str | None = None) -> Location:
        loc_id = data.location_id or str(uuid.uuid4())[:12]
        now = datetime.utcnow()
        barcode = data.barcode or loc_id
        self._ch.command(
            "INSERT INTO dim_location (location_id, warehouse_id, organization_id, zone, aisle,"
            " rack, shelf, bin, barcode, capacity_kg, capacity_m3, is_pallet, is_active,"
            " created_at, updated_at)"
            " VALUES ({lid:String}, {wid:String}, {oid:String}, {zone:String}, {aisle:String},"
            " {rack:String}, {shelf:String}, {bin:String}, {barcode:String},"
            " {cap_kg:Nullable(Float64)}, {cap_m3:Nullable(Float64)}, {pallet:UInt8}, 1,"
            " {created:DateTime}, {updated:DateTime})",
            parameters={
                "lid": loc_id, "wid": data.warehouse_id, "oid": existing_org or "default",
                "zone": data.zone, "aisle": data.aisle, "rack": data.rack, "shelf": data.shelf,
                "bin": data.bin, "barcode": barcode,
                "cap_kg": data.capacity_kg, "cap_m3": data.capacity_m3,
                "pallet": 1 if data.is_pallet else 0,
                "created": now, "updated": now,
            },
        )
        return Location(
            location_id=loc_id, warehouse_id=data.warehouse_id, organization_id=existing_org or "default",
            zone=data.zone, aisle=data.aisle, rack=data.rack, shelf=data.shelf, bin=data.bin,
            barcode=barcode, capacity_kg=data.capacity_kg, capacity_m3=data.capacity_m3,
            is_pallet=data.is_pallet, is_active=True, created_at=now, updated_at=now,
        )

    def bulk_create_locations(self, items: list[LocationCreate]) -> list[Location]:
        return [self._insert_location(item) for item in items]

    def update_location(self, location_id: str, data: LocationUpdate) -> Location | None:
        # Implement same pattern as update_warehouse — read existing, merge, INSERT
        rows = self._ch.query(
            "SELECT * FROM dim_location FINAL WHERE location_id = {lid:String}",
            parameters={"lid": location_id},
        )
        existing = None
        for r in rows.named_results():
            existing = Location(**r)
        if not existing:
            return None
        now = datetime.utcnow()
        self._ch.command(
            "INSERT INTO dim_location (location_id, warehouse_id, organization_id, zone, aisle,"
            " rack, shelf, bin, barcode, capacity_kg, capacity_m3, is_pallet, is_active,"
            " created_at, updated_at)"
            " VALUES ({lid:String}, {wid:String}, {oid:String}, {zone:String}, {aisle:String},"
            " {rack:String}, {shelf:String}, {bin:String}, {barcode:String},"
            " {cap_kg:Nullable(Float64)}, {cap_m3:Nullable(Float64)}, {pallet:UInt8}, {active:UInt8},"
            " {created:DateTime}, {updated:DateTime})",
            parameters={
                "lid": location_id, "wid": existing.warehouse_id,
                "oid": existing.organization_id,
                "zone": data.zone if data.zone is not None else existing.zone,
                "aisle": data.aisle if data.aisle is not None else existing.aisle,
                "rack": data.rack if data.rack is not None else existing.rack,
                "shelf": data.shelf if data.shelf is not None else existing.shelf,
                "bin": data.bin if data.bin is not None else existing.bin,
                "barcode": data.barcode if data.barcode is not None else existing.barcode,
                "cap_kg": data.capacity_kg if data.capacity_kg is not None else existing.capacity_kg,
                "cap_m3": data.capacity_m3 if data.capacity_m3 is not None else existing.capacity_m3,
                "pallet": 1 if (data.is_pallet if data.is_pallet is not None else existing.is_pallet) else 0,
                "active": 1 if (data.is_active if data.is_active is not None else existing.is_active) else 0,
                "created": existing.created_at or now,
                "updated": now,
            },
        )
        return self.get_location(location_id)

    def get_location(self, location_id: str) -> Location | None:
        rows = self._ch.query(
            "SELECT * FROM dim_location FINAL WHERE location_id = {lid:String}",
            parameters={"lid": location_id},
        )
        for r in rows.named_results():
            return Location(**r)
        return None

    # ── Suppliers ───────────────────────────────────────────────────────────

    def list_suppliers(self, organization_id: str) -> list[Supplier]:
        rows = self._ch.query(
            "SELECT supplier_id, organization_id, name, code, inn, contact_person,"
            " contact_phone, is_active, created_at, updated_at"
            " FROM dim_supplier FINAL WHERE organization_id = {oid:String}"
            " ORDER BY name",
            parameters={"oid": organization_id},
        )
        return [Supplier(**r) for r in rows.named_results()]

    def create_supplier(self, data: SupplierCreate) -> Supplier:
        sup_id = data.supplier_id or str(uuid.uuid4())[:12]
        now = datetime.utcnow()
        self._ch.command(
            "INSERT INTO dim_supplier (...) VALUES (...)",
            # ... same pattern as create_warehouse
        )
        return Supplier(supplier_id=sup_id, ...)

    # ── Receiving ───────────────────────────────────────────────────────────

    def list_receivings(self, organization_id: str, warehouse_id: str | None = None,
                        status: int | None = None, limit: int = 51, offset: int = 0) -> list[Receiving]:
        where = ["organization_id = {oid:String}"]
        params: dict[str, object] = {"oid": organization_id}
        if warehouse_id:
            where.append("warehouse_id = {wid:String}")
            params["wid"] = warehouse_id
        if status is not None:
            where.append("status = {st:UInt8}")
            params["st"] = status
        clause = " AND ".join(where)
        rows = self._ch.query(
            "SELECT * FROM dim_receiving FINAL"
            f" WHERE {clause} ORDER BY created_at DESC LIMIT {limit} OFFSET {offset}",
            parameters=params,
        )
        return [self._row_to_receiving(r) for r in rows.named_results()]

    def get_receiving(self, receiving_id: str) -> Receiving | None:
        rows = self._ch.query(
            "SELECT * FROM dim_receiving FINAL WHERE receiving_id = {rid:String}",
            parameters={"rid": receiving_id},
        )
        for r in rows.named_results():
            return self._row_to_receiving(r)
        return None

    def create_receiving(self, data: ReceivingCreate) -> Receiving:
        rec_id = data.receiving_id or str(uuid.uuid4())[:12]
        now = datetime.utcnow()
        total = len(data.items)
        self._ch.command(
            "INSERT INTO dim_receiving (receiving_id, organization_id, warehouse_id, supplier_id,"
            " doc_number, doc_date, status, total_items, accepted_items, created_at, updated_at)"
            " VALUES ({rid:String}, {oid:String}, {wid:String}, {sid:Nullable(String)},"
            " {doc:String}, {dd:Nullable(Date)}, 1, {total:UInt32}, 0, {created:DateTime}, {updated:DateTime})",
            parameters={
                "rid": rec_id, "oid": "default", "wid": data.warehouse_id,
                "sid": data.supplier_id, "doc": data.doc_number, "dd": data.doc_date,
                "total": total, "created": now, "updated": now,
            },
        )
        # Insert items
        for item in data.items:
            self._insert_receiving_item(rec_id, item)
        return self.get_receiving(rec_id)

    def update_receiving(self, receiving_id: str, data: ReceivingUpdate) -> Receiving | None:
        # Merge-and-insert pattern
        existing = self.get_receiving(receiving_id)
        if not existing:
            return None
        now = datetime.utcnow()
        self._ch.command(
            "INSERT INTO dim_receiving (...) VALUES (...)",
            # merge existing + data
        )
        return self.get_receiving(receiving_id)

    def complete_receiving(self, receiving_id: str) -> Receiving | None:
        """Mark receiving as completed and auto-generate put-away tasks."""
        existing = self.get_receiving(receiving_id)
        if not existing:
            return None
        now = datetime.utcnow()
        self._ch.command(
            "INSERT INTO dim_receiving (...) VALUES (...)",
            # Set status=3 (completed), received_by, updated_at
        )
        # Auto-create 'receiving' type tasks for put-away
        items = self.list_receiving_items(receiving_id)
        for item in items:
            if item.location_id:
                self.create_task(WmsTaskCreate(
                    warehouse_id=existing.warehouse_id,
                    task_type=TaskType.receiving,
                    reference_type="receiving",
                    reference_id=receiving_id,
                    items=[WmsTaskItemCreate(
                        product_id=item.product_id,
                        sku=item.sku,
                        location_id=item.location_id,
                        expected_qty=item.accepted_qty,
                    )],
                ))
        return self.get_receiving(receiving_id)

    # Helper methods for items follow same pattern...
    # _insert_receiving_item, list_receiving_items, update_receiving_item

    # ── Tasks ───────────────────────────────────────────────────────────────

    def list_tasks(self, organization_id: str, **filters) -> list[WmsTask]:
        # Build dynamic WHERE from filters, return WmsTask list
        pass

    def create_task(self, data: WmsTaskCreate) -> WmsTask:
        # Insert into wms_task + stg_task_item
        pass

    def assign_task(self, task_id: str, assignee_id: str) -> WmsTask | None:
        # Set assignee_id, status=2 (assigned)
        pass

    def complete_task(self, task_id: str) -> WmsTask | None:
        # Set status=4 (completed), completed_at=now
        pass

    # ── Labels ──────────────────────────────────────────────────────────────

    def batch_create_labels(self, data: WmsLabelBatchCreate) -> list[WmsLabel]:
        # Bulk insert into wms_label
        pass

    def mark_labels_printed(self, label_ids: list[str]) -> dict[str, object]:
        # Increment print_count, set printed_at
        pass

    # ── Shipments ───────────────────────────────────────────────────────────

    def create_shipment(self, data: WmsShipmentCreate) -> WmsShipment:
        # Insert wms_shipment + stg_shipment_item
        pass

    def update_shipment(self, shipment_id: str, data: WmsShipmentUpdate) -> WmsShipment | None:
        # Merge-and-insert
        pass

    def push_shipment_to_marketplace(self, shipment_id: str) -> dict[str, object]:
        """Delegates to WmsSyncService for the actual API calls."""
        # This will be called via Celery task in production
        ship = ...  # get shipment
        if ship.marketplace == MarketplaceEnum.wb:
            # call WB API
            pass
        elif ship.marketplace == MarketplaceEnum.ozon:
            # call Ozon API
            pass
        return {"ok": True, "marketplace": ship.marketplace.name}

    # ── Transfers ───────────────────────────────────────────────────────────

    def create_transfer(self, data: WmsTransferCreate) -> WmsTransfer:
        pass

    def update_transfer(self, transfer_id: str, data: WmsTransferUpdate) -> WmsTransfer | None:
        pass

    # ── Inventory ───────────────────────────────────────────────────────────

    def create_inventory(self, data: WmsInventoryCreate) -> WmsInventory:
        pass

    # ── Stock ───────────────────────────────────────────────────────────────

    def stock_current(self, organization_id: str, warehouse_id: str | None = None,
                      location_id: str | None = None, limit: int = 1001, offset: int = 0) -> list[dict[str, Any]]:
        """Query MRT for current WMS stock at each location."""
        # Query mrt_wms_stock_current (or compute on the fly)
        pass

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _row_to_receiving(self, r: dict[str, Any]) -> Receiving:
        return Receiving(
            receiving_id=r["receiving_id"],
            organization_id=r.get("organization_id", "default"),
            warehouse_id=r["warehouse_id"],
            supplier_id=r.get("supplier_id"),
            doc_number=r.get("doc_number", ""),
            doc_date=r.get("doc_date"),
            status=ReceivingStatus(r["status"]),
            total_items=r.get("total_items", 0),
            accepted_items=r.get("accepted_items", 0),
            created_by=r.get("created_by"),
            received_by=r.get("received_by"),
            notes=r.get("notes", ""),
            created_at=r.get("created_at"),
            updated_at=r.get("updated_at"),
        )
```

### 4.2. `backend/app/services/wms_sync_service.py`

```python
"""WMS ↔ Marketplace sync (Ozon/WB FBS)."""

from __future__ import annotations

import httpx
import structlog
from clickhouse_connect.driver import Client
from app.models.wms_sync import (
    WmsOzonOrderSyncRequest, WmsOzonShipmentPush,
    WmsWbOrderSyncRequest, WmsWbShipmentPush,
)

LOGGER = structlog.get_logger(__name__)

# Ozon FBS API
OZON_FBS_ORDER_LIST = "/v3/posting/fbs/unfulfilled/list"
OZON_FBS_SHIP = "/v4/posting/fbs/ship"
OZON_FBS_SET_TRACK = "/v2/posting/fbs/set-track-number"

# WB FBS API
WB_FBS_ORDERS = "/api/v3/orders"
WB_FBS_SHIPMENT = "/api/v3/shipments"


class WmsSyncService:
    def __init__(
        self,
        ch: Client,
        wb_token: str = "",
        wb_supplier_token: str = "",
        ozon_client_id: str = "",
        ozon_api_key: str = "",
    ) -> None:
        self._ch = ch
        self._wb_token = wb_token
        self._wb_supplier_token = wb_supplier_token
        self._ozon_client_id = ozon_client_id
        self._ozon_api_key = ozon_api_key

    # ── OZON FBS ────────────────────────────────────────────────────────────

    def sync_ozon_fbs_orders(self, req: WmsOzonOrderSyncRequest) -> dict[str, object]:
        """Fetch unfulfilled FBS orders from Ozon and create picking tasks."""
        if not self._ozon_client_id or not self._ozon_api_key:
            return {"ok": False, "error": "Ozon credentials not configured"}

        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(
                    f"https://api-seller.ozon.ru{OZON_FBS_ORDER_LIST}",
                    headers={
                        "Client-Id": self._ozon_client_id,
                        "Api-Key": self._ozon_api_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "dir": "ASC",
                        "filter": {"status": "awaiting_packaging"},
                        "limit": req.limit,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                postings = data.get("result", {}).get("postings", [])
                tasks_created = 0
                for posting in postings:
                    # Create WMS picking task for each posting
                    self._create_picking_task_from_ozon_posting(posting, req.account_id)
                    tasks_created += 1
                return {"ok": True, "orders_fetched": len(postings), "tasks_created": tasks_created}
        except httpx.HTTPError as exc:
            LOGGER.error("ozon_fbs_sync_failed", error=str(exc))
            return {"ok": False, "error": str(exc)}

    def push_ozon_shipment(self, req: WmsOzonShipmentPush) -> dict[str, object]:
        """Push shipment (track number, ship) to Ozon."""
        if not self._ozon_client_id or not self._ozon_api_key:
            return {"ok": False, "error": "Ozon credentials not configured"}

        results = []
        for posting_num in req.posting_numbers:
            try:
                with httpx.Client(timeout=30.0) as client:
                    # Set track number
                    if req.track_number:
                        client.post(
                            f"https://api-seller.ozon.ru{OZON_FBS_SET_TRACK}",
                            headers={...},
                            json={
                                "packages": [{"posting_number": posting_num}],
                                "track_number": req.track_number,
                            },
                        )
                    # Ship
                    resp = client.post(
                        f"https://api-seller.ozon.ru{OZON_FBS_SHIP}",
                        headers={...},
                        json={
                            "packages": [{"posting_number": posting_num}],
                        },
                    )
                    resp.raise_for_status()
                    results.append({"posting": posting_num, "success": True})
            except httpx.HTTPError as exc:
                results.append({"posting": posting_num, "success": False, "error": str(exc)})
        return {"ok": True, "results": results}

    # ── WB FBS ──────────────────────────────────────────────────────────────

    def sync_wb_fbs_orders(self, req: WmsWbOrderSyncRequest) -> dict[str, object]:
        """Fetch new FBS orders from WB and create picking tasks."""
        if not self._wb_token:
            return {"ok": False, "error": "WB token not configured"}

        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.get(
                    f"https://suppliers-api.wildberries.ru{WB_FBS_ORDERS}",
                    headers={"Authorization": self._wb_token},
                    params={"limit": 100, "next": 0},
                )
                resp.raise_for_status()
                orders = resp.json().get("orders", [])
                tasks_created = 0
                for order in orders:
                    self._create_picking_task_from_wb_order(order, req.account_id)
                    tasks_created += 1
                return {"ok": True, "orders_fetched": len(orders), "tasks_created": tasks_created}
        except httpx.HTTPError as exc:
            return {"ok": False, "error": str(exc)}

    def push_wb_shipment(self, req: WmsWbShipmentPush) -> dict[str, object]:
        """Push shipment data to WB."""
        if not self._wb_supplier_token:
            return {"ok": False, "error": "WB supplier token not configured"}

        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(
                    f"https://suppliers-api.wildberries.ru{WB_FBS_SHIPMENT}",
                    headers={"Authorization": self._wb_supplier_token},
                    json={
                        "orders": [{"orderId": oid} for oid in req.order_ids],
                        "trackNumber": req.track_number,
                    },
                )
                resp.raise_for_status()
                return {"ok": True}
        except httpx.HTTPError as exc:
            return {"ok": False, "error": str(exc)}

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _create_picking_task_from_ozon_posting(self, posting: dict, account_id: str) -> None:
        """Insert a picking task + items for a single Ozon posting."""
        # Called via self._ch.command — insert into wms_task + stg_task_item
        pass

    def _create_picking_task_from_wb_order(self, order: dict, account_id: str) -> None:
        """Insert a picking task + items for a single WB order."""
        pass
```

---

## 5. Celery Tasks — New File

**File:** `workers/app/tasks/wms.py`

```python
"""WMS background tasks."""

from __future__ import annotations

import os
from datetime import datetime

from app.utils.celery_helpers import shared_task
from app.utils.runtime import get_ch_client, log_task_run, new_run_context
from celery import current_task

from app.services.wms_sync_service import WmsSyncService


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def sync_ozon_fbs_orders(self):
    """Periodic: fetch new Ozon FBS orders, create picking tasks."""
    ctx = new_run_context()
    ch = get_ch_client()
    s = WmsSyncService(
        ch,
        ozon_client_id=os.getenv("OZON_CLIENT_ID", ""),
        ozon_api_key=os.getenv("OZON_API_KEY", ""),
    )
    result = s.sync_ozon_fbs_orders(WmsOzonOrderSyncRequest())
    log_task_run(ctx, "wms.sync_ozon_fbs_orders", result)
    return result


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def sync_wb_fbs_orders(self):
    """Periodic: fetch new WB FBS orders, create picking tasks."""
    ctx = new_run_context()
    ch = get_ch_client()
    s = WmsSyncService(
        ch,
        wb_token=os.getenv("WB_STATISTICS_TOKEN", ""),
    )
    result = s.sync_wb_fbs_orders(WmsWbOrderSyncRequest())
    log_task_run(ctx, "wms.sync_wb_fbs_orders", result)
    return result


@shared_task(bind=True, max_retries=3, default_retry_delay=120)
def push_shipment_to_marketplace(self, shipment_id: str):
    """Push a completed WMS shipment to Ozon/WB."""
    ctx = new_run_context()
    ch = get_ch_client()
    # Load shipment, call appropriate marketplace API
    log_task_run(ctx, "wms.push_shipment", {"shipment_id": shipment_id})
    return {"ok": True, "shipment_id": shipment_id}


@shared_task(bind=True)
def generate_labels_for_shipment(self, shipment_id: str):
    """Auto-generate labels for all items in a shipment."""
    # Generate barcodes, insert into wms_label
    pass


@shared_task(bind=True)
def complete_inventory(self, inventory_id: str):
    """Process completed inventory: calculate differences, create correction tasks."""
    pass
```

---

### 5.1. Beat Schedule Update

Add to `workers/app/beat_schedule.py`:

```python
"wms_sync_ozon_fbs_orders": {
    "task": "tasks.wms.sync_ozon_fbs_orders",
    "schedule": crontab(minute="*/10"),  # every 10 min
},
"wms_sync_wb_fbs_orders": {
    "task": "tasks.wms.sync_wb_fbs_orders",
    "schedule": crontab(minute="*/10"),
},
```

---

## 6. Config Updates

### 6.1. Add to `backend/app/core/config.py`

```python
wb_supplier_token: str = Field(default="", alias="WB_SUPPLIER_TOKEN")
# (ozon_client_id, ozon_api_key, wb_statistics_token already exist)
```

### 6.2. Add to `backend/app/main.py`

```python
from app.api.v1 import wms, wms_sync

app.include_router(wms.router, prefix="/api/v1")
app.include_router(wms_sync.router, prefix="/api/v1")
```

---

## 7. Frontend — React Components

### 7.1. New Page: `frontend/src/pages/Wms.jsx`

Key sections (tab-based, same pattern as Pim.jsx and Integrations.jsx):

| Tab | Description |
|-----|-------------|
| `warehouses` | CRUD складов + адресных мест (locations) |
| `receiving` | Приход товара: создание поставки, поштучная приёмка |
| `tasks` | Задания кладовщику: фильтр по статусу, назначение, выполнение |
| `labels` | Генерация/печать этикеток |
| `shipments` | Отгрузки: формирование, передача в Ozon/WB |
| `transfers` | Перемещения между складами |
| `inventory` | Инвентаризация |
| `stock` | Текущие остатки по WMS (с разбивкой по ячейкам) |
| `sync` | Синхронизация с маркетплейсами (панель управления) |

### 7.2. Navigation update

Add to `Layout.jsx`:

```javascript
{ id: "wms", icon: Package }  // import Package from @phosphor-icons/react
```

And corresponding i18n keys in `i18n.jsx`:
- `nav.wms`: "WMS / Склад"
- `pageTitles.wms`: "Складской учёт"
- `wms.warehouses`, `wms.receiving`, `wms.tasks`, etc.

### 7.3. Reusable components needed

| Component | Purpose |
|-----------|---------|
| `LocationPicker.jsx` | Древовидный выбор ячейки (склад → ряд → стеллаж → полка) |
| `BarcodeInput.jsx` | Поле ввода/сканирования штрихкода |
| `TaskCard.jsx` | Карточка задания (перетаскиваемая для Kanban) |
| `LabelPreview.jsx` | Предпросмотр этикетки перед печатью |
| `StatusBadge.jsx` | Цветной статус (Enum → цвет) |

---

## 8. Ozon/WB Integration Details

### Ozon FBS API

| Endpoint | Purpose | Method |
|----------|---------|--------|
| `/v3/posting/fbs/unfulfilled/list` | Get orders awaiting packaging | POST |
| `/v4/posting/fbs/ship` | Mark posting as shipped | POST |
| `/v2/posting/fbs/set-track-number` | Set tracking number | POST |
| `/v1/product/import/stocks` | Upload stock updates | POST |

Headers: `Client-Id`, `Api-Key`

### WB FBS API (Suppliers)

| Endpoint | Purpose | Method |
|----------|---------|--------|
| `/api/v3/orders` | Get unshipped orders | GET |
| `/api/v3/shipments` | Create shipment | POST |
| `/api/v2/stocks` | Upload stock updates | POST |

Headers: `Authorization: <token>`

Env vars needed:
- `OZON_CLIENT_ID`, `OZON_API_KEY` (already for analytics)
- `WB_STATISTICS_TOKEN` (already for analytics)
- `WB_SUPPLIER_TOKEN` (new — for FBS shipment creation)

---

## 9. Complete File Map

```
warehouse/migrations/0021_wms.sql          -- ClickHouse DDL

backend/app/models/wms.py                   -- Pydantic models
backend/app/models/wms_sync.py              -- Sync models

backend/app/services/wms_service.py         -- Service layer
backend/app/services/wms_sync_service.py    -- Marketplace sync

backend/app/api/v1/wms.py                   -- API endpoints
backend/app/api/v1/wms_sync.py              -- Sync endpoints

workers/app/tasks/wms.py                    -- Celery tasks
# ↑ update workers/app/celery_app.py + beat_schedule.py

frontend/src/pages/Wms.jsx                  -- React page
frontend/src/components/Wms*.jsx            -- WMS-specific components
# ↑ update frontend/src/App.jsx (add to PAGES)
# ↑ update frontend/src/components/Layout.jsx (add nav item)
# ↑ update frontend/src/utils/i18n.jsx (add translations)
```

---

## 10. Implementation Priority

| Phase | What | Depends on |
|-------|------|-----------|
| 1 | Migration 0021_wms.sql | nothing |
| 2 | Models + Service (Warehouses, Locations, Suppliers) | phase 1 |
| 3 | API endpoints (warehouses, locations, suppliers) | phase 2 |
| 4 | Frontend (Wms.jsx — warehouses + locations tabs) | phase 3 |
| 5 | Receiving (models + service + API + frontend) | phase 4 |
| 6 | Tasks (full lifecycle + frontend card UI) | phase 4 |
| 7 | Labels (generation + print) | phase 4 |
| 8 | Shipments + Transfers + Inventory | phases 5-6 |
| 9 | Ozon/WB sync (sync service + Celery tasks) | phases 6-7 |
| 10 | Stock MRT + dashboard | phases 5-9 |
