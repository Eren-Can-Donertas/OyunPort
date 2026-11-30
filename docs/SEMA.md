# EER ve ilişkisel şema

Ara rapor Şekil 1 ve Ek A (A.1–A.3) EER çizimlerinin finaldeki tam hâli ve uygulanan ilişkisel şema.
Diyagramlar Graphviz ile üretilmiştir (kaynaklar `docs/diagrams/`); ilişkisel şemanın ayrıca Mermaid metin sürümü de verilmiştir. İlişkisel şema
`backend/src/main/resources/db/migration/V1__core_schema.sql` ile birebir aynıdır.

## 1. EER (Chen / Elmasri gösterimi)

![OyunPort EER diyagramı](final-evidence/eer.svg)

Kaynak: `docs/diagrams/eer.py` (Graphviz). Yüksek çözünürlüklü PNG: `final-evidence/eer.png`.

**Gösterim:** dikdörtgen = varlık; çift dikdörtgen = zayıf varlık (`ORDER_ITEM`); eşkenar dörtgen = ilişki;
çift eşkenar dörtgen = tanımlayıcı ilişki (`CONTAINS`); dikdörtgen içinde eşkenar dörtgen = ilişki varlığı
(`LIBRARY_ENTRY`, M:N `OWNS`); elips = öznitelik; altı çizili = anahtar; kesikli alt çizgi = kısmi anahtar (`line_no`);
kesikli elips = türetilmiş öznitelik (`order_total`); çift çizgi = total katılım; `d` = ayrık (disjoint) özelleşme.

| İlişki | Varlıklar | Oran | Katılım | Mantıksal karşılık |
|---|---|---|---|---|
| HAS_ROLE | APP_USER – APP_ROLE | M:N | iki taraf kısmi | `USER_ROLE` |
| PUBLISHES | PUBLISHER – PRODUCT | 1:N | PRODUCT total | `product.publisher_id` |
| DEVELOPS | DEVELOPER – PRODUCT | M:N | PRODUCT total | `PRODUCT_DEVELOPER` |
| CLASSIFIED_AS | PRODUCT – GENRE | M:N | PRODUCT total | `PRODUCT_GENRE` |
| Specialization | PRODUCT ⊃ BASE_GAME, DLC | — | total + disjoint | alt tür tabloları, PK = FK |
| REQUIRED_BY | BASE_GAME – DLC | 1:N | DLC total | `dlc.base_game_id` |
| PLACES | APP_USER – STORE_ORDER | 1:N | STORE_ORDER total | `store_order.user_id` |
| CONTAINS (tanımlayıcı) | STORE_ORDER – ORDER_ITEM | 1:N | iki taraf total | PK (order_id, line_no) |
| ITEM_OF | PRODUCT – ORDER_ITEM | 1:N | ORDER_ITEM total | `order_item.product_id` |
| HAS_PAYMENT | STORE_ORDER – PAYMENT_ATTEMPT | 1:N | PAYMENT_ATTEMPT total | `payment_attempt.order_id` |
| OWNS (ilişki varlığı) | APP_USER – PRODUCT | M:N | iki taraf kısmi | `LIBRARY_ENTRY`, UQ (user_id, product_id) |
| SOURCES | ORDER_ITEM – LIBRARY_ENTRY | 1:1 | LIBRARY_ENTRY total | FK + UQ (order_id, line_no) |
| HAS_SESSION | LIBRARY_ENTRY – PLAY_SESSION | 1:N | PLAY_SESSION total | `play_session.library_id` |
| WISHES | APP_USER – PRODUCT | M:N | iki taraf kısmi | `WISHLIST` (added_at) |
| REVIEWS | APP_USER – BASE_GAME | M:N | iki taraf kısmi | `REVIEW` (rating, comment, created_at, updated_at) |

## 2. İlişkisel şema (uygulanan)

![OyunPort ilişkisel şema](final-evidence/schema.svg)

