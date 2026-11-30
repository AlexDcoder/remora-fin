"""AWS Service — Singleton session management and client factory.

Design Patterns: Singleton + Factory + Retry with backoff
"""

from __future__ import annotations

import functools
import logging
import time
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, ClassVar, TypeVar, cast

import aioboto3
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

if TYPE_CHECKING:
    from mypy_boto3_ce.client import CostExplorerClient as SyncCEClient
    from mypy_boto3_organizations.client import OrganizationsClient
    from mypy_boto3_pricing.client import PricingClient
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sts.client import STSClient

logger = logging.getLogger(__name__)

T = TypeVar("T")


class AWSSession:
    """Thread-safe multiton for AWS sessions (sync + async)."""

    _instances: ClassVar[dict[tuple[str, str], AWSSession]] = {}

    def __new__(
        cls,
        region: str = "us-east-1",
        profile: str = "default",
    ) -> AWSSession:
        key = (region, profile)
        if key not in cls._instances:
            instance = super().__new__(cls)
            instance._initialized = False
            cls._instances[key] = instance
        return cls._instances[key]

    def __init__(
        self,
        region: str = "us-east-1",
        profile: str = "default",
    ) -> None:
        if getattr(self, "_initialized", False):
            return
        self._region = region
        self._profile = profile
        self._sync_session = boto3.Session(
            region_name=region,
            profile_name=profile,
        )
        self._async_session = aioboto3.Session(
            region_name=region,
            profile_name=profile,
        )
        self._caller_identity: dict[str, str] | None = None
        self._initialized = True
        logger.info("AWSSession initialized (region=[cyan]%s[/], profile=[cyan]%s[/])", region, profile)

    @classmethod
    def get_instance(
        cls,
        region: str = "us-east-1",
        profile: str = "default",
    ) -> AWSSession:
        return cls(region=region, profile=profile)

    @property
    def region(self) -> str:
        return self._region

    @property
    def profile(self) -> str:
        return self._profile

    def _sync_client(self, service: str, **kwargs: Any) -> Any:
        cfg = Config(
            retries={"max_attempts": 5, "mode": "adaptive"},
        )
        return self._sync_session.client(service, config=cfg, **kwargs)  # type: ignore[call-overload]

    def cost_explorer(self) -> SyncCEClient:
        return cast("SyncCEClient", self._sync_client("ce", region_name="us-east-1"))

    def organizations(self) -> OrganizationsClient:
        return cast("OrganizationsClient", self._sync_client("organizations", region_name="us-east-1"))

    def pricing(self) -> PricingClient:
        return cast("PricingClient", self._sync_client("pricing", region_name="us-east-1"))

    def s3(self) -> S3Client:
        return cast("S3Client", self._sync_client("s3"))

    def athena(self) -> Any:
        """Return the regional Athena client used for read-only CUR queries."""
        return self._sync_client("athena")

    def sts(self) -> STSClient:
        return cast("STSClient", self._sync_client("sts"))

    def ec2(self) -> Any:
        return self._sync_client("ec2")

    def rds(self) -> Any:
        return self._sync_client("rds")

    def lambda_client(self) -> Any:
        return self._sync_client("lambda")

    def dynamodb(self) -> Any:
        return self._sync_client("dynamodb")

    def cloudfront(self) -> Any:
        return self._sync_client("cloudfront")

    def elasticache(self) -> Any:
        return self._sync_client("elasticache")

    def redshift(self) -> Any:
        return self._sync_client("redshift")

    def sns(self) -> Any:
        return self._sync_client("sns")

    def sqs(self) -> Any:
        return self._sync_client("sqs")

    def emr(self) -> Any:
        return self._sync_client("emr")

    def sagemaker(self) -> Any:
        return self._sync_client("sagemaker")

    def cloudwatch(self) -> Any:
        return self._sync_client("monitoring")

    def kms(self) -> Any:
        return self._sync_client("kms")

    def secretsmanager(self) -> Any:
        return self._sync_client("secretsmanager")

    def tagging(self) -> Any:
        return self._sync_client("resourcegroupstaggingapi")

    @property
    def async_session(self) -> aioboto3.Session:
        return self._async_session

    def async_client(self, service: str, **kwargs: Any) -> Any:
        return self._async_session.client(service, **kwargs)

    def validate_credentials(self) -> bool:
        try:
            identity = self.get_caller_identity()
            logger.info("AWS identity: Account=%s, ARN=%s", identity.get("account"), identity.get("arn"))
            return True
        except ClientError as e:
            logger.error("AWS credential validation failed: %s", e)
            return False
        except Exception as e:
            logger.error("Unexpected error validating AWS credentials: %s", e)
            return False

    def check_billing_access(self) -> bool:
        try:
            ce = self.cost_explorer()
            ce.get_cost_and_usage(
                TimePeriod={"Start": "2024-01-01", "End": "2024-01-02"},
                Granularity="DAILY",
                Metrics=["UnblendedCost"],
            )
            return True
        except Exception as e:
            if "InvalidParameterException" in str(e) or "ValidationException" in str(e):
                return True
            logger.debug("Billing access check failed: %s", e)
            return False

    def get_caller_identity(self) -> dict[str, str]:
        """Return and cache the identity for this profile/region session."""
        if self._caller_identity is None:
            resp = self.sts().get_caller_identity()
            self._caller_identity = {
                "user_id": resp["UserId"],
                "account": resp["Account"],
                "arn": resp["Arn"],
            }
        return self._caller_identity

    def fetch_token_paginated(
        self,
        method: Callable[..., Any],
        token_field: str = "NextPageToken",
        **kwargs: Any,
    ) -> list[dict[str, Any]]:
        pages: list[dict[str, Any]] = []
        current_kwargs = kwargs.copy()
        while True:
            resp = method(**current_kwargs)
            pages.append(resp)
            token = resp.get(token_field)
            if not token:
                break
            current_kwargs[token_field] = token
        return pages

    async def fetch_token_paginated_async(
        self,
        client: Any,
        method_name: str,
        token_field: str = "NextPageToken",
        **kwargs: Any,
    ) -> list[dict[str, Any]]:
        pages: list[dict[str, Any]] = []
        current_kwargs = kwargs.copy()
        method = getattr(client, method_name)
        while True:
            resp = await method(**current_kwargs)
            pages.append(resp)
            token = resp.get(token_field)
            if not token:
                break
            current_kwargs[token_field] = token
        return pages


