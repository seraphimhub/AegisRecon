"""Repository layer for storing scan results."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import async_sessionmaker

from aegis.models.results import ScanResult
from aegis.storage.models import AssetORM, CrawlPageORM, ScanORM
from aegis.utils.serde import dumps_bytes


class ScanRepository:
    def __init__(self, session_factory: async_sessionmaker) -> None:
        self.session_factory = session_factory

    async def save(self, result: ScanResult) -> int:
        async with self.session_factory() as session:
            scan = ScanORM(target=result.target, started_at=result.started_at, completed_at=result.completed_at)
            session.add(scan)
            await session.flush()
            for asset in result.assets:
                session.add(
                    AssetORM(
                        scan_id=scan.id,
                        value=asset.value,
                        asset_type=asset.asset_type.value,
                        source=asset.source,
                        confidence=asset.confidence,
                        metadata_json=dumps_bytes(asset.metadata).decode("utf-8"),
                    )
                )
            for page in result.pages:
                session.add(
                    CrawlPageORM(
                        scan_id=scan.id,
                        url=page.url,
                        depth=page.depth,
                        status_code=page.status_code,
                        title=page.title,
                        links_json=dumps_bytes(page.links).decode("utf-8"),
                    )
                )
            await session.commit()
            return scan.id
