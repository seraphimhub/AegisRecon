"""SQLAlchemy ORM models."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class ScanORM(Base):
    __tablename__ = "scans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    target: Mapped[str] = mapped_column(String(500), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    assets: Mapped[list[AssetORM]] = relationship(back_populates="scan", cascade="all, delete-orphan")
    pages: Mapped[list[CrawlPageORM]] = relationship(back_populates="scan", cascade="all, delete-orphan")


class AssetORM(Base):
    __tablename__ = "assets"
    __table_args__ = (UniqueConstraint("scan_id", "value", name="uq_scan_asset_value"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"), index=True)
    value: Mapped[str] = mapped_column(String(500), index=True)
    asset_type: Mapped[str] = mapped_column(String(50))
    source: Mapped[str] = mapped_column(String(250))
    confidence: Mapped[float] = mapped_column(Float)
    metadata_json: Mapped[str] = mapped_column(Text, default="{}")
    scan: Mapped[ScanORM] = relationship(back_populates="assets")


class CrawlPageORM(Base):
    __tablename__ = "crawl_pages"
    __table_args__ = (UniqueConstraint("scan_id", "url", name="uq_scan_page_url"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"), index=True)
    url: Mapped[str] = mapped_column(String(1000), index=True)
    depth: Mapped[int] = mapped_column(Integer)
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    links_json: Mapped[str] = mapped_column(Text, default="[]")
    scan: Mapped[ScanORM] = relationship(back_populates="pages")