def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator: retry on throttling/transient errors with exponential backoff."""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            delay = base_delay
            last_exception: Exception | None = None
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except ClientError as e:
                    code = e.response["Error"]["Code"]
                    if code not in (
                        "ThrottlingException",
                        "LimitExceededException",
                        "RequestLimitExceeded",
                    ):
                        raise
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(
                            "[yellow]AWS throttling[/] on [cyan]%s[/] (attempt [bold]%d/%d[/]). Retrying in [bold]%.1fs[/]...",
                            func.__name__,
                            attempt + 1,
                            max_retries,
                            delay,
                        )
                        time.sleep(delay)
                        delay = min(delay * 2, max_delay)
            if last_exception is not None:
                raise last_exception
            raise RuntimeError("Retry loop ended unexpectedly")

        return wrapper

    return decorator


def async_retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorator: retry on throttling/transient errors with exponential backoff (async)."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            import asyncio

            delay = base_delay
            last_exception: Exception | None = None
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except ClientError as e:
                    code = e.response["Error"]["Code"]
                    if code not in (
                        "ThrottlingException",
                        "LimitExceededException",
                        "RequestLimitExceeded",
                    ):
                        raise
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(
                            "[yellow]AWS async throttling[/] on [cyan]%s[/] (attempt [bold]%d/%d[/]). Retrying in [bold]%.1fs[/]...",
                            func.__name__,
                            attempt + 1,
                            max_retries,
                            delay,
                        )
                        await asyncio.sleep(delay)
                        delay = min(delay * 2, max_delay)
            if last_exception is not None:
                raise last_exception
            raise RuntimeError("Async retry loop ended unexpectedly")

        return wrapper

    return decorator


__all__ = [
    "AWSSession",
    "async_retry_with_backoff",
    "retry_with_backoff",
]
