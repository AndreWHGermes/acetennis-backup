# Database Entity Model: Full Stairs CRM (Session 2026-06-13)

## Overview

This document captures the complete entity model for the stairs CRM system. 17+ entity tables across 5 logical groups, derived from client dictation + 5 Excel files + 1 PDF pricing sheet.

## Group 1: People & Roles

### 1. users — All people in system

Base table. Partners and clients both extend this via 1:1 linked tables.

Fields: id, name, phone, telegram_id, telegram_username, email, is_active, created_at

### 2. partners — Business partners (1:1 from users)

Fields: user_id (FK), role (manufacturer/surveyor/advertising_agent/project_manager/manager/admin), specialization, default_commission_pct, is_active

Partner roles: manufacturer (изготовитель), surveyor (замерщик), advertising_agent (рекламный партнёр), project_manager (прораб/проектировщик), manager (менеджер), admin (администратор)

### 3. clients — Customers (1:1 from users, no commissions)

Fields: user_id (FK), passport_series, passport_number, passport_issued_by, passport_issued_date, inn, address_legal

## Group 2: Lead & Client Process

### 4. leads — Incoming leads

Fields: id, client_id (FK), source (yandex_direct/avito/google/word_of_mouth/partner/other), source_partner_id (FK→partners), manager_id (FK→partners), created_at, status, telegram_topic_link

### 5. client_notes — Preferences & comments

Fields: id, client_id (FK), wish_type, content (free text), created_at, created_by

### 6. site_visits — Surveyor visits

Fields: id, client_id (FK), surveyor_id (FK→partners), scheduled_date, actual_date, is_paid, visit_cost, status (scheduled/completed/cancelled), notes

### 7. measurements — Opening dimensions

Fields: id, visit_id (FK), client_id (FK), existing_stair_type (none/concrete/metal), planned_stair_type, opening_height_mm, opening_width_mm, opening_depth_mm, steps_count_estimated, photo_links (JSON), measured_at

## Group 3: Quoting & Catalog

### 8. materials_catalog — Master product catalog with article IDs

The user's designed article system: each article ID encodes characteristics (element type, thickness, material, variant). E.g. ST-20-SOS-001.

Fields: article_id (PK, e.g. "ST-20-SOS-001"), category, element_type, wood_species, lamel_type (цельноламельный/срощенно-ламельный), thickness_mm, length_mm, width_mm, height_mm, base_price, unit, description

### 9. product_options — Optional extras per catalog item

Fields: id, article_id (FK), option_type (installation/painting/delivery), option_name, price

### 10. paint_catalog — Paint/finish types and colors

Finish levels: 0-без_покраски / 1-лак / 2-лак+тон_каталог / 2+-лак+тон_цвет_клиента / 3-эмаль_ral / 3+-эмаль_цвет_клиента

### 11. quotes — Commercial proposals (КП)

Fields: id, client_id (FK), visit_id (FK), status (draft/accurate/needs_refinement), total_amount, created_at, valid_until, notes

### 12. quote_items — Line items in quote

Fields: id, quote_id (FK), article_id (FK→materials_catalog), quantity, unit_price, total_price, options_selected (JSON), has_accurate_price

## Group 4: Contracts & Finance

### 13. contracts — Signed contracts

Fields: id, client_id (FK), quote_id (FK), contract_number, manager_id (FK→partners), surveyor_id (FK), manufacturer_id (FK), created_date, signed_date, total_amount, manufacturing_days, commission_pcts for each partner role, status

### 14. supplementary_agreements — Допсоглашения

Fields: id, contract_id (FK), number, created_date, signed_date, description, amount_delta, status

### 15. payment_stages — Payment schedule per contract

Fields: id, contract_id (FK), supplementary_agreement_id (FK, nullable), stage_number, stage_name (design/prepayment/delivery/completion), percent_of_total, amount, planned_date, payment_date, payment_form (cash/card_transfer/bank_transfer), is_paid

