import logging

logger = logging.getLogger(__name__)

def publish_user_deleted(user_id: str):
    """
    Mock function to publish 'user.deleted' event to RabbitMQ.
    In a real scenario, this would send a message to the broker.
    """
    # TODO: Replace with actual RabbtiMQ publish logic
    logger.info(f"Publishing event: user.deleted for external_id={user_id}")
    print(f"[RABBTIMQ MOCK] Sent event 'user.deleted' for user {user_id}")