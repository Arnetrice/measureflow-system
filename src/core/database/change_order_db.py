"""
Database operations for Change Orders.

Implements:
- change_orders (Draft -> Submitted)
- change_order_fields (append-only)
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import text

from .db import db_manager


class ChangeOrderDB:
    """Database operations for Change Orders."""

    def __init__(self) -> None:
        self.engine = db_manager.get_engine()

    def _now_utc(self) -> datetime:
        # Use UTC to keep timestamps consistent across environments.
        return datetime.now(timezone.utc)

    def get_open_co_count(self, measure_sheet_id: int) -> int:
        """Count COs that are open (Submitted)."""
        with db_manager.get_session() as session:
            connection = session.connection()
            query = text(
                """
                SELECT COUNT(*) 
                FROM change_orders
                WHERE measure_sheet_id = :measure_sheet_id
                  AND co_status = 'Submitted'
                """
            )
            result = connection.execute(query, {"measure_sheet_id": measure_sheet_id}).scalar()
            return int(result or 0)

    def list_change_orders_for_measure_sheet(self, measure_sheet_id: int) -> List[Dict[str, Any]]:
        """List all COs for the measure sheet, newest first."""
        with db_manager.get_session() as session:
            connection = session.connection()
            query = text(
                """
                SELECT
                    id,
                    co_status,
                    phase,
                    notes,
                    created_at,
                    submitted_by,
                    submitted_at,
                    email_sent_at
                FROM change_orders
                WHERE measure_sheet_id = :measure_sheet_id
                ORDER BY created_at DESC, id DESC
                """
            )
            rows = connection.execute(query, {"measure_sheet_id": measure_sheet_id}).fetchall()
            return [
                {
                    "change_order_id": row[0],
                    "co_status": row[1],
                    "phase": row[2],
                    "notes": row[3],
                    "created_at": row[4].isoformat() if row[4] else None,
                    "submitted_by": row[5],
                    "submitted_at": row[6].isoformat() if row[6] else None,
                    "email_sent_at": row[7].isoformat() if row[7] else None,
                }
                for row in rows
            ]

    def get_change_order_for_id(self, change_order_id: int) -> Optional[Dict[str, Any]]:
        """Fetch a single CO + its field rows."""
        with db_manager.get_session() as session:
            connection = session.connection()
            query = text(
                """
                SELECT
                    id,
                    measure_sheet_id,
                    co_status,
                    phase,
                    notes,
                    created_by,
                    submitted_by,
                    created_at,
                    submitted_at,
                    email_sent_at
                FROM change_orders
                WHERE id = :change_order_id
                """
            )
            row = connection.execute(query, {"change_order_id": change_order_id}).fetchone()
            if not row:
                return None

            fields_query = text(
                """
                SELECT
                    id,
                    field_name,
                    old_value,
                    new_value,
                    captured_at
                FROM change_order_fields
                WHERE change_order_id = :change_order_id
                ORDER BY captured_at ASC, id ASC
                """
            )
            field_rows = connection.execute(fields_query, {"change_order_id": change_order_id}).fetchall()

            return {
                "change_order_id": row[0],
                "measure_sheet_id": row[1],
                "co_status": row[2],
                "phase": row[3],
                "notes": row[4],
                "created_by": row[5],
                "submitted_by": row[6],
                "created_at": row[7].isoformat() if row[7] else None,
                "submitted_at": row[8].isoformat() if row[8] else None,
                "email_sent_at": row[9].isoformat() if row[9] else None,
                "fields": [
                    {
                        "field_change_id": fr[0],
                        "field_name": fr[1],
                        "old_value": fr[2],
                        "new_value": fr[3],
                        "captured_at": fr[4].isoformat() if fr[4] else None,
                    }
                    for fr in field_rows
                ],
            }

    def _validate_field_name_is_real_column(self, field_name: str) -> bool:
        """
        Validate `field_name`.

        Accept either:
        - Real DB columns in measure_sheets / measure_lines
        - Curated change-order field categories used by the UI
        """
        if not field_name:
            return False

        allowed_change_order_categories = {
            "stucco",
            "bucking",
            "trim",
            "coil_wrap",
            "sill_replacement",
            "floor_cut_back",
            "build_out",
            "other",
        }
        if field_name in allowed_change_order_categories:
            return True

        with db_manager.get_session() as session:
            connection = session.connection()
            query = text(
                """
                SELECT COUNT(*) 
                FROM information_schema.columns
                WHERE table_schema = DATABASE()
                  AND table_name IN ('measure_sheets', 'measure_lines')
                  AND column_name = :field_name
                """
            )
            count = connection.execute(query, {"field_name": field_name}).scalar()
            return int(count or 0) > 0

    def _insert_change_order_fields(
        self,
        connection,
        change_order_id: int,
        field_changes: List[Dict[str, Any]],
    ) -> None:
        """Insert append-only field change rows."""
        if not field_changes:
            return

        insert_query = text(
            """
            INSERT INTO change_order_fields (change_order_id, field_name, old_value, new_value)
            VALUES (:change_order_id, :field_name, :old_value, :new_value)
            """
        )

        for fc in field_changes:
            field_name = fc.get("field_name")
            if not self._validate_field_name_is_real_column(field_name):
                raise ValueError(f"Invalid field_name: {field_name}")

            connection.execute(
                insert_query,
                {
                    "change_order_id": change_order_id,
                    "field_name": field_name,
                    "old_value": fc.get("old_value"),
                    "new_value": fc.get("new_value"),
                },
            )

    def create_change_order_draft(
        self,
        measure_sheet_id: int,
        phase: str,
        notes: str,
        created_by: str,
        field_changes: Optional[List[Dict[str, Any]]] = None,
    ) -> int:
        """Create CO in Draft state with its fields (no email)."""
        with db_manager.get_session() as session:
            connection = session.connection()
            now = self._now_utc()

            insert_query = text(
                """
                INSERT INTO change_orders (
                    measure_sheet_id,
                    co_status,
                    phase,
                    notes,
                    created_by,
                    submitted_by,
                    created_at,
                    submitted_at,
                    email_sent_at
                )
                VALUES (
                    :measure_sheet_id,
                    'Draft',
                    :phase,
                    :notes,
                    :created_by,
                    NULL,
                    :created_at,
                    NULL,
                    NULL
                )
                """
            )
            result = connection.execute(
                insert_query,
                {
                    "measure_sheet_id": measure_sheet_id,
                    "phase": phase,
                    "notes": notes,
                    "created_by": created_by,
                    "created_at": now,
                },
            )

            change_order_id = int(result.lastrowid)
            self._insert_change_order_fields(
                connection=connection,
                change_order_id=change_order_id,
                field_changes=field_changes or [],
            )
            session.commit()
            return change_order_id

    def submit_change_order(
        self,
        change_order_id: int,
        submitted_by: str,
        submitted_at: datetime,
        email_sent_at: datetime,
    ) -> None:
        """
        Transition Draft -> Submitted and set email_sent_at.

        Enforces:
        - Only Draft can be submitted.
        - email_sent_at must be NULL before submission update.
        """
        with db_manager.get_session() as session:
            connection = session.connection()
            update_query = text(
                """
                UPDATE change_orders
                SET
                    co_status = 'Submitted',
                    submitted_by = :submitted_by,
                    submitted_at = :submitted_at,
                    email_sent_at = :email_sent_at
                WHERE id = :change_order_id
                  AND co_status = 'Draft'
                  AND email_sent_at IS NULL
                """
            )
            result = connection.execute(
                update_query,
                {
                    "change_order_id": change_order_id,
                    "submitted_by": submitted_by,
                    "submitted_at": submitted_at,
                    "email_sent_at": email_sent_at,
                },
            )
            if result.rowcount != 1:
                raise RuntimeError("Change order was not in Draft state or email was already sent.")

    def update_change_order_notes_if_draft(self, change_order_id: int, notes: str) -> None:
        """Update notes only if the CO is still in Draft."""
        with db_manager.get_session() as session:
            connection = session.connection()
            query = text(
                """
                UPDATE change_orders
                SET notes = :notes
                WHERE id = :change_order_id
                  AND co_status = 'Draft'
                """
            )
            result = connection.execute(query, {"change_order_id": change_order_id, "notes": notes})
            if result.rowcount != 1:
                raise RuntimeError("Cannot edit notes unless change order is in Draft.")

