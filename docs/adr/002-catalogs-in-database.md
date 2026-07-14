# ADR 002 — Catalogs in the database

## Status

Accepted

## Context

Hardcoded channel/seller lists force code changes for operational data and duplicate truth between API and UI.

## Decision

Store catalog items in `catalog_items`. Expose them via meta/catalog endpoints. Ensure on sale create. Seed fixtures own demo values, not the domain layer.

## Consequences

Expandable without redeploying domain logic. Sales keep denormalized name strings for simple export and history.
