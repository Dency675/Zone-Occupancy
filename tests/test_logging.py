from config.logger_config import setup_logger


logger = setup_logger()

logger.info("Logging system test started")
logger.info("Sensor detection test")
logger.warning("MQTT connection unavailable")
logger.error("Example database error")

print("Logging test completed")
