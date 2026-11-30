---
title: remora_fin.services.aws_service
---

# `remora_fin.services.aws_service`

AWS Service — Singleton session management and client factory.

## Classes

- [`AWSSession`](AWSSession.md) — Thread-safe multiton for AWS sessions (sync + async).

## Funções

- [`async_retry_with_backoff`](async_retry_with_backoff.md) — Decorator: retry on throttling/transient errors with exponential backoff (async).
- [`retry_with_backoff`](retry_with_backoff.md) — Decorator: retry on throttling/transient errors with exponential backoff.
