"""Initial FasalIQ schema creating all 11 core tables.

Revision ID: 0001_initial_schema
Revises: None
Create Date: 2026-01-01 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="farmer"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role", "users", ["role"])

    op.create_table(
        "farmer_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("village", sa.String(120), nullable=True),
        sa.Column("district", sa.String(120), nullable=True),
        sa.Column("state", sa.String(100), nullable=True),
        sa.Column("preferred_language", sa.String(30), nullable=False, server_default="English"),
        sa.Column("experience_years", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("farming_type", sa.String(50), nullable=False, server_default="Conventional"),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_farmer_profiles_state", "farmer_profiles", ["state"])

    op.create_table(
        "farm_details",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("farm_name", sa.String(120), nullable=False),
        sa.Column("location", sa.String(180), nullable=False),
        sa.Column("state", sa.String(100), nullable=False),
        sa.Column("land_area_acres", sa.Float(), nullable=False),
        sa.Column("soil_type", sa.String(50), nullable=False),
        sa.Column("soil_ph", sa.Float(), nullable=True),
        sa.Column("water_availability", sa.String(30), nullable=False),
        sa.Column("irrigation_source", sa.String(60), nullable=False, server_default="Borewell"),
        sa.Column("default_budget_inr", sa.Float(), nullable=True),
        sa.Column("previous_crop", sa.String(100), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_farm_details_user_id", "farm_details", ["user_id"])
    op.create_index("ix_farm_details_state", "farm_details", ["state"])

    op.create_table(
        "crops",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("category", sa.String(60), nullable=False),
        sa.Column("seasons", sa.String(120), nullable=False),
        sa.Column("suitable_soils", sa.String(200), nullable=False),
        sa.Column("ideal_ph_min", sa.Float(), nullable=False, server_default="5.5"),
        sa.Column("ideal_ph_max", sa.Float(), nullable=False, server_default="7.5"),
        sa.Column("water_requirement", sa.String(30), nullable=False),
        sa.Column("duration_days", sa.Integer(), nullable=False, server_default="120"),
        sa.Column("avg_yield_quintal_per_acre", sa.Float(), nullable=False),
        sa.Column("avg_cost_per_acre_inr", sa.Float(), nullable=False),
        sa.Column("baseline_price_per_quintal_inr", sa.Float(), nullable=False),
        sa.Column("sustainability_score", sa.Float(), nullable=False, server_default="7.0"),
        sa.Column("suitable_states", sa.String(300), nullable=False, server_default="All"),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_crops_name", "crops", ["name"], unique=True)
    op.create_index("ix_crops_category", "crops", ["category"])

    op.create_table(
        "markets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("district", sa.String(120), nullable=False),
        sa.Column("state", sa.String(100), nullable=False),
        sa.Column("market_type", sa.String(50), nullable=False, server_default="APMC Mandi"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_markets_state", "markets", ["state"])

    op.create_table(
        "market_prices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("crop_id", sa.Integer(), sa.ForeignKey("crops.id", ondelete="CASCADE"), nullable=False),
        sa.Column("market_id", sa.Integer(), sa.ForeignKey("markets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("price_date", sa.Date(), nullable=False),
        sa.Column("season", sa.String(30), nullable=False),
        sa.Column("min_price_inr", sa.Float(), nullable=False),
        sa.Column("max_price_inr", sa.Float(), nullable=False),
        sa.Column("modal_price_inr", sa.Float(), nullable=False),
        sa.Column("demand_index", sa.Float(), nullable=False, server_default="50.0"),
        sa.Column("data_source", sa.String(60), nullable=False, server_default="SAMPLE_DEMO_DATA"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_market_prices_crop_id", "market_prices", ["crop_id"])
    op.create_index("ix_market_prices_market_id", "market_prices", ["market_id"])
    op.create_index("ix_market_prices_price_date", "market_prices", ["price_date"])

    op.create_table(
        "market_arrivals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("crop_id", sa.Integer(), sa.ForeignKey("crops.id", ondelete="CASCADE"), nullable=False),
        sa.Column("market_id", sa.Integer(), sa.ForeignKey("markets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("arrival_date", sa.Date(), nullable=False),
        sa.Column("season", sa.String(30), nullable=False),
        sa.Column("arrival_tonnes", sa.Float(), nullable=False),
        sa.Column("estimated_demand_tonnes", sa.Float(), nullable=False),
        sa.Column("supply_pressure_ratio", sa.Float(), nullable=True),
        sa.Column("data_source", sa.String(60), nullable=False, server_default="SAMPLE_DEMO_DATA"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_market_arrivals_crop_id", "market_arrivals", ["crop_id"])
    op.create_index("ix_market_arrivals_market_id", "market_arrivals", ["market_id"])
    op.create_index("ix_market_arrivals_arrival_date", "market_arrivals", ["arrival_date"])

    op.create_table(
        "crop_recommendations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("location", sa.String(150), nullable=False),
        sa.Column("land_area_acres", sa.Float(), nullable=False),
        sa.Column("soil_type", sa.String(50), nullable=False),
        sa.Column("soil_ph", sa.Float(), nullable=True),
        sa.Column("water_availability", sa.String(30), nullable=False),
        sa.Column("budget_inr", sa.Float(), nullable=False),
        sa.Column("season", sa.String(30), nullable=False),
        sa.Column("crop_preferences", sa.Text(), nullable=True),
        sa.Column("top_crop_name", sa.String(100), nullable=False),
        sa.Column("model_version", sa.String(60), nullable=False, server_default="hybrid-rf-v1"),
        sa.Column("recommendations_json", sa.JSON(), nullable=False),
        sa.Column("data_disclaimer", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_crop_recommendations_user_id", "crop_recommendations", ["user_id"])

    op.create_table(
        "profit_calculations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("crop_id", sa.Integer(), sa.ForeignKey("crops.id", ondelete="SET NULL"), nullable=True),
        sa.Column("crop_name", sa.String(100), nullable=False),
        sa.Column("land_area_acres", sa.Float(), nullable=False),
        sa.Column("seed_cost_inr", sa.Float(), nullable=False, server_default="0"),
        sa.Column("fertilizer_cost_inr", sa.Float(), nullable=False, server_default="0"),
        sa.Column("pesticide_cost_inr", sa.Float(), nullable=False, server_default="0"),
        sa.Column("labor_cost_inr", sa.Float(), nullable=False, server_default="0"),
        sa.Column("irrigation_cost_inr", sa.Float(), nullable=False, server_default="0"),
        sa.Column("machinery_cost_inr", sa.Float(), nullable=False, server_default="0"),
        sa.Column("other_cost_inr", sa.Float(), nullable=False, server_default="0"),
        sa.Column("total_cost_inr", sa.Float(), nullable=False),
        sa.Column("expected_yield_quintals", sa.Float(), nullable=False),
        sa.Column("expected_price_per_quintal_inr", sa.Float(), nullable=False),
        sa.Column("expected_revenue_inr", sa.Float(), nullable=False),
        sa.Column("expected_profit_inr", sa.Float(), nullable=False),
        sa.Column("profit_per_acre_inr", sa.Float(), nullable=False),
        sa.Column("roi_percent", sa.Float(), nullable=False),
        sa.Column("expense_breakdown_json", sa.JSON(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_profit_calculations_user_id", "profit_calculations", ["user_id"])

    op.create_table(
        "datasets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("dataset_type", sa.String(50), nullable=False),
        sa.Column("source_label", sa.String(80), nullable=False, server_default="ADMIN_UPLOAD_CSV"),
        sa.Column("row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("imported_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("skipped_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(30), nullable=False, server_default="completed"),
        sa.Column("error_summary", sa.Text(), nullable=True),
        sa.Column("uploaded_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("resource_type", sa.String(60), nullable=False),
        sa.Column("resource_id", sa.String(60), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("ip_address", sa.String(60), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("datasets")
    op.drop_table("profit_calculations")
    op.drop_table("crop_recommendations")
    op.drop_table("market_arrivals")
    op.drop_table("market_prices")
    op.drop_table("markets")
    op.drop_table("crops")
    op.drop_table("farm_details")
    op.drop_table("farmer_profiles")
    op.drop_table("users")
