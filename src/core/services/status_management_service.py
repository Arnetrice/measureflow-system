#!/usr/bin/env python3
"""
Status Management Service for Measure Sheets
Handles status transitions, history tracking, and validation
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from src.core.database.db import DatabaseManager
from sqlalchemy import text

logger = logging.getLogger(__name__)

class StatusManagementService:
    """Service for managing measure sheet statuses and history"""
    
    # Valid status transitions
    INITIAL_STATUSES = ['Draft', 'Finalized']
    FINAL_STATUSES = ['Not Started', 'In Progress', 'Completed', 'Rejected']
    
    # Status transition rules
    STATUS_TRANSITIONS = {
        'initial': {
            'Draft': ['Finalized'],
            'Finalized': []  # Finalized initial measures cannot be changed back
        },
        'final': {
            'Not Started': ['In Progress'],
            'In Progress': ['Completed', 'Rejected'],
            'Completed': [],  # Completed final measures cannot be changed
            'Rejected': ['In Progress']  # Can retry from rejected
        }
    }
    
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    def get_measure_sheet_status(self, measure_sheet_id: int) -> Dict[str, str]:
        """
        Get current status for both initial and final measures
        
        Returns:
            Dict with 'initial_status' and 'final_status' keys
        """
        with self.db_manager.get_session() as session:
            connection = session.connection()
            
            query = text("""
                SELECT measure_status, final_measure_status 
                FROM measure_sheets 
                WHERE measure_sheet_id = :measure_sheet_id
            """)
            
            result = connection.execute(query, {"measure_sheet_id": measure_sheet_id}).fetchone()
            
            if not result:
                return {'initial_status': None, 'final_status': None}
            
            return {
                'initial_status': result[0],
                'final_status': result[1]
            }
    
    def update_initial_status(self, measure_sheet_id: int, new_status: str, 
                            changed_by: str, notes: Optional[str] = None) -> Tuple[bool, str]:
        """
        Update initial measure status with validation and history tracking
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        return self._update_status(
            measure_sheet_id=measure_sheet_id,
            status_type='initial',
            new_status=new_status,
            changed_by=changed_by,
            notes=notes
        )
    
    def update_final_status(self, measure_sheet_id: int, new_status: str,
                           changed_by: str, notes: Optional[str] = None) -> Tuple[bool, str]:
        """
        Update final measure status with validation and history tracking
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        return self._update_status(
            measure_sheet_id=measure_sheet_id,
            status_type='final',
            new_status=new_status,
            changed_by=changed_by,
            notes=notes
        )
    
    def _update_status(self, measure_sheet_id: int, status_type: str, new_status: str,
                      changed_by: str, notes: Optional[str] = None) -> Tuple[bool, str]:
        """Internal method to update status with validation"""
        
        # Validate status transition
        current_statuses = self.get_measure_sheet_status(measure_sheet_id)
        current_status = current_statuses['initial_status'] if status_type == 'initial' else current_statuses['final_status']
        
        if not self._is_valid_transition(status_type, current_status, new_status):
            return False, f"Invalid status transition from '{current_status}' to '{new_status}' for {status_type} measure"
        
        # Update status in database
        with self.db_manager.get_session() as session:
            connection = session.connection()
            
            try:
                # Update the status
                if status_type == 'initial':
                    update_query = text("""
                        UPDATE measure_sheets 
                        SET measure_status = :new_status 
                        WHERE measure_sheet_id = :measure_sheet_id
                    """)
                else:  # final
                    update_query = text("""
                        UPDATE measure_sheets 
                        SET final_measure_status = :new_status 
                        WHERE measure_sheet_id = :measure_sheet_id
                    """)
                
                connection.execute(update_query, {
                    "new_status": new_status,
                    "measure_sheet_id": measure_sheet_id
                })
                
                # Record in history
                history_query = text("""
                    INSERT INTO measure_sheet_status_history 
                    (measure_sheet_id, status_type, old_status, new_status, changed_by, notes, changed_at)
                    VALUES (:measure_sheet_id, :status_type, :old_status, :new_status, :changed_by, :notes, :changed_at)
                """)
                
                connection.execute(history_query, {
                    "measure_sheet_id": measure_sheet_id,
                    "status_type": status_type,
                    "old_status": current_status,
                    "new_status": new_status,
                    "changed_by": changed_by,
                    "notes": notes,
                    "changed_at": datetime.utcnow()
                })
                
                session.commit()
                
                logger.info(f"Status updated: {measure_sheet_id} {status_type} {current_status} -> {new_status} by {changed_by}")
                return True, f"Status updated successfully"
                
            except Exception as e:
                session.rollback()
                logger.error(f"Failed to update status: {str(e)}")
                return False, f"Database error: {str(e)}"
    
    def _is_valid_transition(self, status_type: str, current_status: str, new_status: str) -> bool:
        """Validate if a status transition is allowed"""

        if not current_status or not new_status:
            return False

        transitions = self.STATUS_TRANSITIONS.get(status_type, {})
        allowed_transitions = transitions.get(current_status, [])

        return new_status in allowed_transitions

    def record_status_history(self, measure_sheet_id: int, status_type: str,
                             old_status: str, new_status: str, changed_by: str,
                             notes: Optional[str] = None) -> Tuple[bool, str]:
        """
        Record a status change in history without updating the status or validating

        Use this when the status has already been updated elsewhere (e.g., by update_measure_sheet)
        but you still want to track the history.

        Args:
            measure_sheet_id: ID of the measure sheet
            status_type: 'initial' or 'final'
            old_status: The previous status
            new_status: The new status
            changed_by: Who made the change
            notes: Optional notes about the change

        Returns:
            Tuple of (success: bool, message: str)
        """
        with self.db_manager.get_session() as session:
            connection = session.connection()

            try:
                history_query = text("""
                    INSERT INTO measure_sheet_status_history
                    (measure_sheet_id, status_type, old_status, new_status, changed_by, notes, changed_at)
                    VALUES (:measure_sheet_id, :status_type, :old_status, :new_status, :changed_by, :notes, :changed_at)
                """)

                connection.execute(history_query, {
                    "measure_sheet_id": measure_sheet_id,
                    "status_type": status_type,
                    "old_status": old_status,
                    "new_status": new_status,
                    "changed_by": changed_by,
                    "notes": notes,
                    "changed_at": datetime.utcnow()
                })

                session.commit()

                logger.info(f"Status history recorded: {measure_sheet_id} {status_type} {old_status} -> {new_status} by {changed_by}")
                return True, "Status history recorded successfully"

            except Exception as e:
                session.rollback()
                logger.error(f"Failed to record status history: {str(e)}")
                return False, f"Database error: {str(e)}"
    
    def get_status_history(self, measure_sheet_id: int, status_type: Optional[str] = None) -> List[Dict]:
        """
        Get status history for a measure sheet
        
        Args:
            measure_sheet_id: ID of the measure sheet
            status_type: Optional filter for 'initial' or 'final' statuses
        
        Returns:
            List of status history records
        """
        with self.db_manager.get_session() as session:
            connection = session.connection()
            
            query = text("""
                SELECT history_id, status_type, old_status, new_status, changed_by, changed_at, notes
                FROM measure_sheet_status_history
                WHERE measure_sheet_id = :measure_sheet_id
            """)

            params = {"measure_sheet_id": measure_sheet_id}

            if status_type:
                query = text("""
                    SELECT history_id, status_type, old_status, new_status, changed_by, changed_at, notes
                    FROM measure_sheet_status_history
                    WHERE measure_sheet_id = :measure_sheet_id AND status_type = :status_type
                """)
                params["status_type"] = status_type
            
            query = text(str(query) + " ORDER BY changed_at DESC")
            
            results = connection.execute(query, params).fetchall()
            
            return [
                {
                    'id': row[0],
                    'status_type': row[1],
                    'old_status': row[2],
                    'new_status': row[3],
                    'changed_by': row[4],
                    'changed_at': row[5],
                    'notes': row[6]
                }
                for row in results
            ]
    
    def get_measure_sheets_by_status(self, initial_status: Optional[str] = None, 
                                   final_status: Optional[str] = None) -> List[Dict]:
        """
        Get measure sheets filtered by status
        
        Args:
            initial_status: Filter by initial measure status
            final_status: Filter by final measure status
        
        Returns:
            List of measure sheet data
        """
        with self.db_manager.get_session() as session:
            connection = session.connection()
            
            query = text("""
                SELECT measure_sheet_id, project_number, customer_id, measure_status, 
                       final_measure_status, created_by, created_at, finalized_by, finalized_at
                FROM measure_sheets
                WHERE 1=1
            """)
            
            params = {}
            
            if initial_status:
                query = text(str(query) + " AND measure_status = :initial_status")
                params["initial_status"] = initial_status
            
            if final_status:
                query = text(str(query) + " AND final_measure_status = :final_status")
                params["final_status"] = final_status
            
            query = text(str(query) + " ORDER BY created_at DESC")
            
            results = connection.execute(query, params).fetchall()
            
            return [
                {
                    'measure_sheet_id': row[0],
                    'project_number': row[1],
                    'customer_id': row[2],
                    'measure_status': row[3],
                    'final_measure_status': row[4],
                    'created_by': row[5],
                    'created_at': row[6],
                    'finalized_by': row[7],
                    'finalized_at': row[8]
                }
                for row in results
            ]
    
    def get_dashboard_stats(self) -> Dict[str, int]:
        """
        Get dashboard statistics for measure sheet statuses
        
        Returns:
            Dict with counts for each status category
        """
        with self.db_manager.get_session() as session:
            connection = session.connection()
            
            # Get initial status counts
            initial_query = text("""
                SELECT measure_status, COUNT(*) as count
                FROM measure_sheets
                GROUP BY measure_status
            """)
            
            initial_results = connection.execute(initial_query).fetchall()
            initial_counts = {row[0]: row[1] for row in initial_results}
            
            # Get final status counts
            final_query = text("""
                SELECT final_measure_status, COUNT(*) as count
                FROM measure_sheets
                GROUP BY final_measure_status
            """)
            
            final_results = connection.execute(final_query).fetchall()
            final_counts = {row[0]: row[1] for row in final_results}
            
            return {
                'initial_draft': initial_counts.get('Draft', 0),
                'initial_finalized': initial_counts.get('Finalized', 0),
                'final_not_started': final_counts.get('Not Started', 0),
                'final_in_progress': final_counts.get('In Progress', 0),
                'final_completed': final_counts.get('Completed', 0),
                'final_rejected': final_counts.get('Rejected', 0),
                'total_measure_sheets': sum(initial_counts.values())
            }


