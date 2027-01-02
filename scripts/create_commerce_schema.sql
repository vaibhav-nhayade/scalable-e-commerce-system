
-- ============================================================
-- Commerce-Forward
-- Commerce Product Catalogue Schema
-- PostgreSQL 19
--
-- Purpose:
--   Create an independent product catalogue.
--   Preserve Olist as an external historical source.
--
-- Scope:
--   Categories, brands, products, source mappings,
--   product descriptions and category source mappings.
--
-- IMPORTANT:
--   This script does not modify the existing olist schema.
--   Intended for initial creation of a fresh commerce schema.
-- ============================================================

BEGIN;

CREATE SCHEMA IF NOT EXISTS commerce;

-- ============================================================
-- 1. CATEGORIES
-- ============================================================

CREATE TABLE IF NOT EXISTS commerce.categories (
    category_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    parent_category_id UUID,

    category_name VARCHAR(150) NOT NULL,

    category_slug VARCHAR(180) NOT NULL,

    description TEXT,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_categories_slug
        UNIQUE (category_slug),

    CONSTRAINT fk_categories_parent
        FOREIGN KEY (parent_category_id)
        REFERENCES commerce.categories(category_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_categories_name
        CHECK (LENGTH(TRIM(category_name)) > 0),

    CONSTRAINT chk_categories_slug
        CHECK (LENGTH(TRIM(category_slug)) > 0),

    CONSTRAINT chk_categories_not_self_parent
        CHECK (
            parent_category_id IS NULL
            OR parent_category_id <> category_id
        )
);

CREATE INDEX IF NOT EXISTS idx_categories_parent
    ON commerce.categories(parent_category_id);


-- ============================================================
-- 2. BRANDS
-- ============================================================

CREATE TABLE IF NOT EXISTS commerce.brands (
    brand_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    brand_name VARCHAR(150) NOT NULL,

    brand_slug VARCHAR(180) NOT NULL,

    description TEXT,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_brands_slug
        UNIQUE (brand_slug),

    CONSTRAINT chk_brands_name
        CHECK (LENGTH(TRIM(brand_name)) > 0),

    CONSTRAINT chk_brands_slug
        CHECK (LENGTH(TRIM(brand_slug)) > 0)
);


-- ============================================================
-- 3. PRODUCTS
-- ============================================================

CREATE TABLE IF NOT EXISTS commerce.products (
    product_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    category_id UUID,

    brand_id UUID,

    product_name VARCHAR(300),

    slug VARCHAR(350),

    product_status VARCHAR(20)
        NOT NULL DEFAULT 'draft',

    weight_g NUMERIC(12, 3),

    length_cm NUMERIC(10, 2),

    width_cm NUMERIC(10, 2),

    height_cm NUMERIC(10, 2),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_products_category
        FOREIGN KEY (category_id)
        REFERENCES commerce.categories(category_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_products_brand
        FOREIGN KEY (brand_id)
        REFERENCES commerce.brands(brand_id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_products_slug
        UNIQUE (slug),

    CONSTRAINT chk_products_status
        CHECK (
            product_status IN (
                'draft',
                'active',
                'archived'
            )
        ),

    CONSTRAINT chk_products_name
        CHECK (
            product_name IS NULL
            OR LENGTH(TRIM(product_name)) > 0
        ),

    CONSTRAINT chk_products_weight
        CHECK (weight_g IS NULL OR weight_g >= 0),

    CONSTRAINT chk_products_length
        CHECK (length_cm IS NULL OR length_cm >= 0),

    CONSTRAINT chk_products_width
        CHECK (width_cm IS NULL OR width_cm >= 0),

    CONSTRAINT chk_products_height
        CHECK (height_cm IS NULL OR height_cm >= 0)
);

CREATE INDEX IF NOT EXISTS idx_products_category
    ON commerce.products(category_id);

CREATE INDEX IF NOT EXISTS idx_products_brand
    ON commerce.products(brand_id);

CREATE INDEX IF NOT EXISTS idx_products_status
    ON commerce.products(product_status);

CREATE INDEX IF NOT EXISTS idx_products_created_at
    ON commerce.products(created_at);


-- ============================================================
-- 4. PRODUCT SOURCES
-- ============================================================

CREATE TABLE IF NOT EXISTS commerce.product_sources (
    mapping_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    product_id UUID NOT NULL,

    source_name VARCHAR(100) NOT NULL,

    external_product_id VARCHAR(150) NOT NULL,

    source_url TEXT,

    verification_status VARCHAR(20)
        NOT NULL DEFAULT 'unverified',

    source_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    last_verified_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_product_sources_product
        FOREIGN KEY (product_id)
        REFERENCES commerce.products(product_id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_product_source_external_id
        UNIQUE (source_name, external_product_id),

    CONSTRAINT uq_product_source_mapping_product
        UNIQUE (mapping_id, product_id),

    CONSTRAINT chk_product_sources_source_name
        CHECK (LENGTH(TRIM(source_name)) > 0),

    CONSTRAINT chk_product_sources_external_id
        CHECK (LENGTH(TRIM(external_product_id)) > 0),

    CONSTRAINT chk_product_sources_verification
        CHECK (
            verification_status IN (
                'unverified',
                'verified',
                'rejected'
            )
        ),

    CONSTRAINT chk_product_sources_metadata
        CHECK (jsonb_typeof(source_metadata) = 'object'),

    CONSTRAINT chk_product_sources_verified_at
        CHECK (
            verification_status <> 'verified'
            OR last_verified_at IS NOT NULL
        ),

    CONSTRAINT chk_product_sources_timestamp_order
        CHECK (
            last_verified_at IS NULL
            OR last_verified_at >= first_seen_at
        )
);

CREATE INDEX IF NOT EXISTS idx_product_sources_product
    ON commerce.product_sources(product_id);

-- No separate source_name index is required:
-- uq_product_source_external_id already begins with source_name.


-- ============================================================
-- 5. PRODUCT DESCRIPTIONS
-- ============================================================

CREATE TABLE IF NOT EXISTS commerce.product_descriptions (
    description_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    product_id UUID NOT NULL,

    source_mapping_id UUID,

    description_type VARCHAR(30) NOT NULL,

    language_code VARCHAR(10) NOT NULL DEFAULT 'en',

    description_content TEXT NOT NULL,

    is_verified BOOLEAN NOT NULL DEFAULT FALSE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_product_descriptions_product
        FOREIGN KEY (product_id)
        REFERENCES commerce.products(product_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_product_descriptions_source
        FOREIGN KEY (source_mapping_id, product_id)
        REFERENCES commerce.product_sources(mapping_id, product_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_product_descriptions_type
        CHECK (
            description_type IN (
                'short',
                'full',
                'highlights'
            )
        ),

    CONSTRAINT chk_product_descriptions_language
        CHECK (LENGTH(TRIM(language_code)) > 0),

    CONSTRAINT chk_product_descriptions_content
        CHECK (LENGTH(TRIM(description_content)) > 0)
);

CREATE INDEX IF NOT EXISTS idx_product_descriptions_product_language
    ON commerce.product_descriptions(product_id, language_code);

CREATE INDEX IF NOT EXISTS idx_product_descriptions_source
    ON commerce.product_descriptions(source_mapping_id);

-- At most one verified description of each type and language
-- per product. Unverified historical drafts may coexist.

CREATE UNIQUE INDEX IF NOT EXISTS
    uq_product_descriptions_verified
    ON commerce.product_descriptions(
        product_id,
        description_type,
        language_code
    )
    WHERE is_verified = TRUE;


-- ============================================================
-- 6. CATEGORY SOURCES
-- ============================================================

CREATE TABLE IF NOT EXISTS commerce.category_sources (
    mapping_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    category_id UUID NOT NULL,

    source_name VARCHAR(100) NOT NULL,

    external_category_id VARCHAR(150) NOT NULL,

    external_category_name VARCHAR(200) NOT NULL,

    external_category_name_translated VARCHAR(200),

    verification_status VARCHAR(20)
        NOT NULL DEFAULT 'unverified',

    source_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    last_verified_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_category_sources_category
        FOREIGN KEY (category_id)
        REFERENCES commerce.categories(category_id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_category_source_external_id
        UNIQUE (source_name, external_category_id),

    CONSTRAINT chk_category_sources_source_name
        CHECK (LENGTH(TRIM(source_name)) > 0),

    CONSTRAINT chk_category_sources_external_id
        CHECK (LENGTH(TRIM(external_category_id)) > 0),

    CONSTRAINT chk_category_sources_external_name
        CHECK (LENGTH(TRIM(external_category_name)) > 0),

    CONSTRAINT chk_category_sources_translated_name
        CHECK (
            external_category_name_translated IS NULL
            OR LENGTH(TRIM(external_category_name_translated)) > 0
        ),

    CONSTRAINT chk_category_sources_verification
        CHECK (
            verification_status IN (
                'unverified',
                'verified',
                'rejected'
            )
        ),

    CONSTRAINT chk_category_sources_metadata
        CHECK (jsonb_typeof(source_metadata) = 'object'),

    CONSTRAINT chk_category_sources_verified_at
        CHECK (
            verification_status <> 'verified'
            OR last_verified_at IS NOT NULL
        ),

    CONSTRAINT chk_category_sources_timestamp_order
        CHECK (
            last_verified_at IS NULL
            OR last_verified_at >= first_seen_at
        )
);

CREATE INDEX IF NOT EXISTS idx_category_sources_category
    ON commerce.category_sources(category_id);


-- ============================================================
-- 7. AUTOMATIC UPDATED_AT MANAGEMENT
-- ============================================================

CREATE OR REPLACE FUNCTION commerce.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_categories_updated_at
    ON commerce.categories;

CREATE TRIGGER trg_categories_updated_at
BEFORE UPDATE ON commerce.categories
FOR EACH ROW
EXECUTE FUNCTION commerce.set_updated_at();


DROP TRIGGER IF EXISTS trg_brands_updated_at
    ON commerce.brands;

CREATE TRIGGER trg_brands_updated_at
BEFORE UPDATE ON commerce.brands
FOR EACH ROW
EXECUTE FUNCTION commerce.set_updated_at();


DROP TRIGGER IF EXISTS trg_products_updated_at
    ON commerce.products;

CREATE TRIGGER trg_products_updated_at
BEFORE UPDATE ON commerce.products
FOR EACH ROW
EXECUTE FUNCTION commerce.set_updated_at();


DROP TRIGGER IF EXISTS trg_product_sources_updated_at
    ON commerce.product_sources;

CREATE TRIGGER trg_product_sources_updated_at
BEFORE UPDATE ON commerce.product_sources
FOR EACH ROW
EXECUTE FUNCTION commerce.set_updated_at();


DROP TRIGGER IF EXISTS trg_product_descriptions_updated_at
    ON commerce.product_descriptions;

CREATE TRIGGER trg_product_descriptions_updated_at
BEFORE UPDATE ON commerce.product_descriptions
FOR EACH ROW
EXECUTE FUNCTION commerce.set_updated_at();


DROP TRIGGER IF EXISTS trg_category_sources_updated_at
    ON commerce.category_sources;

CREATE TRIGGER trg_category_sources_updated_at
BEFORE UPDATE ON commerce.category_sources
FOR EACH ROW
EXECUTE FUNCTION commerce.set_updated_at();


-- ============================================================
-- 8. CATEGORY HIERARCHY CYCLE PREVENTION
-- ============================================================

CREATE OR REPLACE FUNCTION commerce.prevent_category_cycle()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    creates_cycle BOOLEAN;
BEGIN
    IF NEW.parent_category_id IS NULL THEN
        RETURN NEW;
    END IF;

    IF NEW.parent_category_id = NEW.category_id THEN
        RAISE EXCEPTION
            'A category cannot be its own parent';
    END IF;

    WITH RECURSIVE ancestors AS (
        SELECT
            category_id,
            parent_category_id,
            ARRAY[category_id] AS visited
        FROM commerce.categories
        WHERE category_id = NEW.parent_category_id

        UNION ALL

        SELECT
            parent.category_id,
            parent.parent_category_id,
            ancestors.visited || parent.category_id
        FROM commerce.categories AS parent
        INNER JOIN ancestors
            ON parent.category_id = ancestors.parent_category_id
        WHERE NOT parent.category_id = ANY(ancestors.visited)
    )
    SELECT EXISTS (
        SELECT 1
        FROM ancestors
        WHERE category_id = NEW.category_id
    )
    INTO creates_cycle;

    IF creates_cycle THEN
        RAISE EXCEPTION
            'Category hierarchy cycle detected for category %',
            NEW.category_id;
    END IF;

    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_categories_prevent_cycle
    ON commerce.categories;

CREATE TRIGGER trg_categories_prevent_cycle
BEFORE INSERT OR UPDATE OF parent_category_id
ON commerce.categories
FOR EACH ROW
EXECUTE FUNCTION commerce.prevent_category_cycle();


COMMIT;

-- ============================================================
-- END OF COMMERCE PRODUCT CATALOGUE SCHEMA
-- ============================================================
