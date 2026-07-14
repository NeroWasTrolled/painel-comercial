# ADR 001 — Ports and use cases

## Status

Accepted

## Context

A thin `routers → services → ORM` stack mixes transport, rules and persistence. That hurts tests and reuse as a project base.

## Decision

Split into domain, application (use cases + ports), infrastructure and presentation. Ports are typed with `Protocol`. HTTP maps domain errors to status codes.

## Consequences

More files, clearer boundaries, faster unit tests around use cases, easier database or auth swaps.
