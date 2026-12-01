import logging
import os
import datetime
from typing import Optional, Dict, Any
from backend.config import settings
from backend.database import SessionLocal, FileAuditLog, SecurityAlert

os.makedirs(settings.LOGS_DIR, exist_ok=True)
log_file = os.path.join(settings.LOGS_DIR, "neuroos_audit.log")

logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("NeuroOS_Audit")

class AuditLogger:
    @staticmethod
    def log_file_action(operation: str, source_path: str, target_path: Optional[str] = None, status: str = "success", details: Optional[str] = None):
        """Logs file operations to SQLite database and security log file."""
        logger.info(f"FILE_ACTION: op={operation} src={source_path} tgt={target_path} status={status} details={details}")
        db = SessionLocal()
        try:
            audit_entry = FileAuditLog(
                operation=operation,
                source_path=source_path,
                target_path=target_path,
                status=status,
                details=details,
                timestamp=datetime.datetime.utcnow()
            )
            db.add(audit_entry)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to record file audit log: {e}")
        finally:
            db.close()

    @staticmethod
    def log_security_alert(severity: str, alert_type: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Logs security alerts to database and log file."""
        logger.warning(f"SECURITY_ALERT: [{severity.upper()}] type={alert_type} msg={message}")
        db = SessionLocal()
        try:
            alert = SecurityAlert(
                severity=severity,
                alert_type=alert_type,
                message=message,
                details=details or {},
                timestamp=datetime.datetime.utcnow(),
                acknowledged=False
            )
            db.add(alert)
            db.commit()
            return alert.id
        except Exception as e:
            logger.error(f"Failed to record security alert: {e}")
            return None
        finally:
            db.close()

    @staticmethod
    def log_action(actor: str, action: str, details: str):
        """General audit action logging."""
        logger.info(f"AUDIT_ACTION: actor={actor} action={action} details={details}")

