"""WB response parsers."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from collectors.common.time import as_ch_datetime, parse_dt


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_datetime(value: Any, default: datetime | None = None) -> datetime:
    if isinstance(value, datetime):
        return value.astimezone(UTC)
    if isinstance(value, str):
        parsed = parse_dt(value)
        if parsed:
            return parsed
    return default or datetime.now(UTC)


def parse_sales(
    records: list[dict[str, Any]], run_id: str, account_id: str
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in records:
        last_change = _to_datetime(item.get("lastChangeDate") or item.get("lastChangeDt"))
        event_ts = _to_datetime(item.get("date"), default=last_change)
        quantity = _safe_int(item.get("quantity") or item.get("saleQty") or 1, 1)
        is_return = (
            1 if quantity < 0 or "возврат" in str(item.get("supplierOperName", "")).lower() else 0
        )
        rows.append(
            {
                "run_id": run_id,
                "account_id": account_id,
                "srid": str(item.get("srid") or item.get("saleID") or item.get("gNumber") or ""),
                "last_change_ts": as_ch_datetime(last_change),
                "event_ts": as_ch_datetime(event_ts),
                "nm_id": _safe_int(item.get("nmId")),
                "chrt_id": _safe_int(item.get("chrtId")),
                "barcode": item.get("barcode"),
                "quantity": abs(quantity),
                "price_rub": _safe_float(
                    item.get("priceWithDisc") or item.get("totalPrice") or item.get("forPay")
                ),
                "payout_rub": _safe_float(item.get("forPay")) or 0.0,
                "is_return": is_return,
                "payload": json.dumps(item, ensure_ascii=True),
            }
        )
    return rows


def parse_orders(
    records: list[dict[str, Any]], run_id: str, account_id: str
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in records:
        last_change = _to_datetime(item.get("lastChangeDate") or item.get("lastChangeDt"))
        event_ts = _to_datetime(item.get("date"), default=last_change)
        rows.append(
            {
                "run_id": run_id,
                "account_id": account_id,
                "srid": str(item.get("srid") or item.get("odid") or item.get("gNumber") or ""),
                "last_change_ts": as_ch_datetime(last_change),
                "event_ts": as_ch_datetime(event_ts),
                "nm_id": _safe_int(item.get("nmId")),
                "chrt_id": _safe_int(item.get("chrtId")),
                "quantity": max(1, _safe_int(item.get("quantity"), 1)),
                "price_rub": _safe_float(
                    item.get("totalPrice") or item.get("priceWithDisc") or item.get("price")
                ),
                "payload": json.dumps(item, ensure_ascii=True),
            }
        )
    return rows


def parse_stocks(
    records: list[dict[str, Any]],
    run_id: str,
    account_id: str,
    snapshot_ts: datetime,
) -> list[dict[str, Any]]:
    snap = as_ch_datetime(snapshot_ts)
    rows: list[dict[str, Any]] = []
    for item in records:
        rows.append(
            {
                "run_id": run_id,
                "account_id": account_id,
                "snapshot_ts": snap,
                "nm_id": _safe_int(item.get("nmId")) or None,
                "chrt_id": _safe_int(item.get("chrtId")),
                "sku": item.get("sku"),
                "warehouse_id": _safe_int(item.get("warehouseId")) or None,
                "amount": _safe_int(
                    item.get("quantity")
                    or item.get("quantityFull")
                    or item.get("inWayToClient")
                    or 0
                ),
                "payload": json.dumps(item, ensure_ascii=True),
            }
        )
    return rows


def parse_funnel(
    records: list[dict[str, Any]], run_id: str, account_id: str
) -> list[dict[str, Any]]:
    """Parse the new v3 sales-funnel response format.

    New format (2024+):
    [
      {
        "product": { ... },
        "history": [
          {
            "date": "2024-10-23",
            "openCount": 45,
            "cartCount": 34,
            "orderCount": 19,
            "orderSum": 1262,
            "buyoutCount": 19,
            "buyoutSum": 1262,
            "buyoutPercent": 35,
            "addToCartConversion": 43
          }
        ],
        "currency": "RUB"
      }
    ]
    """
    rows: list[dict[str, Any]] = []
    for item in records:
        product = item.get("product") or {}
        product_id = _safe_int(product.get("nmId") or product.get("id"))

        history = item.get("history")
        if not isinstance(history, list):
            continue

        currency = str(item.get("currency", "RUB"))

        for entry in history:
            day_val = _to_datetime(entry.get("date")).date()
            rows.append(
                {
                    "run_id": run_id,
                    "account_id": account_id,
                    "day": day_val,
                    "nm_id": product_id,
                    "open_card_count": _safe_int(entry.get("openCount")),
                    "add_to_cart_count": _safe_int(entry.get("cartCount")),
                    "orders_count": _safe_int(entry.get("orderCount")),
                    "orders_sum_rub": _safe_float(entry.get("orderSum")),
                    "buyouts_count": _safe_int(entry.get("buyoutCount")),
                    "buyouts_sum_rub": _safe_float(entry.get("buyoutSum")),
                    "cancel_count": _safe_int(entry.get("cancelCount") or 0),
                    "cancel_sum_rub": _safe_float(entry.get("cancelSum") or 0.0),
                    "add_to_cart_conv": _safe_float(entry.get("addToCartConversion")),
                    "cart_to_order_conv": 0.0,  # not provided by new API
                    "buyout_percent": _safe_float(entry.get("buyoutPercent")),
                    "add_to_wishlist": _safe_int(entry.get("wishlistCount") or 0),
                    "currency": currency,
                    "payload": json.dumps(item, ensure_ascii=True),
                }
            )
    return rows


def parse_ads_daily(
    records: list[dict[str, Any]], run_id: str, account_id: str
) -> list[dict[str, Any]]:
    """Parse WB advertising stats response.

    GET /adv/v1/adverts returns: [{ "advertId": ..., "name": ..., ... }]
    POST /adv/v1/stats returns: [{ "stats": [{ "item_id": ..., "daily_stats": [...], ... }] }]

    We extract daily stats from each campaign's response.
    """
    rows: list[dict[str, Any]] = []
    for campaign_group in records:
        stats_list = campaign_group.get("stats")
        if not isinstance(stats_list, list):
            continue

        for campaign_stats in stats_list:
            campaign_id = str(campaign_stats.get("item_id", ""))
            campaign_name = str(campaign_stats.get("item_name", ""))
            advert_type = _safe_int(campaign_stats.get("advert_type"))

            # Daily breakdown
            daily_stats = campaign_stats.get("daily_stats")
            if isinstance(daily_stats, list):
                for day_entry in daily_stats:
                    day_str = day_entry.get("date", "")
                    day = _to_datetime(day_str).date() if day_str else datetime.now(UTC).date()

                    # Aggregate all app_type_stats
                    total_views = 0
                    total_clicks = 0
                    total_orders = 0
                    total_atbs = 0

                    app_type_stats = day_entry.get("app_type_stats")
                    if isinstance(app_type_stats, list):
                        for app_entry in app_type_stats:
                            app_stats = app_entry.get("stats")
                            if isinstance(app_stats, list):
                                for s in app_stats:
                                    total_views += _safe_int(s.get("views"))
                                    total_clicks += _safe_int(s.get("clicks"))
                                    total_orders += _safe_int(s.get("orders"))
                                    total_atbs += _safe_int(s.get("atbs"))

                    rows.append(
                        {
                            "run_id": run_id,
                            "account_id": account_id,
                            "day": day,
                            "campaign_id": campaign_id,
                            "campaign_name": campaign_name,
                            "advert_type": advert_type,
                            "impressions": total_views,
                            "clicks": total_clicks,
                            "cost": _safe_float(campaign_stats.get("expenses", 0)),
                            "orders": total_orders,
                            "revenue": _safe_float(campaign_stats.get("price", 0.0)),
                            "atbs": total_atbs,
                            "payload": json.dumps(campaign_stats, ensure_ascii=True),
                        }
                    )
            else:
                # No daily breakdown — use aggregate campaign-level data
                day = datetime.now(UTC).date()
                rows.append(
                    {
                        "run_id": run_id,
                        "account_id": account_id,
                        "day": day,
                        "campaign_id": campaign_id,
                        "campaign_name": campaign_name,
                        "advert_type": advert_type,
                        "impressions": _safe_int(campaign_stats.get("views")),
                        "clicks": _safe_int(campaign_stats.get("clicks")),
                        "cost": _safe_float(campaign_stats.get("expenses", 0)),
                        "orders": _safe_int(campaign_stats.get("orders")),
                        "revenue": _safe_float(campaign_stats.get("price", 0.0)),
                        "atbs": _safe_int(campaign_stats.get("atbs")),
                        "payload": json.dumps(campaign_stats, ensure_ascii=True),
                    }
                )
    return rows
