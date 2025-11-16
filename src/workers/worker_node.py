"""
Worker node implementation
Manages worker node lifecycle and identification
"""

import socket
import logging
import time
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class WorkerNode:
    """Represents a worker node in the distributed system"""
    
    def __init__(self, node_name: Optional[str] = None):
        """
        Initialize worker node
        
        Args:
            node_name: Optional custom node name. If None, uses hostname
        """
        self.node_name = node_name or self.get_hostname()
        self.is_active = True
        self.last_heartbeat = time.time()
        logger.info(f"Worker node initialized: {self.node_name}")
    
    @staticmethod
    def get_hostname() -> str:
        """
        Get the computer/node hostname for tracking
        
        Returns:
            Hostname string
        """
        return socket.gethostname()
    
    def get_node_name(self) -> str:
        """
        Get the node name
        
        Returns:
            Node name string
        """
        return self.node_name
    
    def update_heartbeat(self):
        """Update the last heartbeat timestamp"""
        self.last_heartbeat = time.time()
        logger.debug(f"Node {self.node_name} heartbeat updated")
    
    def register_node(self, db_manager) -> bool:
        """
        Register this node in the database
        
        Args:
            db_manager: Database manager instance
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = db_manager.get_connection()
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO nodes (name, is_active, last_heartbeat)
                    VALUES (%s, %s, CURRENT_TIMESTAMP)
                    ON CONFLICT (name) 
                    DO UPDATE SET 
                        is_active = TRUE,
                        last_heartbeat = CURRENT_TIMESTAMP
                """, (self.node_name, True))
                conn.commit()
                logger.info(f"Node {self.node_name} registered in database")
                return True
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error registering node: {e}")
            return False
        finally:
            if conn:
                db_manager.return_connection(conn)
    
    def unregister_node(self, db_manager) -> bool:
        """
        Unregister this node from the database
        
        Args:
            db_manager: Database manager instance
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = db_manager.get_connection()
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE nodes 
                    SET is_active = FALSE
                    WHERE name = %s
                """, (self.node_name,))
                conn.commit()
                logger.info(f"Node {self.node_name} unregistered from database")
                return True
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Error unregistering node: {e}")
            return False
        finally:
            if conn:
                db_manager.return_connection(conn)
    
    def send_heartbeat(self, db_manager) -> bool:
        """
        Send heartbeat to database to indicate node is alive
        
        Args:
            db_manager: Database manager instance
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = db_manager.get_connection()
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE nodes 
                    SET last_heartbeat = CURRENT_TIMESTAMP
                    WHERE name = %s
                """, (self.node_name,))
                conn.commit()
                self.update_heartbeat()
                return True
        except Exception as e:
            logger.error(f"Error sending heartbeat: {e}")
            return False
        finally:
            if conn:
                db_manager.return_connection(conn)