### 16. commission_payments — Actual commission payouts

Fields: id, contract_id (FK), partner_id (FK→partners), role_in_deal, amount, is_paid, paid_date

## Group 5: Documents & Logistics

### 17. documents — Legal documents per contract

Fields: id, contract_id (FK), document_type, status (not_generated/under_review/signed/paid), file_path, created_date, signed_date, notes

### 18. calendar_events — Scheduled events

Fields: id, client_id (FK), event_type, partner_id (FK), scheduled_date, status, address, notes

## Group 6: Catalog & Services (Extended — Deployed in v4 core-data.js)

### 19. materials — Material catalog with base coefficients
Fields: id, name (Сосна/Лиственница/Бук/Ясень/Дуб/МДФ/Фанера), type (массив/МДФ/фанера/металл), lamella (цельноламельный/срощенно-ламельный), thickness (20/40 мм), price (coefficient: 1.0/1.6/2.0/2.3/2.5/0.8/0.7)

### 20. glassProducts — Glass types for railings
Fields: id, type (закалённое/триплекс), thickness (8/10 мм), color (прозрачное/матовое), price_per_m2, trapezoid_coeff (1.2-1.3)

### 21. services — Service catalog
Fields: id, name (Монтаж наклонный/прямой, Окраска RAL, Выезд на замер), unit (м.п./м2/шт), price

### 22. deliveryZones — Zone-based delivery pricing
Fields: id, zone (СПб КАД, СПб ЗСД, Ленобласть до 30км/30-60км/>60км), fixed_price, price_per_km

### 23. configCoeffs — System coefficients
Fields: id, name (oversize/trapezoid/weight_per_m2), value

### 24. fittings — Hardware catalog
Fields: id, name, unit, price, note

### 25. stairComponents — Structural component types
Fields: id, category (деревянный каркас/ограждения/оснащение), name (Тетива/Косоур/Ступень/Подступенок/Площадка/Перила/Балясина/Поручень/Металлокаркас/Крепёж)

### 26. productCatalog — Full product nomenclatura (for future use)
Fields: id, article, category, element_type, material_id (FK), lamella, thickness/length/width/height_mm, base_price, unit

### 27. productOptions — Options per catalog item (for future use)
Fields: id, catalog_id (FK), option_type (installation/painting/delivery), name, price, ral_code

### 28. leadLog — Chronological status history (27 steps)
Fields: id, client_id (FK), status (from "Новый лид" to "Завершено" — 27 defined steps), date, responsible_id (FK→partners), next_contact_date, files

## Step 27: Pipeline Statuses (Lead Log Steps)

All 27 defined statuses for lead_log:
1. Новый лид  2. Контакт установлен  3. Назначен замер  4. Замер выполнен
5. Предрасчёт готов  6. КП отправлено  7. КП согласование  8. КП утверждено
9. Договор подготовлен  10. Договор подписан  11. Предоплата получена  12. Проектирование
13. Проект утверждён  14. Закупка материалов  15. Изготовление  16. Окраска
17. Доставка  18. Монтаж  19. Сдача объекта  20. Акт подписан  21. Остаток оплачен
22. Завершено  23. Отказ на замере  24. Отказ после КП  25. Отказ после договора
26. Заморожено  27. Архив

The core-data.js v4 uses a compacted 24-stage version (stages 1-22 as active, 23-24 as terminal). The full 27-step is defined for lead_log.

## Material Coefficients (from Excel)

Base = Сосна/Ель БС срощенная = 1.0. Лиственница срощ: 1.2-1.6, Бук срощ: 1.6-2.0, Ясень срощ: 2.3-2.4, Дуб срощ: 2.5-2.6.

## Source Files

5 Excel files + 1 PDF in /opt/data/cache/documents/ — covering cladding, wood frame, metal frame, catalog assembly, and summary pricing.