Kaynak: `docs/diagrams/schema.py` (V1'den otomatik üretilir). Aşağıdaki Mermaid hâli aynı şemanın metin sürümüdür.

```mermaid
erDiagram
    APP_USER ||--o{ USER_ROLE : "has (CASCADE)"
    APP_ROLE ||--o{ USER_ROLE : "granted (RESTRICT)"
    PUBLISHER ||--o{ PRODUCT : publishes
    PRODUCT ||--o| BASE_GAME : "is-a"
    PRODUCT ||--o| DLC : "is-a"
    BASE_GAME ||--o{ DLC : "required_by"
    PRODUCT ||--|{ PRODUCT_GENRE : "classified (CASCADE)"
    GENRE ||--o{ PRODUCT_GENRE : "RESTRICT"
    PRODUCT ||--|{ PRODUCT_DEVELOPER : "developed (CASCADE)"
    DEVELOPER ||--o{ PRODUCT_DEVELOPER : "RESTRICT"
    APP_USER ||--o{ WISHLIST : "wishes (CASCADE)"
    PRODUCT ||--o{ WISHLIST : "CASCADE"
    APP_USER ||--o{ STORE_ORDER : places
    STORE_ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : "item_of"
    STORE_ORDER ||--o{ PAYMENT_ATTEMPT : "has_payment"
    ORDER_ITEM ||--o| LIBRARY_ENTRY : sources
    APP_USER ||--o{ LIBRARY_ENTRY : owns
    PRODUCT ||--o{ LIBRARY_ENTRY : owned
    LIBRARY_ENTRY ||--o{ PLAY_SESSION : "has_session"
    LIBRARY_ENTRY ||--o| REVIEW : "ownership FK (user_id, base_game_id)"
    BASE_GAME ||--o{ REVIEW : reviewed

    APP_USER {
        bigint user_id PK
        varchar email UK "lower-case CHECK"
        varchar display_name
        varchar password_hash "BCrypt"
        timestamptz created_at
        boolean is_active
    }
    APP_ROLE {
        int role_id PK
        varchar role_name UK "CUSTOMER | ADMIN"
    }
    USER_ROLE {
        bigint user_id PK,FK
        int role_id PK,FK
    }
    PUBLISHER {
        bigint publisher_id PK
        varchar name
        varchar country
    }
    DEVELOPER {
        bigint developer_id PK
        varchar name
        varchar country
    }
    GENRE {
        bigint genre_id PK
        varchar name UK
    }
    PRODUCT {
        bigint product_id PK
        bigint publisher_id FK
        varchar title
        text description
        numeric list_price "CHECK >= 0"
        date release_date
        boolean is_active
    }
    BASE_GAME {
        bigint product_id PK,FK
        text minimum_requirements
    }
    DLC {
        bigint product_id PK,FK
        bigint base_game_id FK "-> BASE_GAME"
        text content_summary
    }
    PRODUCT_GENRE {
        bigint product_id PK,FK
        bigint genre_id PK,FK
    }
    PRODUCT_DEVELOPER {
        bigint product_id PK,FK
        bigint developer_id PK,FK
    }
    WISHLIST {
        bigint user_id PK,FK
        bigint product_id PK,FK
        timestamptz added_at
    }
    STORE_ORDER {
        bigint order_id PK
        bigint user_id FK
        varchar status "PENDING|COMPLETED|CANCELLED"
        timestamptz created_at
        timestamptz completed_at "NOT NULL iff COMPLETED"
        uuid checkout_key UK
    }
    ORDER_ITEM {
        bigint order_id PK,FK
        int line_no PK "CHECK > 0"
        bigint product_id FK "UK(order_id, product_id)"
        numeric unit_price_paid "CHECK >= 0"
    }
    PAYMENT_ATTEMPT {
        bigint payment_id PK
        bigint order_id FK "partial UK WHERE SUCCESS"
        numeric amount "= sum(items), trigger"
        varchar status "SUCCESS|FAILED"
        timestamptz attempted_at
        uuid request_key UK
    }
    LIBRARY_ENTRY {
        bigint library_id PK
        bigint user_id FK "UK(user_id, product_id)"
        bigint product_id FK
        bigint order_id FK "UK(order_id, line_no) -> ORDER_ITEM"
        int line_no FK
        timestamptz acquired_at
    }
    PLAY_SESSION {
        bigint session_id PK
        bigint library_id FK
        timestamptz started_at
        timestamptz ended_at "NULL = açık; >= started_at"
    }
    REVIEW {
        bigint user_id PK,FK
        bigint base_game_id PK,FK
        smallint rating "CHECK 1-5"
        varchar comment
        timestamptz created_at
        timestamptz updated_at
    }
```

## 3. Tablolar arası kurallar (trigger) — özet

| Nesne | Tür | Kural |
|---|---|---|
| `base_game_disjoint`, `dlc_disjoint` | BEFORE | BR01 disjoint |
| `product_subtype_total`, `base_game_subtype_total`, `dlc_subtype_total` | DEFERRABLE INITIALLY DEFERRED | BR01 total |
| `product_classification`, `product_genre_minimum`, `product_developer_minimum` | DEFERRED | En az bir genre ve developer |
| `store_order_has_items`, `order_item_minimum` | DEFERRED | BR04 sipariş ≥ 1 kalem |
| `store_order_state` | BEFORE | BR08/BR09 durum makinesi |
| `order_item_guard` | BEFORE | BR07/BR08 kalem yalnızca PENDING'e eklenir, değiştirilemez |
| `payment_attempt_guard` | BEFORE | BR09 PENDING şartı, BR04 tutar = Σ kalem, geçmiş değişmez |
| `payment_success_completes_order` | DEFERRED | BR09 SUCCESS ⇒ aynı transaction'da COMPLETED |
| `library_entry_source` | DEFERRED | BR04 kaynak tutarlılığı, BR05 DLC ön koşulu |
| `library_entry_immutable` | BEFORE | BR02 sahiplik kalıcı |
| `play_session_guard` | BEFORE | BR06 yalnızca BASE_GAME, edinimden sonra |
| `review_update` | BEFORE | BR06 anahtar değişmez, updated_at |

İndeksler: 18 PK/UQ indeksi, FK destek indeksleri (V1) ve rapor §8.2'nin beş adayı (V4).
View'lar: `v_order_summary`, `v_game_sales_monthly`, `v_library_playtime`, `v_product_rating`, `v_public_review`,
`rpt_overview`, `rpt_user_activity_monthly`, `rpt_q1`…`rpt_q5` (V3).
