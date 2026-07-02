# ER-диаграмма базы данных промышленного B2B/B2G портала электромонтажной компании

> **Стек:** Django 4.x + DRF + PostgreSQL 15+
> **Дата:** 2026-07-02
> **Версия:** 1.0

---

## Содержание

1. [Mermaid ER-диаграмма](#mermaid-er-диаграмма)
2. [Описание сущностей по модулям](#описание-сущностей-по-модулям)
   - [1. Users — Пользователи и компании](#1-users--пользователи-и-компании)
   - [2. Catalog — Каталог продукции](#2-catalog--каталог-продукции)
   - [3. Calculator — Инженерный калькулятор](#3-calculator--инженерный-калькулятор)
   - [4. Orders — Заказы](#4-orders--заказы)
   - [5. Warehouse — Склад и резервирование](#5-warehouse--склад-и-резервирование)
   - [6. Projects — Проекты-кейсы](#6-projects--проекты-кейсы)
   - [7. Blog — Инженерный блог](#7-blog--инженерный-блог)
   - [8. Documents — Финансовые документы](#8-documents--финансовые-документы)
   - [9. Chat — Чат и поддержка](#9-chat--чат-и-поддержка)
   - [10. Tenders — Тендерный отдел (B2G)](#10-tenders--тендерный-отдел-b2g)
   - [11. Substitutes — Аналоги товаров](#11-substitutes--аналоги-товаров)
   - [12. Bonus — Бонусная программа](#12-bonus--бонусная-программа)
   - [13. Reviews — Отзывы](#13-reviews--отзывы)
   - [14. Services — Услуги](#14-services--услуги)
3. [Статусная модель заказа](#статусная-модель-заказа)
4. [Индексы и производительность](#индексы-и-производительность)
5. [Примечания по реализации в Django](#примечания-по-реализации-в-django)

---

## Mermaid ER-диаграмма

```mermaid
erDiagram

    %% ============================================================
    %% 1. USERS
    %% ============================================================
    User {
        bigint id PK
        varchar username UK "Уникальное имя"
        varchar email UK "E-mail"
        varchar password_hash "Хэш пароля (PBKDF2)"
        enum role "b2c|b2b|engineer|manager|admin"
        boolean is_active
        boolean is_staff
        boolean is_verified
        boolean two_fa_enabled "2FA Google Authenticator"
        varchar phone "Телефон"
        varchar avatar_url
        timestamp last_login
        timestamp created_at
        timestamp updated_at
    }

    Company {
        bigint id PK
        varchar name "Наименование юрлица"
        varchar inn UK "ИНН"
        varchar kpp "КПП"
        varchar ogrn "ОГРН"
        varchar legal_address "Юридический адрес"
        varchar bank_name "Банк"
        varchar bank_account "Расчётный счёт"
        varchar bank_bik "БИК"
        varchar contact_person "Контактное лицо"
        varchar contact_phone
        varchar contact_email
        boolean is_sro_member "Членство в СРО"
        date sro_expiry "Срок действия СРО"
        timestamp created_at
        timestamp updated_at
    }

    UserProfile {
        bigint id PK
        bigint user_id FK "→ User"
        bigint company_id FK "→ Company (nullable, для B2B)"
        varchar first_name
        varchar last_name
        varchar patronymic "Отчество"
        varchar position "Должность (для B2B)"
        text bio "О себе"
        date birth_date
        varchar telegram_username
        varchar whatsapp_number
        boolean subscribe_news
        boolean subscribe_promo
        boolean subscribe_tech
        jsonb notification_prefs "Настройки уведомлений"
        timestamp created_at
        timestamp updated_at
    }

    Address {
        bigint id PK
        bigint user_id FK "→ User"
        bigint company_id FK "→ Company (nullable)"
        enum type "shipping|billing|legal|actual"
        varchar title "Название (Дом, Офис…)"
        varchar country
        varchar region
        varchar city
        varchar street
        varchar building
        varchar apartment "Квартира/офис"
        varchar postal_code
        float latitude "Для PostGIS"
        float longitude "Для PostGIS"
        boolean is_default
        timestamp created_at
    }

    %% ============================================================
    %% 2. CATALOG
    %% ============================================================
    Category {
        bigint id PK
        bigint parent_id FK "→ Category (self-ref, nullable)"
        varchar name
        varchar slug UK "ЧПУ URL"
        text description
        varchar seo_title
        text seo_description
        varchar image_url
        integer sort_order
        boolean is_published
        integer level "Уровень вложенности"
        varchar path "Materialized path (1/3/7/)"
        timestamp created_at
        timestamp updated_at
    }

    Brand {
        bigint id PK
        varchar name "ABB, Schneider, IEK…"
        varchar slug UK
        varchar logo_url
        text description
        varchar country_origin
        boolean is_published
        integer sort_order
        timestamp created_at
    }

    Series {
        bigint id PK
        bigint brand_id FK "→ Brand"
        varchar name "System Pro M, S200…"
        varchar slug
        text description
        boolean is_published
        timestamp created_at
    }

    Product {
        bigint id PK
        bigint category_id FK "→ Category"
        bigint brand_id FK "→ Brand"
        bigint series_id FK "→ Series (nullable)"
        varchar article UK "Артикул / SKU"
        varchar name
        varchar slug UK "ЧПУ URL"
        text short_description
        text full_description
        decimal price "Цена (Numeric 12,2)"
        decimal old_price "Старая цена (nullable)"
        decimal purchase_price "Цена закупки"
        varchar currency "RUB|USD|EUR"
        varchar unit "шт|м|кг|компл"
        decimal weight_kg "Вес, кг"
        decimal length_mm
        decimal width_mm
        decimal height_mm
        varchar ip_rating "IP20, IP54, IP65…"
        varchar nominal_current "Номинальный ток"
        varchar nominal_voltage "Напряжение"
        integer warranty_months "Гарантия, мес."
        boolean is_published
        boolean is_popular
        boolean is_novelty
        boolean is_sale
        boolean is_3d_available "Есть 3D-модель"
        varchar model_3d_url "URL 3D-модели"
        jsonb extra_specs "Доп. характеристики (JSONB)"
        integer stock_status "in_stock|on_order|out_of_stock"
        integer views_count
        float rating_avg "Средний рейтинг"
        integer reviews_count
        timestamp created_at
        timestamp updated_at
    }

    ProductImage {
        bigint id PK
        bigint product_id FK "→ Product"
        varchar image_url
        varchar alt_text
        integer sort_order
        boolean is_primary
        timestamp created_at
    }

    ProductDocument {
        bigint id PK
        bigint product_id FK "→ Product"
        varchar title "Паспорт, сертификат…"
        enum doc_type "passport|certificate|manual|schema|other"
        varchar file_url
        varchar file_type "PDF|DWG|XLSX"
        bigint file_size_bytes
        integer sort_order
        timestamp created_at
    }

    ProductCharacteristic {
        bigint id PK
        bigint product_id FK "→ Product"
        varchar name "Номинальный ток"
        varchar value "16А"
        varchar unit "А|В|мм|кг"
        varchar group_name "Электрические|Габариты"
        integer sort_order
        timestamp created_at
    }

    %% ============================================================
    %% 3. CALCULATOR
    %% ============================================================
    CalculatorConfig {
        bigint id PK
        varchar name "Конфигурация: ЩУ, АВР, ЩР…"
        varchar slug UK
        text description
        jsonb available_params "Доступные параметры (JSONB schema)"
        jsonb pricing_rules "Правила расчёта стоимости"
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    CalculatorPreset {
        bigint id PK
        bigint user_id FK "→ User (nullable, для гостей)"
        bigint config_id FK "→ CalculatorConfig"
        varchar name "Мой расчёт №1"
        jsonb params "Введённые параметры"
        decimal total_price
        boolean is_shared "Публичный пресет"
        timestamp created_at
        timestamp updated_at
    }

    CalculationResult {
        bigint id PK
        bigint preset_id FK "→ CalculatorPreset (nullable)"
        bigint user_id FK "→ User (nullable)"
        bigint config_id FK "→ CalculatorConfig"
        varchar session_id "ID сессии для гостей"
        jsonb input_params "Полные входные параметры"
        decimal total_price "Итоговая цена"
        decimal assembly_coefficient "Коэффициент сборки"
        decimal urgency_coefficient "Коэффициент срочности"
        decimal delivery_price "Стоимость доставки"
        decimal weight_total_kg "Общий вес"
        varchar dimensions "ВхШхГ"
        integer estimated_days "Срок изготовления"
        varchar status "draft|calculated|converted_to_order"
        timestamp created_at
    }

    CalculationItem {
        bigint id PK
        bigint result_id FK "→ CalculationResult"
        bigint product_id FK "→ Product (nullable)"
        varchar article "Артикул (если нет product)"
        varchar name
        integer quantity
        decimal unit_price
        decimal total_price
        boolean is_manual "Ручное добавление"
        integer sort_order
        timestamp created_at
    }

    %% ============================================================
    %% 4. ORDERS
    %% ============================================================
    Order {
        bigint id PK
        varchar order_number UK "Номер заказа (ORM-2026-0001)"
        bigint user_id FK "→ User"
        bigint company_id FK "→ Company (nullable, для B2B)"
        bigint manager_id FK "→ User (менеджер, nullable)"
        bigint engineer_id FK "→ User (инженер, nullable)"
        bigint calculation_id FK "→ CalculationResult (nullable)"
        bigint shipping_address_id FK "→ Address"
        enum order_type "product|service|combined"
        enum status "draft|sent|designing|assembly|testing|ready|shipping|delivery|completed|closed"
        decimal subtotal "Сумма позиций"
        decimal discount_amount "Скидка"
        decimal bonus_applied "Списано бонусов"
        decimal delivery_cost "Доставка"
        decimal total_amount "Итого к оплате"
        decimal paid_amount "Оплачено"
        varchar currency "RUB"
        text client_comment "Комментарий клиента"
        text internal_note "Заметка менеджера"
        date planned_ship_date "Плановая дата отгрузки"
        date actual_ship_date "Фактическая дата отгрузки"
        boolean is_urgent "Срочный заказ (+20%)"
        boolean is_cancelled
        varchar cancellation_reason
        bigint promo_code_id FK "→ PromoCode (nullable)"
        timestamp created_at
        timestamp updated_at
    }

    OrderItem {
        bigint id PK
        bigint order_id FK "→ Order"
        bigint product_id FK "→ Product (nullable)"
        bigint service_id FK "→ Service (nullable)"
        varchar article
        varchar name
        integer quantity
        decimal unit_price
        decimal total_price
        jsonb specs "Доп. параметры (номинал, IP…)"
        integer sort_order
        timestamp created_at
    }

    OrderDocument {
        bigint id PK
        bigint order_id FK "→ Order"
        enum doc_type "specification|invoice|act|commercial_proposal|waybill"
        varchar file_url
        varchar file_name
        bigint file_size_bytes
        boolean is_signed_ecp "Подписан ЭЦП"
        varchar ecp_signature_hash
        bigint uploaded_by_id FK "→ User"
        timestamp created_at
    }

    OrderStatusHistory {
        bigint id PK
        bigint order_id FK "→ Order"
        enum from_status
        enum to_status
        bigint changed_by_id FK "→ User"
        text comment
        timestamp changed_at
    }

    %% ============================================================
    %% 5. WAREHOUSE
    %% ============================================================
    StockItem {
        bigint id PK
        bigint product_id FK "→ Product"
        integer quantity_total "Общий остаток"
        integer quantity_reserved "Зарезервировано"
        integer quantity_available "Доступно (total - reserved)"
        integer critical_threshold "Критический минимум"
        decimal purchase_price "Цена закупки (актуальная)"
        varchar warehouse_location "Место на складе (ячейка)"
        boolean is_tracked "Ведётся ли учёт"
        timestamp last_restocked "Последнее поступление"
        timestamp created_at
        timestamp updated_at
    }

    StockReservation {
        bigint id PK
        bigint stock_item_id FK "→ StockItem"
        bigint order_id FK "→ Order (nullable)"
        bigint user_id FK "→ User (для корзины)"
        integer quantity "Зарезервировано шт."
        enum status "active|confirmed|expired|cancelled"
        timestamp reserved_at
        timestamp expires_at "30 минут для корзины"
        timestamp confirmed_at "При оформлении заказа"
        timestamp created_at
    }

    StockMovement {
        bigint id PK
        bigint stock_item_id FK "→ StockItem"
        enum movement_type "incoming|outgoing|return|adjustment|reservation"
        integer quantity "Положительное=приход, отрицательное=расход"
        varchar document_ref "Номер документа (накладная)"
        bigint order_id FK "→ Order (nullable)"
        bigint performed_by_id FK "→ User"
        text note "Комментарий"
        timestamp moved_at
        timestamp created_at
    }

    %% ============================================================
    %% 6. PROJECTS
    %% ============================================================
    Project {
        bigint id PK
        varchar title "Название проекта"
        varchar slug UK
        text short_description
        text full_description
        text task_description "Задача заказчика"
        text solution_description "Предложенное решение"
        text result_description "Результат"
        varchar client_name "Заказчик"
        varchar industry "Отрасль"
        enum object_type "residential|commercial|industrial|private|social"
        decimal power_kw "Мощность, кВт"
        varchar region "Регион"
        integer year_completed "Год реализации"
        decimal budget "Бюджет (можно скрыть)"
        boolean show_budget "Показывать бюджет"
        varchar duration_text "Сроки выполнения"
        boolean is_published
        integer sort_order
        integer views_count
        float rating_avg
        timestamp created_at
        timestamp updated_at
    }

    ProjectImage {
        bigint id PK
        bigint project_id FK "→ Project"
        varchar image_url
        varchar alt_text
        enum section "gallery|schema|process"
        integer sort_order
        boolean is_primary
        timestamp created_at
    }

    ProjectDocument {
        bigint id PK
        bigint project_id FK "→ Project"
        varchar title "Однолинейная схема, Акт…"
        enum doc_type "schema|act|report|certificate|other"
        varchar file_url
        varchar file_type "PDF|DWG"
        bigint file_size_bytes
        integer sort_order
        timestamp created_at
    }

    %% ============================================================
    %% 7. BLOG
    %% ============================================================
    Article {
        bigint id PK
        varchar title
        varchar slug UK
        text excerpt "Краткий анонс"
        text content "Полный текст (Rich/HTML)"
        bigint author_id FK "→ User (инженер/автор)"
        bigint category_id FK "→ Category (nullable)"
        varchar cover_image_url
        enum content_type "instruction|review|news|video|case"
        boolean is_published
        boolean comments_enabled
        integer views_count
        integer likes_count
        integer dislikes_count
        varchar seo_title
        text seo_description
        timestamp published_at
        timestamp created_at
        timestamp updated_at
    }

    ArticleComment {
        bigint id PK
        bigint article_id FK "→ Article"
        bigint user_id FK "→ User"
        bigint parent_id FK "→ ArticleComment (self-ref, nullable)"
        text content
        boolean is_approved "Премодерация"
        timestamp created_at
        timestamp updated_at
    }

    ArticleTag {
        bigint id PK
        varchar name
        varchar slug UK
        timestamp created_at
    }

    %% M2M: Article <-> ArticleTag
    ArticleTagThrough {
        bigint id PK
        bigint article_id FK "→ Article"
        bigint tag_id FK "→ ArticleTag"
    }

    %% ============================================================
    %% 8. DOCUMENTS
    %% ============================================================
    Invoice {
        bigint id PK
        varchar invoice_number UK "Номер счёта"
        bigint order_id FK "→ Order"
        bigint company_id FK "→ Company (наша компания)"
        bigint client_company_id FK "→ Company (покупатель)"
        decimal amount "Сумма счёта"
        decimal nds_amount "Сумма НДС"
        enum status "draft|sent|paid|overdue|cancelled"
        date due_date "Дата оплаты"
        date paid_date "Дата фактической оплаты"
        varchar payment_url "Ссылка на оплату (ЮKassa)"
        boolean is_signed_ecp
        varchar file_url "PDF счёта"
        bigint created_by_id FK "→ User"
        timestamp created_at
        timestamp updated_at
    }

    Specification {
        bigint id PK
        varchar spec_number UK "Номер спецификации"
        bigint order_id FK "→ Order"
        bigint calculation_id FK "→ CalculationResult (nullable)"
        text description
        jsonb items "Состав спецификации (JSONB)"
        decimal total_amount
        enum format_type "pdf|excel"
        varchar file_url
        boolean is_signed_ecp
        bigint created_by_id FK "→ User"
        timestamp created_at
        timestamp updated_at
    }

    Act {
        bigint id PK
        varchar act_number UK "Номер акта"
        bigint order_id FK "→ Order"
        text description "Описание выполненных работ"
        decimal amount "Сумма акта"
        date work_start_date "Начало работ"
        date work_end_date "Окончание работ"
        enum status "draft|sent|signed|rejected"
        boolean is_signed_ecp
        varchar client_signature_hash "Хэш ЭЦП клиента"
        varchar contractor_signature_hash "Хэш ЭЦП исполнителя"
        varchar file_url
        bigint created_by_id FK "→ User"
        timestamp created_at
        timestamp updated_at
    }

    CommercialProposal {
        bigint id PK
        varchar cp_number UK "Номер КП"
        bigint order_id FK "→ Order (nullable)"
        bigint user_id FK "→ User (клиент-получатель)"
        bigint company_id FK "→ Company (nullable)"
        bigint calculation_id FK "→ CalculationResult (nullable)"
        text description
        jsonb items "Позиции КП"
        decimal total_amount
        date valid_until "Действительно до"
        enum template_type "b2b|b2c|b2g|tender"
        enum status "draft|sent|viewed|accepted|rejected|expired"
        varchar file_url "PDF"
        boolean is_sent_email "Отправлено на email"
        bigint created_by_id FK "→ User (менеджер)"
        timestamp created_at
        timestamp updated_at
    }

    %% ============================================================
    %% 9. CHAT
    %% ============================================================
    ChatRoom {
        bigint id PK
        enum room_type "support|order|engineer|general"
        bigint order_id FK "→ Order (nullable, привязка к заказу)"
        varchar title "Название чата"
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    ChatRoomParticipant {
        bigint id PK
        bigint room_id FK "→ ChatRoom"
        bigint user_id FK "→ User"
        enum role "client|engineer|manager|support|bot"
        timestamp joined_at
    }

    ChatMessage {
        bigint id PK
        bigint room_id FK "→ ChatRoom"
        bigint sender_id FK "→ User"
        text content "Текст сообщения"
        varchar file_url "Прикреплённый файл (макс 50 МБ)"
        varchar file_name
        bigint file_size_bytes
        enum message_type "text|image|file|system"
        boolean is_read "Прочитано (синие галочки)"
        timestamp read_at
        timestamp created_at
    }

    %% ============================================================
    %% 10. TENDERS
    %% ============================================================
    Tender {
        bigint id PK
        varchar title "Название тендера"
        varchar tender_number "Номер на площадке"
        text description "Описание закупки"
        enum law_type "44fz|223fz|commercial"
        varchar platform "SberB2B, РТС-Тендер…"
        varchar platform_url "Ссылка на площадку"
        decimal initial_price "Начальная цена"
        decimal our_price "Наша цена"
        date application_deadline "Дедлайн подачи заявки"
        date execution_deadline "Дедлайн исполнения"
        enum status "draft|preparing|submitted|won|lost|cancelled"
        varchar customer_name "Заказчик (гос. орган)"
        varchar customer_inn "ИНН заказчика"
        varchar region "Регион закупки"
        jsonb requirements "Требования (JSONB)"
        bigint assigned_to_id FK "→ User (ответственный)"
        bigint created_by_id FK "→ User"
        timestamp created_at
        timestamp updated_at
    }

    TenderDocument {
        bigint id PK
        bigint tender_id FK "→ Tender"
        varchar title "Тендерная документация"
        enum doc_type "documentation|application|protocol|contract|other"
        varchar file_url
        varchar file_name
        bigint file_size_bytes
        bigint uploaded_by_id FK "→ User"
        timestamp created_at
    }

    %% ============================================================
    %% 11. SUBSTITUTES
    %% ============================================================
    ProductSubstitute {
        bigint id PK
        bigint product_id FK "→ Product (основной товар)"
        bigint substitute_id FK "→ Product (аналог/замена)"
        text reason "Причина замены (срок, цена…)"
        decimal price_diff_percent "Разница в цене, %"
        boolean is_exact_match "Полная совместимость"
        boolean is_recommended "Рекомендованная замена"
        integer sort_order
        timestamp created_at
    }

    %% ============================================================
    %% 12. BONUS
    %% ============================================================
    BonusTransaction {
        bigint id PK
        bigint user_id FK "→ User"
        bigint order_id FK "→ Order (nullable)"
        enum tx_type "accrual|writeoff|expiry|admin_adjust"
        integer amount "Положительное=начисление, отрицательное=списание"
        integer balance_after "Баланс после транзакции"
        text description
        date expiry_date "Дата сгорания (12 мес.)"
        timestamp created_at
    }

    PromoCode {
        bigint id PK
        varchar code UK "Уникальный промокод"
        enum discount_type "percent|fixed|bonus_multiplier"
        decimal discount_value "Значение скидки"
        integer max_uses "Макс. активаций (0=бесконечно)"
        integer current_uses "Текущее кол-во использований"
        date valid_from
        date valid_until
        bigint user_id FK "→ User (nullable, персональный)"
        enum scope "all|category|product|order_type"
        varchar scope_value "ID категории/товара"
        boolean is_active
        bigint created_by_id FK "→ User (менеджер)"
        timestamp created_at
        timestamp updated_at
    }

    %% ============================================================
    %% 13. REVIEWS
    %% ============================================================
    Review {
        bigint id PK
        bigint product_id FK "→ Product (nullable)"
        bigint service_id FK "→ Service (nullable)"
        bigint order_id FK "→ Order (nullable)"
        bigint user_id FK "→ User"
        integer rating "1-5 звёзд"
        text title "Заголовок отзыва"
        text content "Текст отзыва"
        varchar video_url "YouTube-ссылка на видео-отзыв"
        boolean is_approved "Модерация"
        boolean is_published
        text manager_reply "Ответ менеджера"
        timestamp reply_at
        timestamp created_at
        timestamp updated_at
    }

    %% ============================================================
    %% 14. SERVICES
    %% ============================================================
    Service {
        bigint id PK
        varchar name "Электромонтаж, Проектирование…"
        varchar slug UK
        text short_description
        text full_description
        varchar icon_url "SVG-иконка"
        decimal price_from "Цена от"
        decimal price_to "Цена до"
        varchar price_unit "от / за м² / за кВт"
        varchar seo_title
        text seo_description
        boolean is_published
        integer sort_order
        timestamp created_at
        timestamp updated_at
    }

    ServiceStage {
        bigint id PK
        bigint service_id FK "→ Service"
        varchar name "Расчёт, Сборка, Тестирование…"
        text description
        integer sort_order "Порядок этапа"
        varchar icon_url
        integer estimated_days "Ориентировочный срок этапа"
        timestamp created_at
    }

    %% ============================================================
    %% RELATIONSHIPS
    %% ============================================================

    %% Users
    User ||--o| UserProfile : "has profile"
    UserProfile }o--|| Company : "belongs to (B2B)"
    User ||--o{ Address : "has addresses"
    Company ||--o{ Address : "has addresses"

    %% Catalog
    Category ||--o{ Category : "parent → children"
    Category ||--o{ Product : "categorizes"
    Brand ||--o{ Series : "has series"
    Brand ||--o{ Product : "produces"
    Series ||--o{ Product : "includes"
    Product ||--o{ ProductImage : "has images"
    Product ||--o{ ProductDocument : "has documents"
    Product ||--o{ ProductCharacteristic : "has characteristics"

    %% Calculator
    CalculatorConfig ||--o{ CalculatorPreset : "has presets"
    CalculatorConfig ||--o{ CalculationResult : "has results"
    User ||--o{ CalculatorPreset : "saves presets"
    CalculatorPreset ||--o| CalculationResult : "generates"
    CalculationResult ||--o{ CalculationItem : "contains items"
    Product ||--o{ CalculationItem : "included in"

    %% Orders
    User ||--o{ Order : "places orders"
    Company ||--o{ Order : "B2B orders"
    User ||--o{ Order : "manages (manager)"
    User ||--o{ Order : "assigned (engineer)"
    CalculationResult ||--o{ Order : "converted from"
    Address ||--o{ Order : "shipping to"
    Order ||--o{ OrderItem : "contains items"
    Order ||--o{ OrderDocument : "has documents"
    Order ||--o{ OrderStatusHistory : "tracks status"
    Product ||--o{ OrderItem : "ordered in"
    Service ||--o{ OrderItem : "ordered in"
    PromoCode ||--o{ Order : "applied to"

    %% Warehouse
    Product ||--o| StockItem : "tracked in stock"
    StockItem ||--o{ StockReservation : "has reservations"
    StockItem ||--o{ StockMovement : "has movements"
    Order ||--o{ StockReservation : "reserves via"
    Order ||--o{ StockMovement : "movements from"
    User ||--o{ StockMovement : "performed by"

    %% Projects
    Project ||--o{ ProjectImage : "has images"
    Project ||--o{ ProjectDocument : "has documents"

    %% Blog
    User ||--o{ Article : "authored by"
    Article ||--o{ ArticleComment : "has comments"
    User ||--o{ ArticleComment : "writes"
    ArticleComment ||--o{ ArticleComment : "parent → replies"
    Article }o--o{ ArticleTag : "tagged with"

    %% Documents
    Order ||--o{ Invoice : "has invoices"
    Order ||--o{ Specification : "has specifications"
    Order ||--o{ Act : "has acts"
    Order ||--o{ CommercialProposal : "has proposals"
    Company ||--o{ Invoice : "issuer/receiver"
    CalculationResult ||--o{ Specification : "based on"
    CalculationResult ||--o{ CommercialProposal : "based on"

    %% Chat
    Order ||--o{ ChatRoom : "linked to order"
    ChatRoom ||--o{ ChatRoomParticipant : "has participants"
    User ||--o{ ChatRoomParticipant : "joins rooms"
    ChatRoom ||--o{ ChatMessage : "contains messages"
    User ||--o{ ChatMessage : "sends"

    %% Tenders
    User ||--o{ Tender : "manages"
    User ||--o{ Tender : "creates"
    Tender ||--o{ TenderDocument : "has documents"

    %% Substitutes
    Product ||--o{ ProductSubstitute : "has substitutes"
    Product ||--o{ ProductSubstitute : "is substitute for"

    %% Bonus
    User ||--o{ BonusTransaction : "has transactions"
    Order ||--o{ BonusTransaction : "generates bonuses"
    User ||--o{ PromoCode : "personal promo"

    %% Reviews
    User ||--o{ Review : "writes reviews"
    Product ||--o{ Review : "has reviews"
    Service ||--o{ Review : "has reviews"
    Order ||--o{ Review : "linked to order"

    %% Services
    Service ||--o{ ServiceStage : "has stages"
```

---

## Описание сущностей по модулям

### 1. Users — Пользователи и компании

#### `User` (наследует `AbstractUser`)

Основная модель пользователя. Поддерживает 5 ролей, определяющих уровень доступа.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | Первичный ключ |
| `username` | `VARCHAR(150)` UNIQUE | Уникальное имя |
| `email` | `VARCHAR(254)` UNIQUE | E-mail (используется для входа) |
| `password_hash` | `VARCHAR(128)` | Хэш пароля (PBKDF2/Argon2) |
| `role` | `ENUM('b2c','b2b','engineer','manager','admin')` | Роль пользователя |
| `is_active` | `BOOLEAN` | Активен ли аккаунт |
| `is_staff` | `BOOLEAN` | Доступ в админку Django |
| `is_verified` | `BOOLEAN` | Подтверждён ли email/телефон |
| `two_fa_enabled` | `BOOLEAN` | Включена ли 2FA |
| `phone` | `VARCHAR(20)` | Телефон (маска +7) |
| `avatar_url` | `VARCHAR(500)` | URL аватара |
| `last_login` | `TIMESTAMP` | Последний вход |
| `created_at` | `TIMESTAMP` | Дата регистрации |
| `updated_at` | `TIMESTAMP` | Дата обновления |

**Индексы:**
- `idx_user_email` — UNIQUE на `email`
- `idx_user_role` — на `role` (фильтрация по ролям)
- `idx_user_phone` — на `phone`
- `idx_user_created_at` — на `created_at` (сортировка новых)

---

#### `Company`

Юридическое лицо для B2B-клиентов. Содержит реквизиты для выставления счетов.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | Первичный ключ |
| `name` | `VARCHAR(255)` | Полное наименование |
| `inn` | `VARCHAR(12)` UNIQUE | ИНН |
| `kpp` | `VARCHAR(9)` | КПП |
| `ogrn` | `VARCHAR(15)` | ОГРН |
| `legal_address` | `VARCHAR(500)` | Юридический адрес |
| `bank_name` | `VARCHAR(255)` | Банк |
| `bank_account` | `VARCHAR(20)` | Расчётный счёт |
| `bank_bik` | `VARCHAR(9)` | БИК |
| `contact_person` | `VARCHAR(255)` | Контактное лицо |
| `contact_phone` | `VARCHAR(20)` | Контактный телефон |
| `contact_email` | `VARCHAR(254)` | Контактный email |
| `is_sro_member` | `BOOLEAN` | Членство в СРО |
| `sro_expiry` | `DATE` | Срок действия СРО |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_company_inn` — UNIQUE на `inn`
- `idx_company_name` — на `name` (поиск)

---

#### `UserProfile`

Расширенный профиль пользователя (отделён от `User` для чистой архитектуры).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `user_id` | `FK → User` ONE-TO-ONE | Связь с пользователем |
| `company_id` | `FK → Company` NULLABLE | Привязка к юрлицу (B2B) |
| `first_name` | `VARCHAR(100)` | Имя |
| `last_name` | `VARCHAR(100)` | Фамилия |
| `patronymic` | `VARCHAR(100)` | Отчество |
| `position` | `VARCHAR(255)` | Должность (B2B) |
| `bio` | `TEXT` | О себе |
| `birth_date` | `DATE` | Дата рождения |
| `telegram_username` | `VARCHAR(100)` | Telegram |
| `whatsapp_number` | `VARCHAR(20)` | WhatsApp |
| `subscribe_news` | `BOOLEAN` | Подписка на новости |
| `subscribe_promo` | `BOOLEAN` | Подписка на акции |
| `subscribe_tech` | `BOOLEAN` | Подписка на тех. новинки |
| `notification_prefs` | `JSONB` | Настройки уведомлений |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_userprofile_user` — UNIQUE на `user_id`
- `idx_userprofile_company` — на `company_id`

---

#### `Address`

Адреса пользователей и компаний (доставка, биллинг, юридический).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `user_id` | `FK → User` | Владелец адреса |
| `company_id` | `FK → Company` NULLABLE | Адрес компании |
| `type` | `ENUM('shipping','billing','legal','actual')` | Тип адреса |
| `title` | `VARCHAR(100)` | Название (Дом, Офис…) |
| `country` | `VARCHAR(100)` | Страна |
| `region` | `VARCHAR(100)` | Регион |
| `city` | `VARCHAR(100)` | Город |
| `street` | `VARCHAR(255)` | Улица |
| `building` | `VARCHAR(50)` | Дом/строение |
| `apartment` | `VARCHAR(50)` | Квартира/офис |
| `postal_code` | `VARCHAR(10)` | Почтовый индекс |
| `latitude` | `FLOAT` | Широта (PostGIS) |
| `longitude` | `FLOAT` | Долгота (PostGIS) |
| `is_default` | `BOOLEAN` | Адрес по умолчанию |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_address_user` — на `user_id`
- `idx_address_company` — на `company_id`
- `idx_address_type` — на `type`
- `idx_address_geo` — GiST на `(latitude, longitude)` для PostGIS-запросов зон покрытия

---

### 2. Catalog — Каталог продукции

#### `Category`

Иерархический справочник категорий (дерево). Используется materialized path для эффективных запросов потомков.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `parent_id` | `FK → Category` NULLABLE | Родительская категория |
| `name` | `VARCHAR(255)` | Название |
| `slug` | `VARCHAR(255)` UNIQUE | ЧПУ URL |
| `description` | `TEXT` | Описание |
| `seo_title` | `VARCHAR(255)` | Meta title |
| `seo_description` | `TEXT` | Meta description |
| `image_url` | `VARCHAR(500)` | Изображение категории |
| `sort_order` | `INTEGER` | Порядок сортировки |
| `is_published` | `BOOLEAN` | Опубликована |
| `level` | `INTEGER` | Уровень вложенности (0, 1, 2…) |
| `path` | `VARCHAR(500)` | Materialized path (`1/3/7/`) |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_category_slug` — UNIQUE на `slug`
- `idx_category_parent` — на `parent_id`
- `idx_category_path` — на `path` (поиск потомков через `LIKE '1/3/%'`)
- `idx_category_level` — на `level`

---

#### `Brand`

Справочник брендов (ABB, Schneider Electric, IEK, EKF, Legrand, Siemens, КЭАЗ).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `name` | `VARCHAR(255)` | Название бренда |
| `slug` | `VARCHAR(255)` UNIQUE | ЧПУ |
| `logo_url` | `VARCHAR(500)` | Логотип |
| `description` | `TEXT` | Описание |
| `country_origin` | `VARCHAR(100)` | Страна происхождения |
| `is_published` | `BOOLEAN` | |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_brand_slug` — UNIQUE на `slug`
- `idx_brand_name` — на `name`

---

#### `Series`

Серия продукции внутри бренда (ABB S200, Schneider iC60N и т.д.).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `brand_id` | `FK → Brand` | Бренд |
| `name` | `VARCHAR(255)` | Название серии |
| `slug` | `VARCHAR(255)` | ЧПУ |
| `description` | `TEXT` | |
| `is_published` | `BOOLEAN` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_series_brand` — на `brand_id`
- `idx_series_slug` — UNIQUE на `(brand_id, slug)`

---

#### `Product`

Центральная сущность каталога. Содержит все технические характеристики, цены, SEO-данные.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `category_id` | `FK → Category` | Категория |
| `brand_id` | `FK → Brand` | Бренд |
| `series_id` | `FK → Series` NULLABLE | Серия |
| `article` | `VARCHAR(100)` UNIQUE | Артикул / SKU |
| `name` | `VARCHAR(500)` | Наименование |
| `slug` | `VARCHAR(500)` UNIQUE | ЧПУ URL |
| `short_description` | `TEXT` | Краткое описание |
| `full_description` | `TEXT` | Полное описание (Rich) |
| `price` | `NUMERIC(12,2)` | Текущая цена |
| `old_price` | `NUMERIC(12,2)` NULLABLE | Старая цена (акция) |
| `purchase_price` | `NUMERIC(12,2)` | Цена закупки |
| `currency` | `VARCHAR(3)` DEFAULT `'RUB'` | Валюта |
| `unit` | `VARCHAR(20)` | Единица измерения (шт, м, кг) |
| `weight_kg` | `NUMERIC(8,3)` | Вес, кг |
| `length_mm` | `NUMERIC(8,1)` | Длина, мм |
| `width_mm` | `NUMERIC(8,1)` | Ширина, мм |
| `height_mm` | `NUMERIC(8,1)` | Высота, мм |
| `ip_rating` | `VARCHAR(10)` | Степень защиты IP |
| `nominal_current` | `VARCHAR(50)` | Номинальный ток |
| `nominal_voltage` | `VARCHAR(50)` | Номинальное напряжение |
| `warranty_months` | `INTEGER` | Гарантия, месяцев |
| `is_published` | `BOOLEAN` | |
| `is_popular` | `BOOLEAN` | Популярный товар |
| `is_novelty` | `BOOLEAN` | Новинка |
| `is_sale` | `BOOLEAN` | Акция/распродажа |
| `is_3d_available` | `BOOLEAN` | Есть 3D-модель |
| `model_3d_url` | `VARCHAR(500)` | URL 3D-модели |
| `extra_specs` | `JSONB` | Дополнительные характеристики |
| `stock_status` | `SMALLINT` | 0=out_of_stock, 1=in_stock, 2=on_order |
| `views_count` | `INTEGER` DEFAULT 0 | Счётчик просмотров |
| `rating_avg` | `FLOAT` DEFAULT 0 | Средний рейтинг |
| `reviews_count` | `INTEGER` DEFAULT 0 | Кол-во отзывов |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_product_article` — UNIQUE на `article`
- `idx_product_slug` — UNIQUE на `slug`
- `idx_product_category` — на `category_id`
- `idx_product_brand` — на `brand_id`
- `idx_product_series` — на `series_id`
- `idx_product_price` — на `price` (фильтр/сортировка)
- `idx_product_stock_status` — на `stock_status`
- `idx_product_published` — на `is_published`
- `idx_product_extra_specs` — GIN на `extra_specs` (поиск по JSONB)
- `idx_product_search` — полнотекстовый GIN на `name` + `article` + `short_description` (tsvector)

---

#### `ProductImage`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `product_id` | `FK → Product` | Товар |
| `image_url` | `VARCHAR(500)` | URL изображения |
| `alt_text` | `VARCHAR(255)` | Alt-текст (SEO) |
| `sort_order` | `INTEGER` | Порядок |
| `is_primary` | `BOOLEAN` | Основное фото |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_productimage_product` — на `product_id`

---

#### `ProductDocument`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `product_id` | `FK → Product` | Товар |
| `title` | `VARCHAR(255)` | Название документа |
| `doc_type` | `ENUM('passport','certificate','manual','schema','other')` | Тип |
| `file_url` | `VARCHAR(500)` | URL файла |
| `file_type` | `VARCHAR(10)` | PDF / DWG / XLSX |
| `file_size_bytes` | `BIGINT` | Размер файла |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_productdocument_product` — на `product_id`

---

#### `ProductCharacteristic`

Денормализованные характеристики товара для быстрого фильтра и отображения в карточке.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `product_id` | `FK → Product` | Товар |
| `name` | `VARCHAR(255)` | Название характеристики |
| `value` | `VARCHAR(255)` | Значение |
| `unit` | `VARCHAR(20)` | Единица измерения |
| `group_name` | `VARCHAR(100)` | Группа (Электрические, Габариты…) |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_productchar_product` — на `product_id`
- `idx_productchar_name_value` — на `(name, value)` для фильтрации

---

### 3. Calculator — Инженерный калькулятор

#### `CalculatorConfig`

Конфигурация калькулятора для каждого типа изделия (ЩУ, АВР, ЩР и т.д.).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `name` | `VARCHAR(255)` | Название (Шкаф управления, АВР…) |
| `slug` | `VARCHAR(255)` UNIQUE | ЧПУ |
| `description` | `TEXT` | Описание |
| `available_params` | `JSONB` | Схема доступных параметров (валидация на фронте) |
| `pricing_rules` | `JSONB` | Правила расчёта стоимости |
| `is_active` | `BOOLEAN` | Активна |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:** `idx_calccfg_slug` — UNIQUE на `slug`

---

#### `CalculatorPreset`

Сохранённый пресет расчётов пользователя (для возврата к расчёту).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `user_id` | `FK → User` NULLABLE | Пользователь (null для гостей) |
| `config_id` | `FK → CalculatorConfig` | Конфигурация |
| `name` | `VARCHAR(255)` | Название пресета |
| `params` | `JSONB` | Введённые параметры |
| `total_price` | `NUMERIC(12,2)` | Итоговая цена |
| `is_shared` | `BOOLEAN` | Публичный пресет |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_calcpreset_user` — на `user_id`
- `idx_calcpreset_config` — на `config_id`

---

#### `CalculationResult`

Результат расчёта калькулятора (создаётся при каждом расчёте).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `preset_id` | `FK → CalculatorPreset` NULLABLE | Источник-пресет |
| `user_id` | `FK → User` NULLABLE | Пользователь |
| `config_id` | `FK → CalculatorConfig` | Конфигурация |
| `session_id` | `VARCHAR(100)` | ID сессии для гостей |
| `input_params` | `JSONB` | Полные входные параметры |
| `total_price` | `NUMERIC(12,2)` | Итоговая цена |
| `assembly_coefficient` | `NUMERIC(5,2)` | Коэффициент сборки |
| `urgency_coefficient` | `NUMERIC(5,2)` | Коэффициент срочности |
| `delivery_price` | `NUMERIC(12,2)` | Стоимость доставки |
| `weight_total_kg` | `NUMERIC(10,3)` | Общий вес |
| `dimensions` | `VARCHAR(100)` | ВхШхГ |
| `estimated_days` | `INTEGER` | Срок изготовления, раб. дни |
| `status` | `ENUM('draft','calculated','converted_to_order')` | Статус |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_calcrez_user` — на `user_id`
- `idx_calcrez_session` — на `session_id`
- `idx_calcrez_status` — на `status`

---

#### `CalculationItem`

Позиция спецификации в результате расчёта.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `result_id` | `FK → CalculationResult` | Результат расчёта |
| `product_id` | `FK → Product` NULLABLE | Товар (если определён) |
| `article` | `VARCHAR(100)` | Артикул (если нет product_id) |
| `name` | `VARCHAR(500)` | Наименование |
| `quantity` | `INTEGER` | Количество |
| `unit_price` | `NUMERIC(12,2)` | Цена за единицу |
| `total_price` | `NUMERIC(12,2)` | Сумма |
| `is_manual` | `BOOLEAN` | Ручное добавление |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_calcitem_result` — на `result_id`

---

### 4. Orders — Заказы

#### `Order`

Центральная сущность бизнес-логики. 10 статусов жизненного цикла.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `order_number` | `VARCHAR(50)` UNIQUE | Номер (ORM-2026-0001) |
| `user_id` | `FK → User` | Клиент |
| `company_id` | `FK → Company` NULLABLE | Юрлицо-покупатель (B2B) |
| `manager_id` | `FK → User` NULLABLE | Закреплённый менеджер |
| `engineer_id` | `FK → User` NULLABLE | Закреплённый инженер |
| `calculation_id` | `FK → CalculationResult` NULLABLE | Источник из калькулятора |
| `shipping_address_id` | `FK → Address` | Адрес доставки |
| `order_type` | `ENUM('product','service','combined')` | Тип заказа |
| `status` | `ENUM(10 значений)` | Текущий статус (см. ниже) |
| `subtotal` | `NUMERIC(12,2)` | Сумма позиций |
| `discount_amount` | `NUMERIC(12,2)` | Скидка |
| `bonus_applied` | `NUMERIC(12,2)` | Списано бонусов |
| `delivery_cost` | `NUMERIC(12,2)` | Доставка |
| `total_amount` | `NUMERIC(12,2)` | Итого |
| `paid_amount` | `NUMERIC(12,2)` | Оплачено |
| `currency` | `VARCHAR(3)` DEFAULT `'RUB'` | |
| `client_comment` | `TEXT` | Комментарий клиента |
| `internal_note` | `TEXT` | Заметка менеджера (не видна клиенту) |
| `planned_ship_date` | `DATE` | Плановая отгрузка |
| `actual_ship_date` | `DATE` NULLABLE | Фактическая отгрузка |
| `is_urgent` | `BOOLEAN` | Срочный (+20%) |
| `is_cancelled` | `BOOLEAN` | Отменён |
| `cancellation_reason` | `VARCHAR(500)` | Причина отмены |
| `promo_code_id` | `FK → PromoCode` NULLABLE | Промокод |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_order_number` — UNIQUE на `order_number`
- `idx_order_user` — на `user_id`
- `idx_order_company` — на `company_id`
- `idx_order_manager` — на `manager_id`
- `idx_order_engineer` — на `engineer_id`
- `idx_order_status` — на `status` (Kanban-фильтрация)
- `idx_order_created` — на `created_at`
- `idx_order_planned_ship` — на `planned_ship_date`

---

#### `OrderItem`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `order_id` | `FK → Order` | Заказ |
| `product_id` | `FK → Product` NULLABLE | Товар |
| `service_id` | `FK → Service` NULLABLE | Услуга |
| `article` | `VARCHAR(100)` | Артикул |
| `name` | `VARCHAR(500)` | Наименование |
| `quantity` | `INTEGER` | Количество |
| `unit_price` | `NUMERIC(12,2)` | Цена за ед. |
| `total_price` | `NUMERIC(12,2)` | Сумма |
| `specs` | `JSONB` | Доп. параметры (номинал, IP…) |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_orderitem_order` — на `order_id`

---

#### `OrderDocument`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `order_id` | `FK → Order` | Заказ |
| `doc_type` | `ENUM('specification','invoice','act','commercial_proposal','waybill')` | Тип |
| `file_url` | `VARCHAR(500)` | URL файла |
| `file_name` | `VARCHAR(255)` | Имя файла |
| `file_size_bytes` | `BIGINT` | Размер |
| `is_signed_ecp` | `BOOLEAN` | Подписан ЭЦП |
| `ecp_signature_hash` | `VARCHAR(255)` | Хэш подписи |
| `uploaded_by_id` | `FK → User` | Загрузивший |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_orderdoc_order` — на `order_id`
- `idx_orderdoc_type` — на `doc_type`

---

#### `OrderStatusHistory`

Аудит всех изменений статуса заказа.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `order_id` | `FK → Order` | Заказ |
| `from_status` | `ENUM` | Предыдущий статус |
| `to_status` | `ENUM` | Новый статус |
| `changed_by_id` | `FK → User` | Кто изменил |
| `comment` | `TEXT` | Комментарий |
| `changed_at` | `TIMESTAMP` | Когда |

**Индексы:**
- `idx_orderhist_order` — на `order_id`
- `idx_orderhist_changed_at` — на `changed_at`

---

### 5. Warehouse — Склад и резервирование

#### `StockItem`

Остатки товара на складе. `quantity_available = quantity_total - quantity_reserved`.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `product_id` | `FK → Product` ONE-TO-ONE | Товар |
| `quantity_total` | `INTEGER` | Общий остаток |
| `quantity_reserved` | `INTEGER` | Зарезервировано |
| `quantity_available` | `INTEGER` GENERATED | Доступно (total − reserved) |
| `critical_threshold` | `INTEGER` DEFAULT 5 | Критический минимум |
| `purchase_price` | `NUMERIC(12,2)` | Актуальная цена закупки |
| `warehouse_location` | `VARCHAR(100)` | Ячейка на складе |
| `is_tracked` | `BOOLEAN` DEFAULT TRUE | Ведётся ли учёт |
| `last_restocked` | `TIMESTAMP` | Последнее поступление |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_stockitem_product` — UNIQUE на `product_id`
- `idx_stockitem_available` — на `quantity_available` (фильтр «в наличии»)
- `idx_stockitem_critical` — частичный индекс: `WHERE quantity_available <= critical_threshold`

---

#### `StockReservation`

Резерв товара (30 минут для корзины, постоянный при оформлении заказа).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `stock_item_id` | `FK → StockItem` | Позиция на складе |
| `order_id` | `FK → Order` NULLABLE | Заказ (при оформлении) |
| `user_id` | `FK → User` | Пользователь (для корзины) |
| `quantity` | `INTEGER` | Зарезервировано шт. |
| `status` | `ENUM('active','confirmed','expired','cancelled')` | Статус резерва |
| `reserved_at` | `TIMESTAMP` | Время резервирования |
| `expires_at` | `TIMESTAMP` | Срок истечения (30 мин) |
| `confirmed_at` | `TIMESTAMP` NULLABLE | Подтверждён (при заказе) |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_stockres_stock` — на `stock_item_id`
- `idx_stockres_order` — на `order_id`
- `idx_stockres_user` — на `user_id`
- `idx_stockres_expires` — на `expires_at` WHERE `status = 'active'` (для авто-снятия)

---

#### `StockMovement`

История всех движений: приход, расход, возврат, корректировка, резервирование.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `stock_item_id` | `FK → StockItem` | Позиция |
| `movement_type` | `ENUM('incoming','outgoing','return','adjustment','reservation')` | Тип движения |
| `quantity` | `INTEGER` | Кол-во (+ приход, − расход) |
| `document_ref` | `VARCHAR(100)` | Номер документа |
| `order_id` | `FK → Order` NULLABLE | Связь с заказом |
| `performed_by_id` | `FK → User` | Кто выполнил |
| `note` | `TEXT` | Комментарий |
| `moved_at` | `TIMESTAMP` | Дата операции |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_stockmov_stock` — на `stock_item_id`
- `idx_stockmov_type` — на `movement_type`
- `idx_stockmov_order` — на `order_id`
- `idx_stockmov_moved_at` — на `moved_at`

---

### 6. Projects — Проекты-кейсы

#### `Project`

Реализованный проект (кейс) для портфолио.

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `title` | `VARCHAR(500)` | Название проекта |
| `slug` | `VARCHAR(500)` UNIQUE | ЧПУ |
| `short_description` | `TEXT` | Краткое описание |
| `full_description` | `TEXT` | Полное описание |
| `task_description` | `TEXT` | Задача заказчика |
| `solution_description` | `TEXT` | Решение |
| `result_description` | `TEXT` | Результат |
| `client_name` | `VARCHAR(255)` | Заказчик |
| `industry` | `VARCHAR(255)` | Отрасль |
| `object_type` | `ENUM('residential','commercial','industrial','private','social')` | Тип объекта |
| `power_kw` | `NUMERIC(10,2)` | Мощность, кВт |
| `region` | `VARCHAR(255)` | Регион |
| `year_completed` | `INTEGER` | Год реализации |
| `budget` | `NUMERIC(14,2)` NULLABLE | Бюджет |
| `show_budget` | `BOOLEAN` | Показывать бюджет |
| `duration_text` | `VARCHAR(255)` | Сроки |
| `is_published` | `BOOLEAN` | |
| `sort_order` | `INTEGER` | |
| `views_count` | `INTEGER` DEFAULT 0 | |
| `rating_avg` | `FLOAT` DEFAULT 0 | |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_project_slug` — UNIQUE на `slug`
- `idx_project_object_type` — на `object_type`
- `idx_project_year` — на `year_completed`
- `idx_project_published` — на `is_published`
- `idx_project_search` — полнотекстовый GIN на `title` + `short_description` + `client_name`

---

#### `ProjectImage`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `project_id` | `FK → Project` | Проект |
| `image_url` | `VARCHAR(500)` | URL изображения |
| `alt_text` | `VARCHAR(255)` | Alt-текст |
| `section` | `ENUM('gallery','schema','process')` | Раздел |
| `sort_order` | `INTEGER` | |
| `is_primary` | `BOOLEAN` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_projectimage_project` — на `project_id`

---

#### `ProjectDocument`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `project_id` | `FK → Project` | Проект |
| `title` | `VARCHAR(255)` | Название |
| `doc_type` | `ENUM('schema','act','report','certificate','other')` | Тип |
| `file_url` | `VARCHAR(500)` | URL |
| `file_type` | `VARCHAR(10)` | PDF / DWG |
| `file_size_bytes` | `BIGINT` | Размер |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_projectdoc_project` — на `project_id`

---

### 7. Blog — Инженерный блог

#### `Article`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `title` | `VARCHAR(500)` | Заголовок |
| `slug` | `VARCHAR(500)` UNIQUE | ЧПУ |
| `excerpt` | `TEXT` | Краткий анонс |
| `content` | `TEXT` | Полный текст (Rich/HTML) |
| `author_id` | `FK → User` | Автор (инженер) |
| `category_id` | `FK → Category` NULLABLE | Категория блога |
| `cover_image_url` | `VARCHAR(500)` | Обложка |
| `content_type` | `ENUM('instruction','review','news','video','case')` | Тип контента |
| `is_published` | `BOOLEAN` | |
| `comments_enabled` | `BOOLEAN` DEFAULT TRUE | |
| `views_count` | `INTEGER` DEFAULT 0 | |
| `likes_count` | `INTEGER` DEFAULT 0 | |
| `dislikes_count` | `INTEGER` DEFAULT 0 | |
| `seo_title` | `VARCHAR(255)` | |
| `seo_description` | `TEXT` | |
| `published_at` | `TIMESTAMP` NULLABLE | Дата публикации |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_article_slug` — UNIQUE на `slug`
- `idx_article_author` — на `author_id`
- `idx_article_published_at` — на `published_at`
- `idx_article_content_type` — на `content_type`
- `idx_article_search` — полнотекстовый GIN на `title` + `content`

---

#### `ArticleComment`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `article_id` | `FK → Article` | Статья |
| `user_id` | `FK → User` | Автор комментария |
| `parent_id` | `FK → ArticleComment` NULLABLE | Родительский (для ответов) |
| `content` | `TEXT` | Текст |
| `is_approved` | `BOOLEAN` DEFAULT FALSE | Премодерация |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_artcomment_article` — на `article_id`
- `idx_artcomment_parent` — на `parent_id`
- `idx_artcomment_approved` — частичный: `WHERE is_approved = TRUE`

---

#### `ArticleTag`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `name` | `VARCHAR(100)` | Название тега |
| `slug` | `VARCHAR(100)` UNIQUE | ЧПУ |
| `created_at` | `TIMESTAMP` | |

**M2M-связь** `Article ↔ ArticleTag` через промежуточную таблицу `ArticleTagThrough`:

| Поле | Тип |
|------|-----|
| `id` | `BigAutoField` PK |
| `article_id` | `FK → Article` |
| `tag_id` | `FK → ArticleTag` |

**Индексы:** UNIQUE на `(article_id, tag_id)`

---

### 8. Documents — Финансовые документы

#### `Invoice` (Счёт на оплату)

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `invoice_number` | `VARCHAR(50)` UNIQUE | Номер счёта |
| `order_id` | `FK → Order` | Заказ |
| `company_id` | `FK → Company` | Наша компания |
| `client_company_id` | `FK → Company` | Компания-покупатель |
| `amount` | `NUMERIC(14,2)` | Сумма |
| `nds_amount` | `NUMERIC(14,2)` | НДС |
| `status` | `ENUM('draft','sent','paid','overdue','cancelled')` | Статус |
| `due_date` | `DATE` | Срок оплаты |
| `paid_date` | `DATE` NULLABLE | Дата оплаты |
| `payment_url` | `VARCHAR(500)` | Ссылка на оплату |
| `is_signed_ecp` | `BOOLEAN` | Подписан ЭЦП |
| `file_url` | `VARCHAR(500)` | PDF |
| `created_by_id` | `FK → User` | Создал |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_invoice_number` — UNIQUE на `invoice_number`
- `idx_invoice_order` — на `order_id`
- `idx_invoice_status` — на `status`
- `idx_invoice_due_date` — на `due_date` (просроченные)

---

#### `Specification` (Спецификация)

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `spec_number` | `VARCHAR(50)` UNIQUE | Номер |
| `order_id` | `FK → Order` | Заказ |
| `calculation_id` | `FK → CalculationResult` NULLABLE | Из калькулятора |
| `description` | `TEXT` | |
| `items` | `JSONB` | Состав (позиции) |
| `total_amount` | `NUMERIC(14,2)` | Сумма |
| `format_type` | `ENUM('pdf','excel')` | Формат |
| `file_url` | `VARCHAR(500)` | URL файла |
| `is_signed_ecp` | `BOOLEAN` | |
| `created_by_id` | `FK → User` | |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:** `idx_spec_order` — на `order_id`, `idx_spec_number` — UNIQUE на `spec_number`

---

#### `Act` (Акт выполненных работ)

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `act_number` | `VARCHAR(50)` UNIQUE | Номер акта |
| `order_id` | `FK → Order` | Заказ |
| `description` | `TEXT` | Описание работ |
| `amount` | `NUMERIC(14,2)` | Сумма |
| `work_start_date` | `DATE` | Начало работ |
| `work_end_date` | `DATE` | Окончание |
| `status` | `ENUM('draft','sent','signed','rejected')` | Статус |
| `is_signed_ecp` | `BOOLEAN` | |
| `client_signature_hash` | `VARCHAR(255)` | Хэш ЭЦП клиента |
| `contractor_signature_hash` | `VARCHAR(255)` | Хэш ЭЦП исполнителя |
| `file_url` | `VARCHAR(500)` | |
| `created_by_id` | `FK → User` | |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:** `idx_act_order` — на `order_id`, `idx_act_number` — UNIQUE на `act_number`

---

#### `CommercialProposal` (Коммерческое предложение)

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `cp_number` | `VARCHAR(50)` UNIQUE | Номер КП |
| `order_id` | `FK → Order` NULLABLE | Связь с заказом |
| `user_id` | `FK → User` | Клиент-получатель |
| `company_id` | `FK → Company` NULLABLE | Компания клиента |
| `calculation_id` | `FK → CalculationResult` NULLABLE | Из калькулятора |
| `description` | `TEXT` | |
| `items` | `JSONB` | Позиции КП |
| `total_amount` | `NUMERIC(14,2)` | Сумма |
| `valid_until` | `DATE` | Действительно до |
| `template_type` | `ENUM('b2b','b2c','b2g','tender')` | Шаблон |
| `status` | `ENUM('draft','sent','viewed','accepted','rejected','expired')` | Статус |
| `file_url` | `VARCHAR(500)` | PDF |
| `is_sent_email` | `BOOLEAN` | Отправлено |
| `created_by_id` | `FK → User` | Менеджер |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_cp_number` — UNIQUE на `cp_number`
- `idx_cp_order` — на `order_id`
- `idx_cp_user` — на `user_id`
- `idx_cp_status` — на `status`
- `idx_cp_valid_until` — на `valid_until`

---

### 9. Chat — Чат и поддержка

#### `ChatRoom`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `room_type` | `ENUM('support','order','engineer','general')` | Тип чата |
| `order_id` | `FK → Order` NULLABLE | Привязка к заказу |
| `title` | `VARCHAR(255)` | Название |
| `is_active` | `BOOLEAN` | |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_chatroom_order` — на `order_id`
- `idx_chatroom_type` — на `room_type`

---

#### `ChatRoomParticipant`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `room_id` | `FK → ChatRoom` | Комната |
| `user_id` | `FK → User` | Участник |
| `role` | `ENUM('client','engineer','manager','support','bot')` | Роль в чате |
| `joined_at` | `TIMESTAMP` | |

**Индексы:** UNIQUE на `(room_id, user_id)`, `idx_chatpart_user` — на `user_id`

---

#### `ChatMessage`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `room_id` | `FK → ChatRoom` | Комната |
| `sender_id` | `FK → User` | Отправитель |
| `content` | `TEXT` | Текст сообщения |
| `file_url` | `VARCHAR(500)` NULLABLE | Прикреплённый файл (макс 50 МБ) |
| `file_name` | `VARCHAR(255)` | Имя файла |
| `file_size_bytes` | `BIGINT` | Размер |
| `message_type` | `ENUM('text','image','file','system')` | Тип |
| `is_read` | `BOOLEAN` DEFAULT FALSE | Прочитано |
| `read_at` | `TIMESTAMP` NULLABLE | Когда прочитано |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_chatmsg_room` — на `room_id`
- `idx_chatmsg_sender` — на `sender_id`
- `idx_chatmsg_created` — на `created_at` (сортировка в чате)
- `idx_chatmsg_unread` — частичный: `WHERE is_read = FALSE`

---

### 10. Tenders — Тендерный отдел (B2G)

#### `Tender`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `title` | `VARCHAR(500)` | Название тендера |
| `tender_number` | `VARCHAR(100)` | Номер на площадке |
| `description` | `TEXT` | Описание закупки |
| `law_type` | `ENUM('44fz','223fz','commercial')` | Тип закона |
| `platform` | `VARCHAR(255)` | Площадка (SberB2B, РТС…) |
| `platform_url` | `VARCHAR(500)` | Ссылка |
| `initial_price` | `NUMERIC(14,2)` | Начальная цена |
| `our_price` | `NUMERIC(14,2)` | Наша цена |
| `application_deadline` | `DATE` | Дедлайн подачи |
| `execution_deadline` | `DATE` | Дедлайн исполнения |
| `status` | `ENUM('draft','preparing','submitted','won','lost','cancelled')` | Статус |
| `customer_name` | `VARCHAR(255)` | Заказчик |
| `customer_inn` | `VARCHAR(12)` | ИНН заказчика |
| `region` | `VARCHAR(255)` | Регион |
| `requirements` | `JSONB` | Требования |
| `assigned_to_id` | `FK → User` | Ответственный |
| `created_by_id` | `FK → User` | Создал |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_tender_status` — на `status`
- `idx_tender_deadline` — на `application_deadline`
- `idx_tender_assigned` — на `assigned_to_id`
- `idx_tender_law_type` — на `law_type`

---

#### `TenderDocument`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `tender_id` | `FK → Tender` | Тендер |
| `title` | `VARCHAR(255)` | Название |
| `doc_type` | `ENUM('documentation','application','protocol','contract','other')` | Тип |
| `file_url` | `VARCHAR(500)` | URL |
| `file_name` | `VARCHAR(255)` | Имя |
| `file_size_bytes` | `BIGINT` | Размер |
| `uploaded_by_id` | `FK → User` | Загрузивший |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_tenderdoc_tender` — на `tender_id`

---

### 11. Substitutes — Аналоги товаров

#### `ProductSubstitute`

Cross-reference таблица аналогов (Smart Substitute).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `product_id` | `FK → Product` | Основной товар |
| `substitute_id` | `FK → Product` | Товар-аналог |
| `reason` | `TEXT` | Причина замены |
| `price_diff_percent` | `NUMERIC(6,2)` | Разница в цене, % |
| `is_exact_match` | `BOOLEAN` | Полная совместимость |
| `is_recommended` | `BOOLEAN` | Рекомендованная замена |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_prodsub_product` — на `product_id`
- `idx_prodsub_substitute` — на `substitute_id`
- `idx_prodsub_unique` — UNIQUE на `(product_id, substitute_id)`
- `idx_prodsub_recommended` — частичный: `WHERE is_recommended = TRUE`

---

### 12. Bonus — Бонусная программа

#### `BonusTransaction`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `user_id` | `FK → User` | Пользователь |
| `order_id` | `FK → Order` NULLABLE | Заказ |
| `tx_type` | `ENUM('accrual','writeoff','expiry','admin_adjust')` | Тип операции |
| `amount` | `INTEGER` | +начисление / −списание |
| `balance_after` | `INTEGER` | Баланс после операции |
| `description` | `TEXT` | Описание |
| `expiry_date` | `DATE` | Дата сгорания (12 мес.) |
| `created_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_bonustx_user` — на `user_id`
- `idx_bonustx_order` — на `order_id`
- `idx_bonustx_expiry` — на `expiry_date` (для авто-сгорания)
- `idx_bonustx_type` — на `tx_type`

---

#### `PromoCode`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `code` | `VARCHAR(50)` UNIQUE | Промокод |
| `discount_type` | `ENUM('percent','fixed','bonus_multiplier')` | Тип скидки |
| `discount_value` | `NUMERIC(10,2)` | Значение |
| `max_uses` | `INTEGER` DEFAULT 0 | Макс. активаций (0=∞) |
| `current_uses` | `INTEGER` DEFAULT 0 | Использовано |
| `valid_from` | `DATE` | Начало действия |
| `valid_until` | `DATE` | Окончание |
| `user_id` | `FK → User` NULLABLE | Персональный (null=общий) |
| `scope` | `ENUM('all','category','product','order_type')` | Область действия |
| `scope_value` | `VARCHAR(100)` | ID категории/товара |
| `is_active` | `BOOLEAN` | |
| `created_by_id` | `FK → User` | Создал (менеджер) |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_promo_code` — UNIQUE на `code`
- `idx_promo_user` — на `user_id`
- `idx_promo_active` — частичный: `WHERE is_active = TRUE AND valid_until >= CURRENT_DATE`

---

### 13. Reviews — Отзывы

#### `Review`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `product_id` | `FK → Product` NULLABLE | Товар |
| `service_id` | `FK → Service` NULLABLE | Услуга |
| `order_id` | `FK → Order` NULLABLE | Заказ |
| `user_id` | `FK → User` | Автор |
| `rating` | `SMALLINT` CHECK (1-5) | Рейтинг |
| `title` | `VARCHAR(255)` | Заголовок |
| `content` | `TEXT` | Текст отзыва |
| `video_url` | `VARCHAR(500)` NULLABLE | YouTube-ссылка |
| `is_approved` | `BOOLEAN` DEFAULT FALSE | Модерация |
| `is_published` | `BOOLEAN` DEFAULT FALSE | |
| `manager_reply` | `TEXT` NULLABLE | Ответ менеджера |
| `reply_at` | `TIMESTAMP` NULLABLE | Дата ответа |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_review_product` — на `product_id`
- `idx_review_service` — на `service_id`
- `idx_review_user` — на `user_id`
- `idx_review_order` — на `order_id`
- `idx_review_approved` — частичный: `WHERE is_approved = TRUE AND is_published = TRUE`
- `idx_review_rating` — на `rating`

---

### 14. Services — Услуги

#### `Service`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `name` | `VARCHAR(255)` | Название (Электромонтаж, Проектирование…) |
| `slug` | `VARCHAR(255)` UNIQUE | ЧПУ |
| `short_description` | `TEXT` | Краткое описание |
| `full_description` | `TEXT` | Полное (Rich) |
| `icon_url` | `VARCHAR(500)` | SVG-иконка |
| `price_from` | `NUMERIC(12,2)` | Цена от |
| `price_to` | `NUMERIC(12,2)` NULLABLE | Цена до |
| `price_unit` | `VARCHAR(50)` | «от» / «за м²» / «за кВт» |
| `seo_title` | `VARCHAR(255)` | |
| `seo_description` | `TEXT` | |
| `is_published` | `BOOLEAN` | |
| `sort_order` | `INTEGER` | |
| `created_at` | `TIMESTAMP` | |
| `updated_at` | `TIMESTAMP` | |

**Индексы:**
- `idx_service_slug` — UNIQUE на `slug`
- `idx_service_published` — на `is_published`

---

#### `ServiceStage`

Этапы выполнения услуги (таймлайн).

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `BigAutoField` PK | |
| `service_id` | `FK → Service` | Услуга |
| `name` | `VARCHAR(255)` | Название этапа |
| `description` | `TEXT` | Описание |
| `sort_order` | `INTEGER` | Порядок |
| `icon_url` | `VARCHAR(500)` | Иконка |
| `estimated_days` | `INTEGER` | Ориентировочный срок |
| `created_at` | `TIMESTAMP` | |

**Индексы:** `idx_svcstage_service` — на `service_id`

---

## Статусная модель заказа

```
┌──────────┐    ┌──────────┐    ┌──────────────┐    ┌──────────────┐
│  DRAFT   │───▶│  SENT    │───▶│  DESIGNING   │───▶│  ASSEMBLY    │
│ Черновик │    │Отправлен │    │Проектирование│    │  Сборка      │
└──────────┘    └──────────┘    └──────────────┘    └──────────────┘
                                                             │
       ┌─────────────────────────────────────────────────────┘
       ▼
┌──────────────┐    ┌──────────┐    ┌───────────┐    ┌──────────┐
│  TESTING     │───▶│  READY   │───▶│ SHIPPING  │───▶│ DELIVERY │
│ Тестирование │    │  Готов   │    │ Отгрузка  │    │ Доставка │
│ ОТК          │    │ к отгрузке│   │           │    │          │
└──────────────┘    └──────────┘    └───────────┘    └──────────┘
                                                          │
       ┌──────────────────────────────────────────────────┘
       ▼
┌──────────────┐    ┌──────────┐
│  COMPLETED   │───▶│  CLOSED  │
│  Выполнен    │    │  Закрыт  │
└──────────────┘    └──────────┘
```

**Значения ENUM для `Order.status`:**

| Значение | Отображение | Описание |
|----------|-------------|----------|
| `draft` | Черновик | Заказ создан, не отправлен |
| `sent` | Отправлен на расчёт | Клиент отправил заявку |
| `designing` | Идёт проектирование | Согласование схем с клиентом |
| `assembly` | Сборка начата | Производство в цеху |
| `testing` | Тестирование ОТК | Контроль качества |
| `ready` | Готов к отгрузке | Сборка завершена, ожидает отправки |
| `shipping` | Отгрузка | Передан в логистику |
| `delivery` | Доставка | В пути к клиенту |
| `completed` | Выполнен | Доставлен, клиент подтвердил |
| `closed` | Закрыт | Все документы подписаны, архив |

**Ограничения:**
- Отмена заказа возможна только при статусе ≤ `designing`
- Прогресс-бар отображает даты перехода по каждому этапу из `OrderStatusHistory`

---

## Индексы и производительность

### Полнотекстовый поиск (PostgreSQL tsvector)

Для поиска по каталогу и блогу создаются GIN-индексы на tsvector:

```sql
-- Продукты: поиск по названию + артикулу + описанию
CREATE INDEX idx_product_search ON product
USING GIN (to_tsvector('russian', name || ' ' || article || ' ' || short_description));

-- Статьи блога
CREATE INDEX idx_article_search ON article
USING GIN (to_tsvector('russian', title || ' ' || content));

-- Проекты
CREATE INDEX idx_project_search ON project
USING GIN (to_tsvector('russian', title || ' ' || short_description || ' ' || client_name));
```

### Частичные индексы (Partial Indexes)

```sql
-- Критические остатки на складе
CREATE INDEX idx_stock_critical ON stock_item (product_id)
WHERE quantity_available <= critical_threshold;

-- Активные резервы (для авто-снятия по таймеру)
CREATE INDEX idx_stockres_active_expires ON stock_reservation (expires_at)
WHERE status = 'active';

-- Активные промокоды
CREATE INDEX idx_promo_active ON promo_code (code)
WHERE is_active = TRUE AND valid_until >= CURRENT_DATE;

-- Одобрённые отзывы
CREATE INDEX idx_review_approved ON review (product_id, rating)
WHERE is_approved = TRUE AND is_published = TRUE;
```

### PostGIS (гео-данные)

```sql
-- Для определения зоны покрытия и расчёта выезда инженера
ALTER TABLE address ADD COLUMN geo_point GEOMETRY(Point, 4326);
CREATE INDEX idx_address_geo ON address USING GIST (geo_point);
```

### JSONB-индексы

```sql
-- Поиск по доп. характеристикам товаров
CREATE INDEX idx_product_extra ON product USING GIN (extra_specs jsonb_path_ops);

-- Параметры калькулятора
CREATE INDEX idx_calcrez_params ON calculation_result USING GIN (input_params jsonb_path_ops);
```

---

## Примечания по реализации в Django

### Общие рекомендации

1. **Все модели** наследуют абстрактный базовый класс `TimeStampedModel` с полями `created_at` и `updated_at` (auto_now_add / auto_now).

2. **Первичные ключи** — `BigAutoField` (настраивается глобально в `DEFAULT_AUTO_FIELD`).

3. **Мягкое удаление** (soft delete) — рекомендуется для `User`, `Product`, `Order` через абстрактный `SoftDeleteModel` с полем `is_deleted` и `deleted_at`.

4. **JSONB-поля** — использовать `django.contrib.postgres.fields.JSONField` (в Django 4.x — встроенный `models.JSONField`).

5. **ENUM-поля** — реализуются через `models.TextChoices` или `models.IntegerChoices`.

6. **Денормализация** — поля `rating_avg`, `reviews_count`, `views_count`, `stock_status` денормализованы для производительности. Обновляются через сигналы Django или Celery-задачи.

7. **Мультитенантность** — `Company` используется как фильтр для B2B-данных. Персональные цены хранятся в отдельной таблице `CompanyProductPrice` (опционально, не включена в основную схему).

8. **Транзакции** — критические операции (создание заказа + резервирование склада + списание бонусов) выполняются в атомарной транзакции (`transaction.atomic`).

9. **Миграции** — для ENUM-типов PostgreSQL использовать `django.contrib.postgres.fields.ArrayField` или нативные SQL-команды в `RunSQL`.

10. **Безопасность** — персональные данные (телефон, email, адрес) шифруются на уровне приложения (AES-256) с ключом из переменных окружения.

### Связи между модулями

```
Users ←→ Orders (клиент, менеджер, инженер)
Users ←→ Company (B2B привязка)
Catalog ←→ Orders (товары в заказе)
Catalog ←→ Calculator (товары в расчёте)
Catalog ←→ Warehouse (остатки товаров)
Catalog ←→ Substitutes (аналоги)
Orders ←→ Warehouse (резервирование при заказе)
Orders ←→ Documents (счета, акты, КП)
Orders ←→ Chat (привязка чата к заказу)
Orders ←→ Bonus (начисление/списание)
Calculator ←→ Orders (конвертация расчёта в заказ)
Projects ←→ Catalog (использованные товары)
Blog ←→ Catalog (ссылки на товары из статей)
Tenders ←→ Documents (тендерная документация)
Services ←→ Orders (услуги в заказе)
```

---

> **Документ подготовлен для проектирования БД промышленного B2B/B2G портала электромонтажной компании.**
> **Стек: Django 4.x + DRF + PostgreSQL 15+**
